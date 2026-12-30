#!/usr/bin/env python3
"""WP1.8 — Reconcile prior Corpus A topic profiles and compute deterministic structural controls."""
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "wp1/config/wp1_config.yaml"

STRUCTURAL_ALGO_VERSION = "wp1_v1_structural_2026-12-30"


def sha256_text(s: str) -> str:
    return hashlib.sha256(str(s).encode("utf-8")).hexdigest()


def norm_alnum_ws(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(s).lower()).strip()


def compute_structural_metrics(poem_text: str) -> dict:
    txt = str(poem_text).replace("\r\n", "\n").replace("\r", "\n")
    raw_lines = txt.split("\n")
    nonempty_lines = [ln.strip() for ln in raw_lines if ln.strip()]
    line_count = len(nonempty_lines)

    # Stanza segmentation: contiguous blocks of non-empty lines separated by >=1 blank line
    stanzas: list[list[str]] = []
    cur: list[str] = []
    for ln in raw_lines:
        if ln.strip():
            cur.append(ln.strip())
        elif cur:
            stanzas.append(cur)
            cur = []
    if cur:
        stanzas.append(cur)
    stanza_count = len(stanzas)

    words_per_line = [len(re.findall(r"\b[\w']+\b", ln)) for ln in nonempty_lines]
    chars_per_line = [len(ln) for ln in nonempty_lines]
    word_count = int(sum(words_per_line))
    mean_line_words = round(float(np.mean(words_per_line)), 3) if words_per_line else 0.0
    mean_line_chars = round(float(np.mean(chars_per_line)), 3) if chars_per_line else 0.0

    # Strophic architecture classification
    if stanza_count <= 1:
        if line_count == 14:
            strophic = "sonnet_14"
        else:
            strophic = "stichic_or_monostrophic"
    else:
        lens = [len(st) for st in stanzas]
        # Ignore a leading 1-line title block if stanza 0 has len 1 and remaining stanzas are uniform
        body_lens = lens[1:] if (len(lens) > 2 and lens[0] == 1 and len(set(lens[1:])) == 1) else lens
        uniq = set(body_lens)
        if len(uniq) == 1:
            k = body_lens[0]
            strophic = {2: "couplet", 3: "tercet", 4: "quatrain", 5: "quintain", 6: "sestet", 8: "octave"}.get(
                k, f"regular_{k}_line"
            )
        elif line_count == 14 and len(body_lens) in {2, 3, 4}:
            strophic = "sonnet_14_stanzaic"
        else:
            strophic = "irregular_stanzaic"

    # Refrain, exact line repetition & anaphora (initial-token parallelism)
    norm_lines = [norm_alnum_ws(ln) for ln in nonempty_lines]
    norm_lines_nonempty = [nl for nl in norm_lines if nl]
    if len(norm_lines_nonempty) >= 2:
        counts = Counter(norm_lines_nonempty)
        repeated_occurrences = sum(c - 1 for c in counts.values() if c > 1)
        exact_rep_ratio = round(repeated_occurrences / len(norm_lines_nonempty), 4)
    else:
        exact_rep_ratio = 0.0

    # Stanza refrain flag: identical normalized final or opening line across >=2 stanzas
    stanza_refrain = False
    if stanza_count >= 2:
        finals = [norm_alnum_ws(st[-1]) for st in stanzas if norm_alnum_ws(st[-1])]
        opens = [norm_alnum_ws(st[0]) for st in stanzas if len(st) > 1 and norm_alnum_ws(st[0])]
        f_cnt = Counter(finals)
        o_cnt = Counter(opens)
        if any(c >= 2 for c in f_cnt.values()) or any(c >= 2 for c in o_cnt.values()):
            stanza_refrain = True

    # Anaphora / line-initial parallelism: fraction of adjacent lines sharing the same opening word
    if len(norm_lines_nonempty) >= 2:
        first_words = [nl.split()[0] for nl in norm_lines_nonempty]
        adj_same = sum(1 for a, b in zip(first_words, first_words[1:]) if a == b)
        anaphora_ratio = round(adj_same / (len(first_words) - 1), 4)
    else:
        anaphora_ratio = 0.0

    # Coarse poetic length band (consistent with prior poetic_form convention)
    if word_count < 150:
        length_band = "Short Lyric (<150 words)"
    elif word_count <= 500:
        length_band = "Medium Poem (150-500 words)"
    else:
        length_band = "Extended Narrative (>500 words)"

    return {
        "word_count": word_count,
        "line_count": line_count,
        "stanza_count": stanza_count,
        "strophic_architecture": strophic,
        "mean_line_length_words": mean_line_words,
        "mean_line_length_chars": mean_line_chars,
        "exact_line_repetition_ratio": exact_rep_ratio,
        "stanza_refrain_flag": stanza_refrain,
        "anaphora_parallelism_ratio": anaphora_ratio,
        "length_band": length_band,
        "structural_algo_version": STRUCTURAL_ALGO_VERSION,
    }


def main() -> None:
    cfg = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8"))
    work_dir = ROOT / cfg["paths"]["work_dir"]
    out_dir = ROOT / cfg["paths"]["output_dir"]

    canon = pd.read_parquet(work_dir / "canonical_works_wp1.parquet")
    assign = pd.read_parquet(out_dir / "date_assignments.parquet")
    primary_sc = cfg["primary_scenario_id"]
    c_prim = assign[assign["scenario_id"] == primary_sc][["canonical_poem_id", "analysis_period", "period_eligible"]]

    # --- 1. Reconcile Prior Corpus A Topic Profiles (Two-Tier BERTopic + DETM) ---
    tt = pd.read_parquet(ROOT / cfg["paths"]["topics_two_tier"])
    detm = pd.read_parquet(ROOT / cfg["paths"]["detm_chunks"])
    detm_metrics = json.loads((ROOT / cfg["paths"]["detm_run_metrics"]).read_text(encoding="utf-8"))

    tt_by_pid = {
        str(r.poem_id): {
            "tt_text_sha256": sha256_text(r.poem_text),
            "tt_norm_text": norm_alnum_ws(r.poem_text),
            "tt_decade": str(r.decade),
            "primary_macro_id": r.primary_macro_id,
            "primary_macro_title": r.primary_macro_title,
            "primary_macro_probability": r.primary_macro_probability,
            "primary_facet_id": r.primary_facet_id,
            "primary_facet_label": r.primary_facet_label,
            "is_theme_abstained": bool(r.is_theme_abstained),
            "is_outlier": bool(r.is_outlier),
        }
        for r in tt[
            [
                "poem_id", "poem_text", "decade", "primary_macro_id", "primary_macro_title",
                "primary_macro_probability", "primary_facet_id", "primary_facet_label",
                "is_theme_abstained", "is_outlier",
            ]
        ].itertuples(index=False)
    }

    detm_pids = set(detm["poem_id"].astype(str).unique())
    detm_slice_map = detm.groupby("poem_id")["time_slice"].first().to_dict()
    detm_chunk_counts = detm.groupby("poem_id").size().to_dict()

    topic_rows = []
    for r in canon.itertuples(index=False):
        cid = r.canonical_poem_id
        corp = r.representative_corpus
        pid = r.representative_poem_id
        if corp != "A":
            topic_rows.append(
                {
                    "canonical_poem_id": cid,
                    "representative_corpus": corp,
                    "representative_poem_id": pid,
                    "topic_coverage_status": "not_applicable_corpus_b",
                    "two_tier_text_match": "not_applicable",
                    "two_tier_primary_macro_id": pd.NA,
                    "two_tier_primary_macro_title": "",
                    "two_tier_is_abstained": pd.NA,
                    "two_tier_is_outlier": pd.NA,
                    "two_tier_original_decade": "",
                    "detm_modeled": False,
                    "detm_chunk_count": 0,
                    "detm_original_time_slice": "",
                    "model_provenance": "Corpus B not topic-modeled (held-out transfer evaluation)",
                }
            )
            continue

        tinfo = tt_by_pid.get(pid)
        in_detm = pid in detm_pids
        if tinfo is None:
            status = "missing_prior_fit"
            tmatch = "not_found"
            macro_id, macro_title, abst, outl, tdec = pd.NA, "", pd.NA, pd.NA, ""
        else:
            if tinfo["tt_text_sha256"] == r.text_sha256:
                tmatch = "exact_sha256_match"
            else:
                # Check if difference is minor PG markup/paratext hygiene (high character overlap)
                cur_norm = norm_alnum_ws(r.poem_text)
                old_norm = tinfo["tt_norm_text"]
                ratio = min(len(cur_norm), len(old_norm)) / max(len(cur_norm), len(old_norm), 1)
                if cur_norm == old_norm or ratio >= 0.92:
                    tmatch = "hygiene_markup_only_diff"
                else:
                    tmatch = "substantive_text_mismatch"

            if tmatch == "substantive_text_mismatch":
                status = "text_mismatch_invalidated"
            elif tinfo["is_theme_abstained"] or tinfo["is_outlier"]:
                status = "valid_abstained_or_outlier"
            else:
                status = "valid_assigned"

            macro_id = tinfo["primary_macro_id"]
            macro_title = str(tinfo["primary_macro_title"])
            abst = tinfo["is_theme_abstained"]
            outl = tinfo["is_outlier"]
            tdec = tinfo["tt_decade"]

        topic_rows.append(
            {
                "canonical_poem_id": cid,
                "representative_corpus": corp,
                "representative_poem_id": pid,
                "topic_coverage_status": status,
                "two_tier_text_match": tmatch,
                "two_tier_primary_macro_id": macro_id,
                "two_tier_primary_macro_title": macro_title,
                "two_tier_is_abstained": abst,
                "two_tier_is_outlier": outl,
                "two_tier_original_decade": tdec,
                "detm_modeled": in_detm,
                "detm_chunk_count": int(detm_chunk_counts.get(pid, 0)),
                "detm_original_time_slice": str(detm_slice_map.get(pid, "")),
                "model_provenance": f"two_tier_assignments_all.parquet + detm_k30_delta0.005_seed42 (K={detm_metrics.get('K', 30)})",
            }
        )

    topic_df = pd.DataFrame(topic_rows)
    topic_df.to_parquet(work_dir / "topic_links.parquet", index=False)

    # Aggregate topic_coverage_report.csv by corpus x period x topic_coverage_status x detm_modeled
    t_rep = (
        topic_df.merge(c_prim, on="canonical_poem_id", how="left")
        .groupby(["representative_corpus", "analysis_period", "topic_coverage_status", "two_tier_text_match", "detm_modeled"], dropna=False)
        .size()
        .rename("n_canonical_poems")
        .reset_index()
        .sort_values(["representative_corpus", "analysis_period", "topic_coverage_status"])
    )
    t_rep.to_csv(out_dir / "topic_coverage_report.csv", index=False)

    # --- 2. Compute Deterministic Structural Metrics across all Canonical Poems ---
    struct_rows = []
    for r in canon.itertuples(index=False):
        m = compute_structural_metrics(r.poem_text)
        m["canonical_poem_id"] = r.canonical_poem_id
        m["representative_corpus"] = r.representative_corpus
        m["text_sha256"] = r.text_sha256
        struct_rows.append(m)

    struct_df = pd.DataFrame(struct_rows)
    struct_df.to_parquet(work_dir / "structural_metrics.parquet", index=False)

    # Build structural_metrics_coverage_report.csv (by corpus x period)
    s_joined = struct_df.merge(c_prim, on="canonical_poem_id", how="left")
    s_rep = (
        s_joined.groupby(["representative_corpus", "analysis_period"], dropna=False)
        .agg(
            n_canonical_poems=("canonical_poem_id", "count"),
            word_count_nonnull=("word_count", lambda s: int(s.notna().sum())),
            line_count_nonnull=("line_count", lambda s: int(s.notna().sum())),
            stanza_count_nonnull=("stanza_count", lambda s: int(s.notna().sum())),
            median_word_count=("word_count", "median"),
            median_line_count=("line_count", "median"),
            median_stanza_count=("stanza_count", "median"),
            mean_line_length_words=("mean_line_length_words", lambda s: round(float(s.mean()), 2)),
            pct_stanza_refrain=("stanza_refrain_flag", lambda s: round(100.0 * float(s.mean()), 2)),
            pct_regular_stanzaic=("strophic_architecture", lambda s: round(100.0 * float(s.isin(["couplet", "tercet", "quatrain", "quintain", "sestet", "octave", "sonnet_14", "sonnet_14_stanzaic"]).mean()), 2)),
        )
        .reset_index()
    )
    s_rep["structural_algo_version"] = STRUCTURAL_ALGO_VERSION
    s_rep.to_csv(out_dir / "structural_metrics_coverage_report.csv", index=False)

    print("=== WP1.8 Topic & Structural Metrics Reconciliation Complete ===")
    print("Topic coverage status (Corpus A):")
    print(topic_df[topic_df["representative_corpus"] == "A"]["topic_coverage_status"].value_counts().to_dict())
    print("Two-tier text hash match (Corpus A):")
    print(topic_df[topic_df["representative_corpus"] == "A"]["two_tier_text_match"].value_counts().to_dict())
    print("DETM modeled (Corpus A):", int(topic_df[topic_df["representative_corpus"] == "A"]["detm_modeled"].sum()))
    print("Structural metrics computed:", len(struct_df), "| Strophic architectures:", struct_df["strophic_architecture"].value_counts().head(8).to_dict())


if __name__ == "__main__":
    main()
