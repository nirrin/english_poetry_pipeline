#!/usr/bin/env python3
"""Build non-destructive hierarchy, D-ETM, segment, date, and retrieval audits.

Run from the repository root after pre_research_audit.py. Outputs are versioned
under hidden_motifs/runs/preflight_001 and never rewrite source model artifacts.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / "hidden_motifs/runs/preflight_001"
DIAG = RUN / "diagnostics"
OUT = RUN / "04_segment_provenance"
INPUTS = ROOT / "hidden_motifs/inputs"
FACETS = [f"F{i:02d}" for i in range(59)]


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def blankline_spans(poem_id: str, text: str) -> list[dict]:
    separators = list(re.finditer(r"\r?\n[ \t]*\r?\n(?:[ \t]*\r?\n)*", text))
    spans = []
    start = 0
    for match in separators:
        if text[start:match.start()].strip():
            spans.append((start, match.start()))
        start = match.end()
    if text[start:].strip():
        spans.append((start, len(text)))

    version = "blankline-v1"
    if not separators and spans:
        lines = list(re.finditer(r"[^\n]*(?:\n|$)", text))
        lines = [m for m in lines if m.start() < m.end() and text[m.start():m.end()].strip()]
        if len(lines) >= 4:
            spans = []
            for first in range(0, len(lines), 4):
                group = lines[first:first + 4]
                spans.append((group[0].start(), group[-1].end()))
            version = "line4-fallback-v1"
    rows = []
    for index, (start, end) in enumerate(spans):
        body = text[start:end]
        rows.append({
            "poem_id": poem_id,
            "segment_id": f"{poem_id}:s{index:04d}",
            "segment_index": index,
            "segment_text": body,
            "start_char": start,
            "end_char": end,
            "word_count": len(body.split()),
            "segmentation_version": version,
        })
    return rows


def audit_analysis_segments(poems: pd.DataFrame, segments: pd.DataFrame) -> dict:
    assert not segments.duplicated(["poem_id", "segment_id"]).any()
    assert not segments.duplicated(["poem_id", "segment_index"]).any()
    assert (segments.word_count > 0).all()
    by_id = {str(r.poem_id): r.poem_text for r in poems.itertuples(index=False)}
    for poem_id, group in segments.groupby("poem_id", sort=False):
        text = by_id[str(poem_id)]
        rows = group.sort_values("start_char")
        previous_end = 0
        for row in rows.itertuples(index=False):
            assert 0 <= row.start_char < row.end_char <= len(text)
            assert text[row.start_char:row.end_char] == row.segment_text
            assert row.start_char >= previous_end, f"Overlapping analysis segments: {poem_id}"
            assert not text[previous_end:row.start_char].strip(), f"Uncovered non-whitespace text: {poem_id}"
            previous_end = row.end_char
        assert not text[previous_end:].strip(), f"Uncovered trailing text: {poem_id}"
    assert set(segments.poem_id.astype(str)) == set(poems.poem_id.astype(str))
    return {
        "poems": int(poems.poem_id.nunique()),
        "segments": int(len(segments)),
        "median_segments_per_poem": float(segments.groupby("poem_id").size().median()),
        "fallback_poems": int(segments.loc[segments.segmentation_version.eq("line4-fallback-v1"), "poem_id"].nunique()),
        "offsets_exact": True,
        "nonoverlap_and_full_nonwhitespace_coverage": True,
        "version": "blankline-v1 with four-line fallback for single-block poems",
    }


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name in ("01_baseline", "02_specificity", "03_retrieval"):
        (RUN / name).mkdir(parents=True, exist_ok=True)

    # Canonical taxonomy tables: derive structural edges from the actual
    # crosswalk and submacro membership list, never from label similarity.
    macro = pd.read_csv(ROOT / "data/topics/two_tier_macro_catalog.csv")
    sub = pd.read_csv(ROOT / "data/topics/two_tier_submacro_catalog.csv")
    cross = pd.read_csv(ROOT / "data/topics/two_tier_hierarchy_crosswalk.csv")
    detailed = pd.read_csv(ROOT / "data/topics/two_tier_detailed_catalog.csv")
    macro["macro_id"] = pd.to_numeric(macro.macro_id, errors="raise").astype(int)
    sub["parent_macro_id"] = pd.to_numeric(sub.parent_macro_id, errors="raise").astype(int)
    cross["facet_id"] = pd.to_numeric(cross.facet_id, errors="raise").astype(int)
    memberships = []
    for r in sub.itertuples(index=False):
        ids = [int(x.strip()) for x in str(r.facet_ids).split(",") if x.strip()]
        memberships.extend({"facet_id": fid, "submacro_id": str(r.submacro_id), "macro_id": int(r.parent_macro_id)} for fid in ids)
    hierarchy = pd.DataFrame(memberships)
    hierarchy["facet_id"] = hierarchy.facet_id.map(lambda x: f"F{x:02d}")
    hierarchy["macro_id"] = hierarchy.macro_id.map(lambda x: f"M{x:02d}")
    hierarchy["taxonomy_version"] = "two-tier-run-2026-12-02"
    assert hierarchy.facet_id.is_unique and set(hierarchy.facet_id) == set(FACETS)
    assert hierarchy.submacro_id.nunique() == 35 and macro.macro_id.nunique() == 13
    submap = sub.set_index("submacro_id").parent_macro_id.to_dict()
    for r in hierarchy.itertuples(index=False):
        assert int(r.macro_id[1:]) == int(submap[r.submacro_id])
    expected_parent = cross.set_index("facet_id").parent_macro_id.to_dict()
    for r in hierarchy.itertuples(index=False):
        assert int(r.macro_id[1:]) == int(expected_parent[int(r.facet_id[1:])])
    hierarchy.to_csv(RUN / "01_baseline/facet_hierarchy.csv", index=False)
    macro_out = macro.rename(columns={"macro_title": "label"}).copy()
    macro_out["macro_id"] = macro_out.macro_id.map(lambda x: f"M{x:02d}")
    macro_out.to_csv(RUN / "01_baseline/macro_catalog.csv", index=False)
    sub_out = sub.rename(columns={"parent_macro_id": "macro_id", "submacro_title": "label"}).copy()
    sub_out["macro_id"] = sub_out.macro_id.map(lambda x: f"M{int(x):02d}")
    sub_out.to_csv(RUN / "01_baseline/submacro_catalog.csv", index=False)

    label_data = json.loads((ROOT / "data/topics/artifacts/hdbscan_soft_facet_labels.json").read_text())
    final_labels = label_data.get("final_labels", {})
    facet_catalog = detailed[["facet_id", "facet_label", "top_keywords"]].rename(
        columns={"facet_label": "original_label", "top_keywords": "evidence_keywords"}
    )
    facet_catalog["facet_id"] = facet_catalog.facet_id.map(lambda x: f"F{int(x):02d}")
    facet_catalog["reviewed_label"] = facet_catalog.facet_id.map(
        lambda f: final_labels.get(str(int(f[1:])), {}).get("title", "")
    )
    facet_catalog["review_status"] = facet_catalog.facet_id.map(
        lambda f: "reviewed" if final_labels.get(str(int(f[1:])), {}).get("review_note") else "unreviewed"
    )
    facet_catalog["label_version"] = label_data.get("prompt_version", "unknown")
    facet_catalog["evidence_reference"] = "data/topics/artifacts/hdbscan_soft_facet_labels.json; data/topics/two_tier_detailed_catalog.csv"
    facet_catalog.to_csv(RUN / "01_baseline/facet_catalog.csv", index=False)

    # Author/decade/period lexical summaries and transparent candidate coverage.
    d = pd.read_csv(INPUTS / "hdbscan_soft_membership_results.csv")
    overlap = pd.read_csv(DIAG / "lexical_overlap_by_poem.csv")
    hits = pd.read_csv(DIAG / "lexical_hits.csv")
    poems = pd.read_parquet(INPUTS / "canonical_poems.parquet")
    meta = d[["poem_id", "author", "year", "detm_profile_present"]].copy()
    meta["period"] = pd.cut(meta.year, [1798, 1837, 1881, 1901, 1914, 1930],
                             right=False, labels=["1798–1836", "1837–1880", "1881–1900", "1901–1913", "1914–1929"])
    meta["decade"] = (meta.year // 10) * 10
    meta["decade"] = meta.decade.map(lambda x: f"{int(x)}s")
    for group, name in (("period", "lexical_period_summary.csv"), ("decade", "lexical_decade_summary.csv"), ("author", "lexical_author_summary.csv")):
        rows = []
        for family, family_rows in overlap.groupby("family", sort=False):
            merged = family_rows.merge(meta[["poem_id", "detm_profile_present"]], on="poem_id", validate="one_to_one")
            for value, part in merged.groupby(group, observed=True, dropna=False):
                n = len(part)
                candidates = part.lexical.astype(bool)
                auth = part.loc[candidates, "author"] if "author" in part else pd.Series(dtype=str)
                counts = auth.value_counts()
                rows.append({
                    "family": family, group: value, "corpus_poems": n,
                    "lexical_candidates": int(candidates.sum()),
                    "direct_tier_candidates": int(part.lexical_direct.astype(bool).sum()),
                    "prevalence": float(candidates.mean()) if n else np.nan,
                    "unique_candidate_authors": int(auth.nunique()),
                    "leading_author": str(counts.index[0]) if len(counts) else "",
                    "leading_author_share": float(counts.iloc[0] / counts.sum()) if len(counts) else np.nan,
                    "author_hhi": float(((counts / counts.sum()) ** 2).sum()) if len(counts) else np.nan,
                    "detm_available_candidates": int(part.loc[candidates, "detm_profile_present"].sum()),
                    "detm_candidate_count": int(candidates.sum()),
                })
        pd.DataFrame(rows).to_csv(RUN / "03_retrieval" / name, index=False)

    # Retrieval/model overlap is descriptive only; lexical candidate lists are not truth labels.
    sets = []
    for family, part in overlap.groupby("family", sort=False):
        for method in ("lexical", "primary", "hard", "wm", "max", "adjusted"):
            selected = part[method].astype(bool)
            lex = part.lexical.astype(bool)
            intersection = int((selected & lex).sum())
            union = int((selected | lex).sum())
            sets.append({"family": family, "method": method, "candidate_n": int(selected.sum()),
                         "lexical_n": int(lex.sum()), "intersection_n": intersection,
                         "union_n": union, "jaccard": intersection / union if union else np.nan,
                         "lexical_share_of_method_candidates": intersection / int(selected.sum()) if selected.sum() else np.nan,
                         "unique_authors_in_method_candidates": int(part.loc[selected, "author"].nunique())})
    pd.DataFrame(sets).to_csv(RUN / "03_retrieval/lexical_model_overlap.csv", index=False)

    # Small, blinded-to-scores ambiguity and degree-review queues. They are
    # candidate examples, not human annotations.
    hits = hits.merge(meta[["poem_id", "author", "year", "period"]], on="poem_id", validate="many_to_one")
    ambiguous = hits[hits.tier.eq("ambiguous")].copy()
    amb_sample = ambiguous.groupby("family", group_keys=False).apply(
        lambda x: x.sort_values(["poem_id", "start"]).head(40), include_groups=True
    )
    amb_sample.to_csv(RUN / "03_retrieval/ambiguous_candidate_review_queue.csv", index=False)

    # Raw score-degree extremes with poem metadata/text length for a feasibility inspection.
    degree = pd.read_csv(DIAG / "poem_affinity_diagnostics.csv")
    with_text = degree.merge(poems[["poem_id", "poem_title", "book_title", "poem_text"]], on="poem_id", validate="one_to_one")
    with_text["word_count"] = with_text.poem_text.str.findall(r"\b\w+\b").str.len()
    high = with_text.sort_values(["supported_facets", "poem_id"], ascending=[False, True]).head(20).assign(sample="top_degree")
    low = with_text.sort_values(["supported_facets", "poem_id"], ascending=[True, True]).head(20).assign(sample="zero_or_low_degree")
    pd.concat([high, low], ignore_index=True).to_csv(RUN / "02_specificity/degree_extremes_for_review.csv", index=False)

    # D-ETM live theta reconstruction, row and ID provenance.
    detm_dir = ROOT / "data/detm/runs/detm_k30_delta0.005_seed42"
    theta_path = detm_dir / "theta_chunks.npy"
    chunk_path = ROOT / "data/detm/detm_chunk_metadata.parquet"
    theta = np.load(theta_path, mmap_mode="r")
    chunks = pd.read_parquet(chunk_path).reset_index(drop=True)
    assert theta.ndim == 2 and theta.shape == (len(chunks), 30)
    assert chunks.chunk_id.notna().all() and chunks.chunk_id.is_unique
    assert chunks.poem_id.notna().all()
    assert np.isfinite(theta).all() and (theta >= 0).all() and (theta <= 1).all()
    chunk_probs = pd.DataFrame(theta, columns=[f"T{i+1:02d}" for i in range(30)])
    chunk_probs.insert(0, "poem_id", chunks.poem_id.astype(str))
    chunk_probs["word_count"] = pd.to_numeric(chunks.word_count, errors="coerce").fillna(0).to_numpy()
    profiles = []
    for poem_id, part in chunk_probs.groupby("poem_id", sort=False):
        weights = part.word_count.to_numpy(float)
        if weights.sum() <= 0:
            weights = np.ones(len(part), dtype=float)
        values = np.average(part[[f"T{i+1:02d}" for i in range(30)]].to_numpy(float), axis=0, weights=weights)
        profiles.append({"poem_id": str(poem_id), **{f"T{i+1:02d}": v for i, v in enumerate(values)}})
    profiles = pd.DataFrame(profiles)
    assert profiles.poem_id.is_unique and profiles.poem_id.isin(d.poem_id).all()
    probability_columns = sorted([c for c in d if c.startswith("detm_probability__")])
    assert len(probability_columns) == 30
    csv_theta = d.set_index("poem_id")[probability_columns]
    profile_matrix = profiles.set_index("poem_id")[[f"T{i+1:02d}" for i in range(30)]]
    profile_matrix = profile_matrix.reindex(csv_theta.index)
    present = d.set_index("poem_id").detm_profile_present.astype(bool)
    max_error = float(np.abs(profile_matrix.loc[present].to_numpy() - csv_theta.loc[present].to_numpy()).max())
    missing_ids = sorted(set(d.poem_id.astype(str)) - set(profiles.poem_id.astype(str)))
    extra_ids = sorted(set(profiles.poem_id.astype(str)) - set(d.poem_id.astype(str)))
    assert len(missing_ids) == int((~present.to_numpy()).sum()) and not extra_ids
    assert max_error <= 1e-5
    pd.DataFrame({"poem_id": missing_ids}).to_csv(RUN / "01_baseline/detm_missing_poem_ids.csv", index=False)
    detm_summary = {
        "theta_path": str(theta_path.relative_to(ROOT)), "theta_sha256": sha(theta_path),
        "chunk_metadata_path": str(chunk_path.relative_to(ROOT)), "chunk_metadata_sha256": sha(chunk_path),
        "theta_shape": list(theta.shape), "chunk_rows": int(len(chunks)),
        "unique_chunk_ids": int(chunks.chunk_id.nunique()), "unique_poems": int(chunks.poem_id.nunique()),
        "chunks_with_nonpositive_word_count": int((pd.to_numeric(chunks.word_count, errors="coerce").fillna(0) <= 0).sum()),
        "reconstructed_poem_profiles": int(len(profiles)), "csv_profiles": int(present.sum()),
        "csv_missing_profiles": int((~present).sum()), "extra_theta_poem_ids": len(extra_ids),
        "max_abs_error_vs_csv_rounded_probabilities": max_error,
        "max_row_sum_error": float(np.abs(theta.sum(axis=1) - 1).max()),
        "pooling": "word_count-weighted arithmetic mean of per-chunk theta; equal weights only if a poem's chunk weights sum to zero",
        "eligibility_explanation": "The checked-in cross-pipeline manifest describes an older 8,064-poem/13,871-chunk run; it does not identify this 9,543-poem/16,258-chunk snapshot. Current missing IDs are enumerated; reason not assigned without a run-matched eligibility artifact.",
    }
    (RUN / "01_baseline/detm_reconstruction.json").write_text(json.dumps(detm_summary, indent=2))

    # Provisional date evidence, preserving the canonical year and available edition semantics.
    source = pd.read_csv(ROOT / "data/corpus/source_editions.csv", dtype={"gutenberg_id": str})
    book_dates = pd.read_csv(ROOT / "data/corpus/book_level_date_registry.csv", dtype={"gutenberg_id": str})
    canonical = poems.copy()
    canonical["gutenberg_id"] = canonical.gutenberg_id.astype(str)
    date = canonical.merge(source[["gutenberg_id", "source_title", "source_authors", "source_edition_year", "source_type"]], on="gutenberg_id", how="left", validate="many_to_one")
    date = date.merge(book_dates[["gutenberg_id", "canonical_volume_year", "collection_type", "is_retrospective_volume", "bibliographic_rationale"]], on="gutenberg_id", how="left", validate="many_to_one")
    date["operational_year"] = date.year.astype("Int64")
    date["composition_year_min"] = pd.NA
    date["composition_year_max"] = pd.NA
    date["first_publication_year_min"] = pd.NA
    date["first_publication_year_max"] = pd.NA
    date["date_type"] = "canonical poem year; exact semantic basis varies by source/record"
    date["date_source"] = np.where(date.canonical_volume_year.notna(), "poem catalog plus book-level date registry", "poem catalog only")
    date["confidence"] = np.where(date.canonical_volume_year.notna(), "provisional collection/date-policy evidence", "unverified")
    date["issue_flag"] = np.where(date.canonical_volume_year.isna(), "no matched book-level registry", "confirm poem-level date versus collection edition semantics")
    date[["poem_id", "gutenberg_id", "poem_title", "author", "operational_year", "composition_year_min", "composition_year_max", "first_publication_year_min", "first_publication_year_max", "canonical_volume_year", "source_edition_year", "source_type", "collection_type", "is_retrospective_volume", "date_type", "date_source", "confidence", "bibliographic_rationale", "issue_flag"]].to_csv(RUN / "04_segment_provenance/poem_dates.csv", index=False)

    # Exact reconstruction of the current model segment split, cached vectors,
    # centroid scores and all three poem aggregations.
    spec = importlib.util.spec_from_file_location("two_tier_discovery", ROOT / "scripts/30_run_two_tier_discovery.py")
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    canonical = pd.read_parquet(INPUTS / "canonical_poems.parquet")
    analysis_rows = []
    for row in canonical.itertuples(index=False):
        analysis_rows.extend(blankline_spans(str(row.poem_id), str(row.poem_text)))
    analysis = pd.DataFrame(analysis_rows)
    segment_audit = audit_analysis_segments(canonical, analysis)
    analysis.to_parquet(OUT / "analysis_segments.parquet", index=False)

    model = module.load_sentence_transformer("all-MiniLM-L6-v2", "cpu")
    model.max_seq_length = min(8192, int(model.max_seq_length))
    model_texts, model_ids, model_weights, model_indices, model_start, model_end = [], [], [], [], [], []
    source_by_id = dict(zip(canonical.poem_id.astype(str), canonical.poem_text.astype(str)))
    cache_hash = hashlib.sha256()
    for row in canonical.itertuples(index=False):
        poem_id = str(row.poem_id)
        units = module.stanza_units(str(row.poem_text), model.tokenizer, int(model.max_seq_length))
        cursor = 0
        for index, (body, weight) in enumerate(units):
            cache_hash.update(poem_id.encode("utf-8")); cache_hash.update(b"\0")
            cache_hash.update(body.encode("utf-8")); cache_hash.update(b"\1")
            found = source_by_id[poem_id].find(body, cursor)
            if found >= 0:
                start, end = found, found + len(body)
                cursor = end
            else:
                start = end = None
            model_ids.append(poem_id); model_indices.append(index); model_texts.append(body); model_weights.append(weight)
            model_start.append(start); model_end.append(end)
    cache_key = cache_hash.hexdigest()[:16]
    cache_path = ROOT / f"data/cache/parsed_poem_stanza_embeddings_{cache_key}.npy"
    if not cache_path.exists():
        raise FileNotFoundError(f"Exact model segment embedding cache not found: {cache_path}")
    stanza_embeddings = np.load(cache_path, mmap_mode="r")
    assert stanza_embeddings.shape == (len(model_texts), 384)
    model_segments = pd.DataFrame({
        "poem_id": model_ids,
        "model_segment_id": [f"{pid}:m{i:04d}" for pid, i in zip(model_ids, model_indices)],
        "model_segment_index": model_indices,
        "model_input_text": model_texts,
        "model_word_count": model_weights,
        "pooling_weight": model_weights,
        "source_start_char": model_start,
        "source_end_char": model_end,
        "segmentation_version": "stanza_units-v1; source offsets recovered only for exact contiguous substring",
        "embedding_model_id": "sentence-transformers/all-MiniLM-L6-v2",
        "embedding_model_revision": "local snapshot 1110a243fdf4706b3f48f1d95db1a4f5529b4d41",
    })
    assert not model_segments.duplicated(["poem_id", "model_segment_id"]).any()
    model_segments.to_parquet(OUT / "model_segments.parquet", index=False)

    review = json.loads((ROOT / "data/topics/two_tier_soft_membership_review.json").read_text())
    score_export = np.load(ROOT / "data/topics/two_tier_soft_membership_vectors.npz")
    ids = score_export["poem_ids"].astype(str).tolist()
    fids = score_export["facet_ids"].astype(int).tolist()
    assignments = pd.read_parquet(ROOT / "data/topics/two_tier_assignments_all.parquet")
    labels = d.set_index("poem_id").loc[ids, "soft_hdbscan_hard_facet_id"].to_numpy(int)
    poem_embeddings = np.load(ROOT / "data/cache/parsed_poems_embeddings.npy", mmap_mode="r")
    assert poem_embeddings.shape[0] == len(ids)
    from src.soft_membership import aggregate_stanza_memberships, compute_embedding_soft_affinities
    fitted, centroids = compute_embedding_soft_affinities(poem_embeddings, labels, fids)
    npz_fitted = score_export["fitted_poem_membership_scores"]
    fitted_error = float(np.abs(fitted - npz_fitted).max())
    assert fitted_error < 1e-6
    stanza_scores, _ = compute_embedding_soft_affinities(
        stanza_embeddings, np.full(len(stanza_embeddings), -1), fids, centroids=centroids
    )
    reproduced = {}
    for method in ("weighted_mean", "mean", "max"):
        poem_order, matrix = aggregate_stanza_memberships(stanza_scores, model_ids, model_weights, method)
        assert poem_order == ids
        reproduced[method] = matrix
    errors = {method: float(np.abs(reproduced[method] - score_export[method]).max()) for method in reproduced}
    assert max(errors.values()) < 1e-6
    segment_affinities = pd.DataFrame(stanza_scores, columns=FACETS)
    segment_affinities.insert(0, "model_segment_id", model_segments.model_segment_id)
    segment_affinities.insert(0, "poem_id", model_segments.poem_id)
    segment_affinities.to_parquet(OUT / "model_segment_affinities.parquet", index=False)
    recon = {
        "source_script": "scripts/30_run_two_tier_discovery.py",
        "source_script_sha256": sha(ROOT / "scripts/30_run_two_tier_discovery.py"),
        "model_segment_count": len(model_segments), "embedding_cache": str(cache_path.relative_to(ROOT)),
        "embedding_cache_sha256": sha(cache_path), "reproduced_cache_key": cache_key,
        "embedding_shape": list(stanza_embeddings.shape), "exact_text_and_order_match_cache_key": cache_key == "e8c184dd2758b192",
        "model_segments_with_exact_source_offsets": int(model_segments.source_start_char.notna().sum()),
        "model_segments_without_recoverable_exact_offsets": int(model_segments.source_start_char.isna().sum()),
        "fitted_poem_matrix_max_abs_reconstruction_error": fitted_error,
        "stanza_aggregation_max_abs_reconstruction_error": errors,
        "pooling_weight": "regex word count per model chunk (same stanza_units return value as upstream)",
        "centroids": "normalized mean of cached normalized poem embeddings grouped by final hard facet id; outlier -1 excluded",
        "analysis_segmentation": segment_audit,
    }
    (OUT / "segment_reconstruction_report.json").write_text(json.dumps(recon, indent=2, ensure_ascii=False))

    # Artifact inventory states availability and limitations rather than assuming artifacts exist.
    artifacts = [
        ("canonical_poems", "data/corpus/parsed_poems.parquet", "poem_id", "available; full canonical text"),
        ("analysis_segments", str((OUT / "analysis_segments.parquet").relative_to(ROOT)), "poem_id+segment_id", "generated with exact offsets; blank-line and four-line fallback"),
        ("model_segments", str((OUT / "model_segments.parquet").relative_to(ROOT)), "poem_id+model_segment_id", "exact upstream chunk texts; some source offsets not recoverable because headings/paragraphs are merged"),
        ("model_segment_affinities", str((OUT / "model_segment_affinities.parquet").relative_to(ROOT)), "poem_id+model_segment_id", "reconstructed from exact cached embeddings and final facet centroids"),
        ("facet_centroids", "reconstructed from data/cache/parsed_poems_embeddings.npy and final poem labels", "F00-F58", "available by reproducible reconstruction; not persisted as a standalone upstream file"),
        ("D-ETM theta chunks", str(theta_path.relative_to(ROOT)), "row-aligned to chunk metadata", "available; 16,258 x 30 current snapshot"),
        ("D-ETM chunk metadata", str(chunk_path.relative_to(ROOT)), "chunk_id", "available; unique IDs validated"),
        ("date sources", "data/corpus/source_editions.csv; data/corpus/book_level_date_registry.csv", "gutenberg_id", "available; collection/edition evidence does not establish composition date"),
        ("previous native-membership export", "not found in current workspace", "unknown", "unavailable; provenance-only artifact was not modified or fabricated"),
    ]
    pd.DataFrame(artifacts, columns=["artifact", "path", "key", "availability_and_limitations"]).to_csv(RUN / "04_segment_provenance/artifact_inventory.csv", index=False)

    dictionary = [
        ("poem_id", "Stable corpus key used for all joins", "string"),
        ("period", "Exploratory inclusive date bin based on operational CSV year", "categorical"),
        ("soft_*_Fxx", "Independent original-space centroid cosine affinities, clipped to [0,1]; not probabilities", "float"),
        ("hard_facet_id", "Final Two-Tier hard facet after BERTopic embedding-based outlier reduction; -1 is residual noise", "integer"),
        ("primary_facet_id", "Primary semantic-affinity assignment; may differ from hard HDBSCAN-derived facet", "integer"),
        ("analysis_segments", "Non-overlapping blank-line stanzas; single-block fallback uses four physical lines", "text+exact offsets"),
        ("model_segments", "Upstream stanza/chunk inputs used for stanza-level soft scoring; headings may be merged", "text; exact offsets only when direct exact substring found"),
        ("D-ETM probability", "Word-count-weighted poem theta re-aggregated from chunk theta", "30-topic simplex"),
    ]
    pd.DataFrame(dictionary, columns=["field", "definition", "representation"]).to_csv(RUN / "04_segment_provenance/data_dictionary.csv", index=False)

    # Record baseline and historical conflicts with explicit scope and evidence.
    audit = json.loads((DIAG / "manifest.json").read_text())
    old_process = ROOT / "data/topics/poetry_topic_discovery_process.html"
    old_text = old_process.read_text(errors="ignore") if old_process.exists() else ""
    metrics = pd.DataFrame([
        {"metric": "hard/soft top-facet alignment", "reported_a": audit.get("html_pre_export_audit", {}).get("hard_soft_match_rate"), "reported_b": float(pd.read_csv(DIAG / "aggregation_audit.csv").query("method == 'weighted_mean'").hard_match_rate.iloc[0]), "provenance": "A: poem-level fitted embeddings vs final labels in two_tier_soft_membership_vectors.npz; B: exported stanza scores aggregated to poem, checked against same poem hard label", "status": "stage/granularity-specific; both retained"},
        {"metric": "median own-facet affinity", "reported_a": audit.get("html_pre_export_audit", {}).get("median_own_facet_affinity"), "reported_b": float(pd.read_csv(DIAG / "aggregation_audit.csv").query("method == 'weighted_mean'").own_median.iloc[0]), "provenance": "same distinction as hard/soft alignment", "status": "stage/granularity-specific; both retained"},
        {"metric": "residual outliers", "reported_a": int(pd.read_csv(INPUTS / "hdbscan_soft_membership_results.csv").soft_hdbscan_residual_outlier.sum()), "reported_b": 1742 if "1,742" in old_text else np.nan, "provenance": "Current 59-facet poem export vs older embedded process explainer; older explainer reports 52 facets", "status": "older metric superseded; old poem-level ID set unavailable for setwise reconciliation"},
        {"metric": "D-ETM modeled poems", "reported_a": int(audit["detm_present"]), "reported_b": 8064, "provenance": "A: live theta_chunks.npy + current chunk metadata + CSV; B: checked-in cross-pipeline manifest run exp_run_20261127_canonical", "status": "different snapshots; historical 8,064/13,871 manifest superseded for current output; missing reason for 2,580 current-corpus poems not established"},
        {"metric": "hard vs primary facet disagreements", "reported_a": int(audit["hard_primary_disagree"]), "reported_b": np.nan, "provenance": "soft hard facet vs Two-Tier primary facet, poem ID aligned", "status": "different assignment concepts; 3,158 rows, not an export join error"},
        {"metric": "dashboard vector rounding", "reported_a": max(float(audit[f"html_{m}_max_abs_diff"]) for m in ("weighted_mean", "mean", "max")), "reported_b": 0.00005, "provenance": "inlined dashboard rows joined by poem_id against CSV", "status": "within expected JSON rounding tolerance; hard facet IDs exactly match"},
    ])
    metrics.to_csv(RUN / "01_baseline/metric_provenance.csv", index=False)

    unresolved = """# Unresolved issues and scope decisions

- The plan's literal input filenames (`hdbscan_soft_membership_results(1).csv`, timestamped dashboard, and `hidden_motifs_research_plan_v1_1.md`) were not present. This run freezes the current regenerated CSV/dashboard and the available `thesis_proposal_dh_metapoetics.md`; that proposal addresses a different question, so it was not edited.
- The old native HDBSCAN membership export is unavailable in this checkout. It was not reconstructed from current cosine affinities.
- Alignment figures 86.5% / median 0.6723 describe fitted poem embeddings compared with final poem labels. Figures 60.82% / median 0.5474 describe stanza/chunk affinities pooled to poems and then compared with poem labels. The aggregation smooths and shifts the argmax; neither statistic substitutes for the other.
- The current residual-outlier count is 1,785. A stale embedded process guide describes 52 facets and 1,742 residual outliers. Its original poem-ID set is unavailable, preventing an exact set comparison.
- Current D-ETM artifacts reconstruct 9,543 poems from 16,258 chunks. The checked-in 8,064/13,871 manifest belongs to an earlier snapshot; the current 2,580 missing canonical IDs can be listed, but no run-matched eligibility register explains all exclusions.
- Current facet-to-submacro-to-macro mappings are reconciled from the authoritative crosswalk and explicit submacro membership catalog: 59 facets, 35 submacros, 13 macros. The observed primary-facet/macro crosstab is descriptive and is not used to infer taxonomy edges.
- Full canonical texts and independent lexical candidates are available. Lexical candidate presence is not human-verified motif presence. The blinded feasibility sample is prepared, but no human annotation is claimed; this remains a decision point for WP3.
- Original model segment embeddings are cached and the split/hash, centroid affinities, and all three poem aggregations reconstruct to <1e-6. Exact source offsets can be recovered for only a subset of the model inputs because the upstream preprocessing strips and merges paragraph/headings; localization claims use the separate exact-offset analysis segmentation.
- CSV years and book/edition records provide operational date evidence. They do not, by themselves, verify composition dates or poem-level first-publication dates. Date-sensitive interpretation remains qualified pending targeted bibliographic review.
- The pre-research research-question plan was provided, but its named proposal v1.1 was absent. The available thesis proposal is about meta-poetics; no replacement proposal v1.2 was drafted against a different question.
"""
    (RUN / "unresolved_issues.md").write_text(unresolved)

    print(json.dumps({"hierarchy": {"facets": hierarchy.facet_id.nunique(), "submacros": sub.submacro_id.nunique(), "macros": macro.macro_id.nunique()},
                      "analysis_segments": segment_audit, "model_segments": len(model_segments),
                      "model_segment_offsets_recovered": int(model_segments.source_start_char.notna().sum()),
                      "D-ETM": detm_summary, "reconstruction": recon}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
