#!/usr/bin/env python3
"""Conservative poem identity and exact-deduplication pipeline.

Usage:
  python canonicalize_poems.py --poems extracted_poems.csv \
    --corpus-a corpus_A_canonical_100.csv --outdir poem_dedup
  # Review proposed pairs in poem_dedup/review_queue.csv and write decisions.csv.
  python canonicalize_poems.py --poems extracted_poems.csv \
    --corpus-a corpus_A_canonical_100.csv --decisions decisions.csv \
    --registry poem_dedup/identity_registry.csv --outdir poem_dedup

Requirements: pandas, rapidfuzz

Input columns: occurrence_id, gutenberg_id, poet, poem_title, poem_text.
Optional: author_id, first_publication_year, source_edition_year, is_complete,
          is_translation, genre, date_verified, extraction_verified.
All 150 source IDs can be supplied; Corpus A membership is read from --corpus-a.

Design: Exact normalized-text matches with the same author ID are automatically
assigned to one work. Fuzzy similarities are REVIEW ONLY. A decision of same_work
merges; different_work suppresses a candidate. Canonical IDs are persisted in
identity_registry.csv; existing IDs are never silently reassigned. On merging two
existing IDs, canonical_id_redirects.csv records the old-to-surviving ID mapping.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import hashlib
import itertools
from pathlib import Path
import re
import unicodedata

import pandas as pd
from rapidfuzz import fuzz

REQUIRED = ["occurrence_id", "gutenberg_id", "poet", "poem_title", "poem_text"]
CANDIDATE_LIMIT_PER_BLOCK = 300  # oversized generic-title blocks need other methods


def norm(s: object) -> str:
    """Conservative match-only normalization; NEVER replace original poem text."""
    s = unicodedata.normalize("NFKC", str(s if s is not None else ""))
    s = s.casefold().replace("’", "'")
    # Drop punctuation, but preserve letters/numbers/accents and word order.
    s = "".join(c if unicodedata.category(c)[0] in ("L", "N") else " " for c in s)
    return re.sub(r"\s+", " ", s).strip()


def is_true(v: object) -> bool:
    return str(v).lower().strip() in ("1", "true", "yes", "y")

def is_false(v: object) -> bool:
    return str(v).lower().strip() in ("0", "false", "no", "n")


class UF:
    def __init__(self, ids):
        self.parent = {x: x for x in ids}

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a != b:
            self.parent[max(a, b)] = min(a, b)


def make_candidate_pairs(df):
    buckets = defaultdict(set)
    for row in df.to_dict("records"):
        oid = row["occurrence_id"]
        author = row["author_key"]
        title = row["title_norm"]
        words = row["text_norm"].split()
        # Title can be generic; verify text similarity before reviewing.
        if title:
            buckets[("author_title", author, title)].add(oid)
        if len(words) >= 5:
            buckets[("author_incipit", author, " ".join(words[:8]))].add(oid)
    pairs = defaultdict(set)
    for (reason, _, _), ids in buckets.items():
        if len(ids) > CANDIDATE_LIMIT_PER_BLOCK:
            continue  # Reported as a limitation in methodology.
        for a, b in itertools.combinations(sorted(ids), 2):
            pairs[(a, b)].add(reason)
    for _, sub in df.groupby("text_sha256"):
        if len(sub) > 1:
            for a, b in itertools.combinations(sorted(sub["occurrence_id"]), 2):
                pairs[(a, b)].add("identical_text_across_authors")
    return pairs


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--poems", required=True)
    ap.add_argument("--corpus-a", required=True)
    ap.add_argument("--decisions", help="CSV columns: occurrence_a, occurrence_b, decision, notes")
    ap.add_argument("--fuzzy-candidates", help="CSV from 04_minhash_candidates.py; unresolved pairs block analysis")
    ap.add_argument("--registry", help="Previously generated identity_registry.csv to persist IDs")
    ap.add_argument("--outdir", required=True)
    args = ap.parse_args()
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(args.poems, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    missing = set(REQUIRED).difference(df.columns)
    if missing:
        ap.error(f"Missing required poem columns: {sorted(missing)}")
    if df.occurrence_id.eq("").any() or df.occurrence_id.duplicated().any():
        ap.error("occurrence_id must be unique and nonblank")
    if df.gutenberg_id.eq("").any() or df.poem_text.eq("").any():
        ap.error("Every occurrence must have a Gutenberg ID and nonblank text")
    if "author_id" not in df.columns:
        df["author_id"] = ""
    if "first_publication_year" not in df.columns:
        df["first_publication_year"] = ""
    if "source_edition_year" not in df.columns:
        df["source_edition_year"] = ""
    for c in ("is_complete", "date_verified", "extraction_verified", "authorship_review_required"):
        if c not in df.columns:
            df[c] = ""
    for c in ("is_translation", "genre", "text_language"):
        if c not in df.columns:
            df[c] = ""

    corpus_a = pd.read_csv(args.corpus_a, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    if "pg_id" in corpus_a.columns:
        ids_a = set(corpus_a.pg_id)
    elif "gutenberg_id" in corpus_a.columns:
        ids_a = set(corpus_a.gutenberg_id)
    else:
        ap.error("Corpus A manifest needs pg_id or gutenberg_id")
    df["in_A"] = df.gutenberg_id.isin(ids_a)
    df["in_B"] = True  # input is the B union: includes all A and B additions
    df["author_key"] = [norm(a) if norm(a) else norm(p) for a, p in zip(df.author_id, df.poet)]
    df["title_norm"] = df.poem_title.map(norm)
    df["text_norm"] = df.poem_text.map(norm)
    if df.text_norm.eq("").any():
        ap.error("Some poems contain no words after normalization. Inspect segmentation.")
    df["text_sha256"] = df.text_norm.map(lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest())
    df["word_count"] = df.text_norm.map(lambda s: len(s.split()))

    # Automatic merging is deliberately STRICT: same known author and exact text.
    uf = UF(df.occurrence_id.tolist())
    exact_groups = df.groupby(["author_key", "text_sha256"], sort=True)
    for (author, _), group in exact_groups:
        if not author or author in ("unknown", "anonymous", "various", "multiple"):
            continue
        ids = sorted(group.occurrence_id)
        for other in ids[1:]:
            uf.union(ids[0], other)

    decision_map = {}
    if args.decisions:
        dec = pd.read_csv(args.decisions, dtype=str, keep_default_na=False, encoding="utf-8-sig")
        for c in ("occurrence_a", "occurrence_b", "decision"):
            if c not in dec.columns:
                ap.error(f"Decisions file missing column {c}")
        known = set(df.occurrence_id)
        for rec in dec.to_dict("records"):
            a, b = rec["occurrence_a"], rec["occurrence_b"]
            if a not in known or b not in known:
                continue
            if a == b:
                ap.error(f"Invalid identical pair in decisions: {a}, {b}")
            key = tuple(sorted([a, b]))
            v = rec["decision"].strip()
            if v not in ("same_work", "different_work", "unresolved"):
                ap.error(f"Invalid review decision {v} for {key}")
            if key in decision_map and decision_map[key] != v:
                ap.error(f"Contradictory review decisions: {key}")
            decision_map[key] = v
        for (a, b), dec_val in decision_map.items():
            if dec_val == "same_work":
                uf.union(a, b)
        for (a, b), dec_val in decision_map.items():
            if dec_val == "different_work" and uf.find(a) == uf.find(b):
                ap.error(f"Contradictory transitive identity: {a}, {b} marked different_work but joined")

    rec_by_id = {r["occurrence_id"]: r for r in df.to_dict("records")}
    review = []
    pending = set()
    pending_A = set()
    all_pairs = make_candidate_pairs(df)
    if args.fuzzy_candidates:
        fz = pd.read_csv(args.fuzzy_candidates, dtype=str, keep_default_na=False, encoding="utf-8-sig")
        expected = {"occurrence_a", "occurrence_b"}
        if not expected.issubset(fz.columns):
            ap.error("Fuzzy file requires occurrence_a and occurrence_b")
        for rec in fz.to_dict("records"):
            a_raw, b_raw = rec["occurrence_a"], rec["occurrence_b"]
            if a_raw not in rec_by_id or b_raw not in rec_by_id:
                continue
            a, b = sorted((a_raw, b_raw))
            if a == b:
                continue
            all_pairs[(a, b)].add("minhash_review")
    for (a, b), reasons in sorted(all_pairs.items()):
        if uf.find(a) == uf.find(b):
            continue
        x, y = rec_by_id[a], rec_by_id[b]
        score = round(fuzz.ratio(x["text_norm"], y["text_norm"]), 2)
        smaller = min(x["word_count"], y["word_count"])
        larger = max(x["word_count"], y["word_count"])
        length_ratio = round(smaller / larger, 3)
        same_author = x["author_key"] == y["author_key"]
        decision = decision_map.get((a, b), "unresolved")
        exact_different_author = x["text_sha256"] == y["text_sha256"] and not same_author
        possible_excerpt = (
            smaller >= 8 and length_ratio < .85 and
            (x["text_norm"] in y["text_norm"] or y["text_norm"] in x["text_norm"])
        )
        # Generic titles are not independently sufficient without body evidence.
        meaningful = (score >= 76 and length_ratio >= .60) or possible_excerpt or exact_different_author or "minhash_review" in reasons
        if not meaningful:
            continue
        if decision == "unresolved":
            pending.update((a, b))
            if x["in_A"] and y["in_A"]:
                pending_A.update((a, b))
        review.append({
            "occurrence_a": a, "occurrence_b": b, "author_a": x["poet"],
            "author_b": y["poet"], "title_a": x["poem_title"], "title_b": y["poem_title"],
            "gutenberg_a": x["gutenberg_id"], "gutenberg_b": y["gutenberg_id"],
            "text_similarity": score, "length_ratio": length_ratio,
            "reasons": ";".join(sorted(reasons)),
            "possible_excerpt": possible_excerpt,
            "decision": decision, "notes": ""
        })

    # Persist identity IDs using a registry of occurrence -> assigned ID.
    previous = {}
    if args.registry:
        reg = pd.read_csv(args.registry, dtype=str, keep_default_na=False, encoding="utf-8-sig")
        if not {"occurrence_id", "canonical_poem_id"}.issubset(reg.columns):
            ap.error("Registry requires occurrence_id, canonical_poem_id")
        previous = dict(zip(reg.occurrence_id, reg.canonical_poem_id))
    clusters = defaultdict(list)
    for oid in sorted(rec_by_id):
        clusters[uf.find(oid)].append(oid)
    # Stable UUID for first-seen occurrence, persists through registry when new data arrive.
    # When merging previously distinct IDs, redirect the losing ID explicitly.
    import uuid
    assigned = {}
    redirects = set()
    for cluster in clusters.values():
        old_ids = sorted({previous[x] for x in cluster if x in previous and previous[x]})
        winning = old_ids[0] if old_ids else "P-" + str(uuid.uuid5(uuid.NAMESPACE_URL, "poem-occurrence:" + min(cluster)))[:12]
        for old in old_ids:
            if old != winning:
                redirects.add((old, winning))
        for oid in cluster:
            assigned[oid] = winning
    df["canonical_poem_id"] = df.occurrence_id.map(assigned)
    df["possible_duplicate_pending"] = df.occurrence_id.isin(pending)
    df["possible_duplicate_pending_in_A"] = df.occurrence_id.isin(pending_A)
    # Versions preserve differences in punctuation and lineation (e.g. Dickinson).
    df["version_sha256"] = df.poem_text.map(
        lambda t: hashlib.sha256(unicodedata.normalize("NFC", t.replace("\r\n", "\n").replace("\r", "\n")).encode("utf-8")).hexdigest())
    df["poem_version_id"] = df.apply(
        lambda r: r.canonical_poem_id + "-V-" + r.version_sha256[:12], axis=1)
    df["year_n"] = pd.to_numeric(df.first_publication_year, errors="coerce")
    df["edition_n"] = pd.to_numeric(df.source_edition_year, errors="coerce")

    # Date is a WORK attribute, not a Gutenberg SOURCE attribute.
    # If any sources disagree, hold for bibliographical adjudication.
    verified_rows = df[df.date_verified.map(is_true) & df.year_n.notna()]
    verified_years = verified_rows.groupby("canonical_poem_id").year_n.apply(
        lambda s: sorted(set(s.astype(int))))
    years = df.groupby("canonical_poem_id").year_n.apply(
        lambda s: sorted(set(s.dropna().astype(int))))
    canonical_year = {}
    date_conflict = {}
    for cid, all_years in years.items():
        verified = verified_years.get(cid, [])
        date_conflict[cid] = len(all_years) > 1
        canonical_year[cid] = (
            verified[0] if len(verified) == 1 else
            all_years[0] if len(all_years) == 1 else None
        ) if not date_conflict[cid] else None
    df["canonical_first_publication_year"] = df.canonical_poem_id.map(canonical_year)
    df["canonical_date_verified"] = df.canonical_poem_id.map(
        lambda cid: bool(verified_years.get(cid, [])) and not date_conflict[cid])
    df["date_conflict"] = df.canonical_poem_id.map(date_conflict)
    df["eligible_1798_1929"] = df.canonical_first_publication_year.between(1798, 1929) & ~df.date_conflict
    # Missing legacy language metadata makes no new language claim. Explicit
    # non-English or unknown body language must prevent English-cohort entry.
    # original_language describes a translation's source, not its English body.
    df["english_text_language_compatible"] = df.text_language.map(
        lambda s: s.strip().lower().replace("_", "-") in
        ("", "english", "en", "eng", "en-gb", "en-us")
    )
    df["is_english_poetry"] = (
        df.is_translation.map(is_false) &
        df.genre.map(lambda s: s.strip().lower() in ("poetry", "poem", "verse")) &
        df.english_text_language_compatible
    )
    df["authorship_scope_compatible"] = df.authorship_review_required.map(
        lambda s: s.strip().lower() in ("", "false", "0", "no", "n"))
    df["basic_ready"] = (
        df.eligible_1798_1929 &
        df.canonical_date_verified &
        df.extraction_verified.map(is_true) &
        df.is_complete.map(is_true) &
        df.authorship_scope_compatible &
        df.is_english_poetry
    )
    # Pending pairs are scoped to the target corpus. A poem that resembles
    # an ADDITIONAL B-only source does not block A's own distinct count.
    group_pending_A = df.groupby("canonical_poem_id").possible_duplicate_pending_in_A.any()
    group_pending_B = df.groupby("canonical_poem_id").possible_duplicate_pending.any()
    df["ready_A"] = df.basic_ready & ~df.canonical_poem_id.map(group_pending_A)
    df["ready_B"] = df.basic_ready & ~df.canonical_poem_id.map(group_pending_B)

    # Reproducible preference: complete > verified extraction > earliest known
    # printed source edition > occurrence ID. This does not manufacture original dates.
    df["canonical_first_publication_year"] = df["canonical_first_publication_year"].map(
        lambda y: f"{int(y):04d}" if pd.notna(y) and str(y).strip() != "" else ""
    )
    df["complete_score"] = df.is_complete.map(is_true).astype(int)
    df["extraction_score"] = df.extraction_verified.map(is_true).astype(int)
    df["edition_sort"] = df.edition_n.fillna(9999)
    ordered = df.sort_values(
        ["complete_score", "extraction_score", "edition_sort", "occurrence_id"],
        ascending=[False, False, True, True], kind="mergesort"
    )

    for corpus_name, field in (("A", "in_A"), ("B", "in_B")):
        eligible_order = ordered.loc[ordered[field]].sort_values(
            [f"ready_{corpus_name}", "complete_score", "extraction_score",
             "edition_sort", "occurrence_id"],
            ascending=[False, False, False, True, True], kind="mergesort")
        candidates = eligible_order.drop_duplicates("canonical_poem_id")
        candidates.to_csv(outdir / f"analysis_candidates_{corpus_name}.csv", index=False, encoding="utf-8-sig")
        ready = candidates[candidates[f"ready_{corpus_name}"]]
        ready.to_csv(outdir / f"analysis_ready_{corpus_name}.csv", index=False, encoding="utf-8-sig")

    # Representative IDs per corpus need not use the same physical witness.
    df.drop(columns=["year_n", "edition_n", "edition_sort", "complete_score", "extraction_score"]).to_csv(
        outdir / "poem_occurrences_all.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(review, columns=[
        "occurrence_a", "occurrence_b", "author_a", "author_b", "title_a", "title_b",
        "gutenberg_a", "gutenberg_b", "text_similarity", "length_ratio",
        "reasons", "possible_excerpt", "decision", "notes"
    ]).to_csv(outdir / "review_queue.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(sorted(assigned.items()), columns=["occurrence_id", "canonical_poem_id"]).to_csv(
        outdir / "identity_registry.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(sorted(redirects), columns=["old_canonical_id", "new_canonical_id"]).to_csv(
        outdir / "canonical_id_redirects.csv", index=False, encoding="utf-8-sig")
    stats = [
        {"metric": "source_occurrences", "value": len(df)},
        {"metric": "canonical_poem_identities", "value": df.canonical_poem_id.nunique()},
        {"metric": "removed_duplicate_observations_in_union", "value": len(df) - df.canonical_poem_id.nunique()},
        {"metric": "unresolved_candidate_pairs", "value": sum(r["decision"] == "unresolved" for r in review)},
        {"metric": "pending_occurrences", "value": int(df.possible_duplicate_pending.sum())},
        {"metric": "date_conflict_occurrences", "value": int(df.date_conflict.sum())},
        {"metric": "analysis_ready_A", "value": sum(1 for _ in pd.read_csv(outdir / "analysis_ready_A.csv").itertuples()) if (outdir / "analysis_ready_A.csv").stat().st_size > 2 else 0},
        {"metric": "analysis_ready_B", "value": sum(1 for _ in pd.read_csv(outdir / "analysis_ready_B.csv").itertuples()) if (outdir / "analysis_ready_B.csv").stat().st_size > 2 else 0},
    ]
    pd.DataFrame(stats).to_csv(outdir / "audit_counts.csv", index=False)
    print(f"{len(df)} occurrences -> {df.canonical_poem_id.nunique()} provisionally distinct poems")
    print(f"{sum(r['decision']=='unresolved' for r in review)} pairs need human review")
    print(f"Wrote outputs to {outdir}")


if __name__ == "__main__":
    main()
