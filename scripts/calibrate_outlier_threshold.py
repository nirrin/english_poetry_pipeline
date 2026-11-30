#!/usr/bin/env python3
"""Calibrate BERTopic embedding outlier reassignment with blinded LLM judgments.

Stages:
  candidates: rerun the fixed raw HDBSCAN fit and draw a stratified audit sample.
  judge:      have a primary and independent secondary Ollama model judge matches.
  analyze:    sweep similarity cutoffs and choose maximum coverage meeting the
              predeclared precision floor with a bootstrap lower confidence bound.

Raw poem text remains in data/cache; committed outputs contain judgments and
short textual evidence, not duplicate corpus text.
"""
from __future__ import annotations

import argparse
import json
import logging
import math
import urllib.request
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
from bertopic import BERTopic
from bertopic.vectorizers import ClassTfidfTransformer
from hdbscan import HDBSCAN
from sklearn.feature_extraction import text
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from umap import UMAP

from src.config import POETIC_STOPWORDS

ROOT = Path(__file__).resolve().parent.parent
LOG = logging.getLogger("outlier_calibration")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

SCHEMA = {
    "type": "object",
    "properties": {
        "verdict": {"type": "string", "enum": ["strong_match", "partial_match", "no_match", "ambiguous"]},
        "selected_rank": {"type": "integer", "minimum": 0, "maximum": 3},
        "confidence": {"type": "number", "minimum": 0, "maximum": 1},
        "evidence": {"type": "string"},
    },
    "required": ["verdict", "selected_rank", "confidence", "evidence"],
}

RUBRIC = """Judge whether one of the candidate facet themes is a defensible fit for this poem.
Strong match means the poem's central subject, situation, imagery, or voice clearly
fits the facet. A shared word alone is insufficient. Partial means only a secondary
or weak connection. No match means none fits. Ambiguous means two or more are equally
plausible or the poem is too unclear. Choose the best candidate rank (1=best embedding
match, 2=second, 3=third), or 0 for none. Judge the poem itself, not the candidate rank.
Do not infer from author, date, or similarity scores; those are intentionally withheld.
Return concise text evidence from the poem and valid JSON only."""


def build_raw_candidates(args: argparse.Namespace) -> Path:
    corpus_path = ROOT / args.parquet
    embeddings_path = ROOT / args.embeddings
    df = pd.read_parquet(corpus_path).reset_index(drop=True)
    docs = df["poem_text"].fillna("").astype(str).tolist()
    embeddings = np.load(embeddings_path)
    if len(docs) != len(embeddings):
        raise ValueError(f"Corpus/embedding mismatch: {len(docs)} vs {len(embeddings)}")

    # Keep UMAP/HDBSCAN configuration identical to scripts/30; lexical vectorizer
    # affects topic descriptions but not the raw UMAP/HDBSCAN assignments.
    umap_model = UMAP(n_neighbors=25, n_components=5, min_dist=0.0, metric="cosine", random_state=42)
    cluster_model = HDBSCAN(min_cluster_size=30, min_samples=2, metric="euclidean",
                            cluster_selection_method="leaf", prediction_data=True)
    vectorizer = CountVectorizer(stop_words=sorted(text.ENGLISH_STOP_WORDS.union(POETIC_STOPWORDS)),
                                 token_pattern=r"(?u)\b[a-zA-Z]{3,}\b", ngram_range=(1, 2), min_df=2)
    model = BERTopic(embedding_model=None, umap_model=umap_model, hdbscan_model=cluster_model,
                     vectorizer_model=vectorizer,
                     ctfidf_model=ClassTfidfTransformer(bm25_weighting=True, reduce_frequent_words=True),
                     calculate_probabilities=False, verbose=False)
    raw_topics, _ = model.fit_transform(docs, embeddings=embeddings)
    raw_topics = np.asarray(raw_topics, dtype=int)
    outlier_idx = np.flatnonzero(raw_topics == -1)
    topic_ids = sorted(set(raw_topics.tolist()) - {-1})
    topic_embeddings = np.asarray(model.topic_embeddings_)[model._outliers:]
    if topic_embeddings.shape[0] != len(topic_ids):
        raise ValueError(f"Topic embedding alignment mismatch: {topic_embeddings.shape[0]} rows for {len(topic_ids)} topics")
    similarities = cosine_similarity(embeddings[outlier_idx], topic_embeddings)
    if not np.allclose(similarities.max(axis=1), np.maximum(similarities.max(axis=1), 0)):
        raise ValueError("Unexpected similarity matrix")

    info = model.get_topic_info().set_index("Topic")
    topic_cards = {}
    for fid in topic_ids:
        words = [str(word) for word, _ in model.get_topic(fid)[:10] if word]
        top_docs = model.representative_docs_.get(fid, [])[:2]
        topic_cards[fid] = {
            "rank": None,
            "facet_id": int(fid),
            "description": " / ".join(words[:5]) or f"Topic {fid}",
            "keywords": words,
            "examples": [str(doc).replace("\n", " ")[:240] for doc in top_docs],
            "cluster_size": int(info.loc[fid, "Count"]) if fid in info.index else 0,
        }

    year_col = "first_publication_year"
    years = df[year_col].fillna("").astype(str) if year_col in df else pd.Series([""] * len(df))
    word_counts = np.array([len(doc.split()) for doc in docs])
    rows = []
    for row_i, poem_i in enumerate(outlier_idx):
        order = np.argsort(-similarities[row_i])[:3]
        candidates = []
        for rank, topic_pos in enumerate(order, start=1):
            card = dict(topic_cards[topic_ids[int(topic_pos)]])
            card["rank"] = rank
            candidates.append(card)
        year = years.iloc[poem_i]
        try:
            y = int(year[:4])
            era = "Romantic" if y <= 1839 else "Early Victorian" if y <= 1869 else "Late Victorian" if y <= 1899 else "Modernist"
        except ValueError:
            era = "Unknown"
        rows.append({
            "row_index": int(poem_i),
            "poem_id": str(df.iloc[poem_i].get("poem_id", df.iloc[poem_i].get("id", poem_i))),
            "title": str(df.iloc[poem_i].get("title", "Untitled")),
            "author": str(df.iloc[poem_i].get("author", "Unknown")),
            "publication_year": year,
            "era": era,
            "word_count": int(word_counts[poem_i]),
            "text": docs[poem_i],
            "max_similarity": float(similarities[row_i, order[0]]),
            "second_similarity": float(similarities[row_i, order[1]]) if len(order) > 1 else 0.0,
            "top_gap": float(similarities[row_i, order[0]] - similarities[row_i, order[1]]) if len(order) > 1 else 1.0,
            "candidates": candidates,
        })

    outdir = ROOT / args.work_dir
    outdir.mkdir(parents=True, exist_ok=True)
    # Quantile bins balance score coverage; era is a second sampling stratum.
    all_df = pd.DataFrame(rows)
    all_df["score_bin"] = pd.qcut(all_df["max_similarity"], q=8, labels=False, duplicates="drop")
    groups = list(all_df.groupby(["score_bin", "era"], dropna=False, observed=True))
    n_total = min(args.sample_size, len(all_df))
    sizes = [len(g) for _, g in groups]
    ideal = [n_total * n / sum(sizes) for n in sizes]
    quotas = [min(size, int(math.floor(q))) for size, q in zip(sizes, ideal)]
    remainder = n_total - sum(quotas)
    order = sorted(range(len(groups)), key=lambda i: ideal[i] - quotas[i], reverse=True)
    for i in order:
        if remainder <= 0:
            break
        if quotas[i] < sizes[i]:
            quotas[i] += 1
            remainder -= 1
    selected = []
    for (key, group), quota in zip(groups, quotas):
        chosen = group.sample(n=quota, random_state=args.seed) if quota < len(group) else group.copy()
        chosen = chosen.copy()
        chosen["sample_stratum"] = f"{key[0]}|{key[1]}"
        chosen["sample_weight"] = len(group) / max(1, quota)
        selected.extend(chosen.to_dict("records"))
    with (outdir / "cases.jsonl").open("w", encoding="utf-8") as f:
        for row in selected:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    manifest = [{k: row[k] for k in ("poem_id", "title", "author", "publication_year", "era", "word_count",
                                      "max_similarity", "second_similarity", "top_gap", "sample_stratum", "sample_weight")}
                for row in selected]
    pd.DataFrame(manifest).to_csv(ROOT / args.output_dir / "outlier_calibration_sample.csv", index=False)
    summary = {
        "corpus_size": len(df), "raw_hdbscan_outliers": len(rows), "sample_size": len(selected),
        "seed": args.seed, "stratification": "max-similarity quantile x literary era",
        "similarity_method": "cosine_similarity(outlier document embeddings, BERTopic topic_embeddings_)",
        "embedding_model": args.embedding_model, "topic_count": len(topic_ids),
    }
    (ROOT / args.output_dir / "candidate_sample_design.json").write_text(json.dumps(summary, indent=2) + "\n")
    LOG.info("Raw outliers=%d; stratified LLM sample=%d", len(rows), len(selected))
    return outdir / "cases.jsonl"


def load_cases(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def judgment_prompt(case: dict) -> str:
    words = case["text"].split()
    truncated = len(" ".join(words)) > 3000
    if truncated:
        half = max(1, min(len(words) // 2, 350))
        poem = " ".join(words[:half]) + "\n[...middle omitted for length...]\n" + " ".join(words[-half:])
    else:
        poem = case["text"]
    cards = []
    for c in case["candidates"]:
        examples = "\n".join(f"  - {x[:160]}" for x in c.get("examples", [])[:1])
        cards.append(f"Candidate {c['rank']}: {c['description']}\nKeywords: {', '.join(c['keywords'][:6])}\nCluster example:\n{examples}")
    return f"{RUBRIC}\n\nPOEM TEXT:\n{poem}\n\nCANDIDATE FACETS:\n" + "\n\n".join(cards)


def ollama_judge(model: str, prompt: str) -> dict:
    last_error = None
    for num_predict in (256, 512, 768):
        request_body = json.dumps({
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "format": SCHEMA,
            "stream": False,
            "options": {"temperature": 0, "num_predict": num_predict},
        }).encode("utf-8")
        request = urllib.request.Request("http://127.0.0.1:11434/api/chat", data=request_body,
                                         headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(request, timeout=600) as response:
            payload = json.loads(response.read().decode("utf-8"))
        try:
            return json.loads(payload["message"]["content"])
        except (KeyError, json.JSONDecodeError) as exc:
            last_error = exc
    raise ValueError(f"Model did not return valid judgment JSON after retries: {last_error}")


def judge_cases(args: argparse.Namespace) -> None:
    cases = load_cases(ROOT / args.work_dir / "cases.jsonl")
    outdir = ROOT / args.output_dir
    outdir.mkdir(parents=True, exist_ok=True)
    primary_path = outdir / "qwen_judgments.jsonl"
    secondary_path = outdir / "llama_judgments.jsonl"
    for model, path, limit in ((args.model, primary_path, len(cases)),
                               (args.secondary_model, secondary_path, min(args.secondary_sample_size, len(cases)))):
        completed = {}
        if path.exists():
            for line in path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    item = json.loads(line)
                    completed[item["poem_id"]] = item
        # The second model checks a reproducible score-stratified subset.
        if limit < len(cases):
            subset = pd.DataFrame(cases).sample(n=limit, random_state=args.seed + 17)
            subset_ids = set(subset["poem_id"].astype(str))
            selected_cases = [c for c in cases if c["poem_id"] in subset_ids]
        else:
            selected_cases = cases
        with path.open("a", encoding="utf-8") as f:
            for i, case in enumerate(selected_cases, start=1):
                if case["poem_id"] in completed:
                    continue
                result = ollama_judge(model, judgment_prompt(case))
                result.update({
                    "poem_id": case["poem_id"], "verdict": str(result["verdict"]), "model": model,
                    "selected_rank": int(result["selected_rank"]), "confidence": float(result["confidence"]),
                })
                f.write(json.dumps(result, ensure_ascii=False) + "\n")
                f.flush()
                if i % 25 == 0:
                    LOG.info("%s judged %d/%d", model, i, len(selected_cases))
    LOG.info("LLM judgments saved: %s; %s", primary_path, secondary_path)


def analyze(args: argparse.Namespace) -> None:
    outdir = ROOT / args.output_dir
    cases = pd.DataFrame(load_cases(ROOT / args.work_dir / "cases.jsonl"))
    qwen = pd.read_json(outdir / "qwen_judgments.jsonl", lines=True)
    cases = cases.merge(qwen, on="poem_id", validate="one_to_one")
    cases["strong_correct"] = (cases["verdict"] == "strong_match") & (cases["selected_rank"] == 1)
    llama_path = outdir / "llama_judgments.jsonl"
    llama = pd.read_json(llama_path, lines=True) if llama_path.exists() and llama_path.stat().st_size else None
    if llama is not None and len(llama):
        llama_by_id = llama.set_index("poem_id")
        for row_index, case in cases.iterrows():
            if case["poem_id"] in llama_by_id.index:
                ll = llama_by_id.loc[case["poem_id"]]
                cases.loc[row_index, "strong_correct"] = bool(
                    case["strong_correct"] and ll["verdict"] == "strong_match" and int(ll["selected_rank"]) == 1
                )
    thresholds = np.round(np.arange(0.30, 0.901, 0.01), 2)
    rng = np.random.default_rng(args.seed + 99)
    stratum_groups = [g.index.to_numpy() for _, g in cases.groupby("sample_stratum", sort=False)]
    weights = cases["sample_weight"].to_numpy(float)
    score = cases["max_similarity"].to_numpy(float)
    good = cases["strong_correct"].to_numpy(bool)
    total_raw = int(json.loads((outdir / "candidate_sample_design.json").read_text())["raw_hdbscan_outliers"])
    boot = {t: [] for t in thresholds}
    point = {}
    for t in thresholds:
        accepted = score >= t
        denominator = float(weights[accepted].sum())
        numerator = float(weights[accepted & good].sum())
        precision = numerator / denominator if denominator else None
        coverage = denominator / total_raw if total_raw else 0.0
        point[t] = (precision, coverage, int(accepted.sum()), denominator)
    for _ in range(args.bootstrap_replicates):
        idx = np.concatenate([rng.choice(group, size=len(group), replace=True) for group in stratum_groups])
        w, s, g = weights[idx], score[idx], good[idx]
        for t in thresholds:
            accepted = s >= t
            denom = float(w[accepted].sum())
            if denom:
                boot[t].append(float(w[accepted & g].sum() / denom))
    rows = []
    for t in thresholds:
        precision, coverage, sample_n, pop_est = point[t]
        ci = np.percentile(boot[t], [2.5, 97.5]).tolist() if boot[t] else [None, None]
        rows.append({"threshold": float(t), "estimated_precision": precision,
                     "precision_ci95_low": ci[0], "precision_ci95_high": ci[1],
                     "estimated_coverage": coverage, "estimated_reassigned_count": round(coverage * total_raw),
                     "estimated_remaining_outliers": round((1 - coverage) * total_raw),
                     "accepted_sample_n": sample_n, "estimated_accepted_population": round(pop_est)})
    sweep = pd.DataFrame(rows)
    sweep.to_csv(outdir / "threshold_sweep.csv", index=False)
    eligible = sweep[(sweep["precision_ci95_low"] >= args.precision_floor) & (sweep["accepted_sample_n"] >= args.min_accepted_sample)]
    selected = float(eligible.sort_values("threshold").iloc[0]["threshold"]) if len(eligible) else None

    agreement = None
    if llama is not None and len(llama):
        both = qwen.merge(llama[["poem_id", "verdict", "selected_rank"]], on="poem_id", suffixes=("_qwen", "_llama"))
        if len(both):
            both["same_verdict"] = both["verdict_qwen"] == both["verdict_llama"]
            both["both_strong_top1"] = ((both["verdict_qwen"] == "strong_match") & (both["selected_rank_qwen"] == 1) &
                                         (both["verdict_llama"] == "strong_match") & (both["selected_rank_llama"] == 1))
            agreement = {"n_double_judged": int(len(both)),
                         "verdict_agreement": round(float(both["same_verdict"].mean()), 4),
                         "strong_top1_agreement": round(float(both["both_strong_top1"].mean()), 4),
                         "qwen_model": args.model, "second_model": args.secondary_model}
            both.to_csv(outdir / "double_judgments.csv", index=False)

    primary_at_055 = sweep.loc[np.isclose(sweep["threshold"], 0.55)].iloc[0].to_dict()
    selected_row = None
    if selected is not None:
        selected_row = sweep.loc[np.isclose(sweep["threshold"], selected)].iloc[0].to_dict()
    diagnostic_threshold = selected if selected is not None else 0.55
    cases["length_bucket"] = pd.cut(cases["word_count"], bins=[-1, 99, 299, float("inf")],
                                    labels=["short (<100 words)", "medium (100–299)", "long (300+)"])
    subgroup_diagnostics = {}
    for field in ("era", "length_bucket", "author"):
        grouped = {}
        for value, group in cases.groupby(field, dropna=False, observed=True):
            if len(group) < 8:
                continue
            accepted = group["max_similarity"].to_numpy(float) >= diagnostic_threshold
            w = group["sample_weight"].to_numpy(float)
            good_group = group["strong_correct"].to_numpy(bool)
            accepted_weight = float(w[accepted].sum())
            population_weight = float(w.sum())
            grouped[str(value)] = {
                "judged_sample_n": int(len(group)),
                "estimated_noise_poems": round(population_weight),
                "estimated_assigned_poems": round(accepted_weight),
                "estimated_coverage": round(accepted_weight / population_weight, 4) if population_weight else 0.0,
                "estimated_precision": round(float(w[accepted & good_group].sum() / accepted_weight), 4) if accepted_weight else None,
            }
        subgroup_diagnostics[field] = grouped
    report = {
        "status": "calibrated" if selected is not None else "no_cutoff_met_precision_floor",
        "selected_threshold": selected,
        "precision_floor": args.precision_floor,
        "selection_rule": "lowest cutoff with bootstrap 95% lower precision bound >= floor and at least min_accepted_sample judged accepts; this maximizes estimated coverage",
        "min_accepted_sample": args.min_accepted_sample,
        "bootstrap_replicates": args.bootstrap_replicates,
        "sample_size": int(len(cases)), "raw_hdbscan_outliers": total_raw,
        "judgment_positive_definition": "strong_match and judge selected BERTopic's top-cosine candidate rank 1; partial, none, ambiguous, or another rank count as incorrect. On the independent double-judged subset, both models must agree on strong_match/rank 1.",
        "primary_judge": args.model, "secondary_judge": args.secondary_model,
        "secondary_model_agreement": agreement,
        "metrics_at_previous_0_55": primary_at_055,
        "selected_threshold_metrics": selected_row,
        "subgroup_diagnostics_threshold": diagnostic_threshold,
        "subgroup_diagnostics": subgroup_diagnostics,
        "eligible_cutoff_count": int(len(eligible)),
        "limitations": ["LLM judgments are a proxy, not human literary adjudication.",
                        "Bootstrap intervals reflect this stratified sample, not model or rubric uncertainty.",
                        "A separate blinded human audit is recommended before treating the chosen cutoff as final."],
    }
    (outdir / "calibration_report.json").write_text(json.dumps(report, indent=2, default=float) + "\n", encoding="utf-8")
    LOG.info("Calibration: status=%s selected=%s 0.55 precision=%s coverage=%s", report["status"], selected,
             primary_at_055["estimated_precision"], primary_at_055["estimated_coverage"])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", choices=["candidates", "judge", "analyze", "all"], default="all")
    parser.add_argument("--parquet", default="data/corpus/parsed_poems.parquet")
    parser.add_argument("--embeddings", default="data/cache/parsed_poems_embeddings_minilm.npy")
    parser.add_argument("--embedding-model", default="all-MiniLM-L6-v2")
    parser.add_argument("--work-dir", default="data/cache/outlier_threshold_calibration")
    parser.add_argument("--output-dir", default="outputs/topic_discovery/outlier_threshold_calibration")
    parser.add_argument("--sample-size", type=int, default=600)
    parser.add_argument("--secondary-sample-size", type=int, default=150)
    parser.add_argument("--model", default="qwen2.5:14b")
    parser.add_argument("--secondary-model", default="llama3.1:8b")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--precision-floor", type=float, default=0.90)
    parser.add_argument("--min-accepted-sample", type=int, default=30)
    parser.add_argument("--bootstrap-replicates", type=int, default=1000)
    args = parser.parse_args()
    (ROOT / args.output_dir).mkdir(parents=True, exist_ok=True)
    if args.stage in {"candidates", "all"}:
        build_raw_candidates(args)
    if args.stage in {"judge", "all"}:
        judge_cases(args)
    if args.stage in {"analyze", "all"}:
        analyze(args)


if __name__ == "__main__":
    main()
