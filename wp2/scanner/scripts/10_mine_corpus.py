#!/usr/bin/env python3
"""WP2.2 Stage 10 (Method D): Corpus-driven lexical discovery STRICTLY on A_discovery.

Computes corpus vocabulary, merged +/-8-token seed-hit windows, PMI & log-likelihood collocations,
2-5-token candidate avian phrases (for WP3 handoff), targeted spaCy grammatical patterns around seed hits,
and capped multi-author concordances for ambiguous terms (for Method C CONTEXT jobs & human review).
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from wp2.scanner.lib.provenance import (
    atomic_write_json,
    atomic_write_parquet,
    git_commit_sha,
    load_config,
    resolve_path,
    utc_now_iso,
)
from wp2.scanner.lib.tokenizer import tokenize_with_structure

STOPWORDS = {
    "the", "and", "of", "to", "a", "in", "that", "is", "i", "it", "for", "with", "as", "on", "was",
    "his", "her", "he", "she", "they", "them", "their", "be", "at", "by", "this", "from", "or",
    "had", "not", "but", "what", "all", "were", "we", "when", "your", "can", "said", "there", "use",
    "an", "each", "which", "do", "how", "if", "will", "up", "other", "about", "out", "many", "then",
    "so", "some", "would", "make", "like", "him", "into", "time", "has", "no", "my", "me", "our",
    "thou", "thee", "thy", "ye", "you", "are", "have", "been", "its", "one", "more", "who", "where",
    "than", "now", "upon", "through", "over", "down", "still", "shall", "may", "might", "must",
    "could", "should", "did", "does", "am", "o", "oh", "nor", "yet", "while", "whose", "whom",
    "these", "those", "such", "own", "only", "very", "too", "here", "there", "before", "after",
    "again", "ever", "never", "even", "though", "until", "till", "unto", "from", "within", "without",
    "among", "amid", "beneath", "above", "below", "between", "around", "about", "against", "across",
    "along", "behind", "beside", "beyond", "under", "toward", "towards", "well", "much", "also",
    "just", "come", "came", "go", "went", "see", "saw", "seen", "know", "knew", "say", "tell",
    "man", "men", "day", "night", "life", "world", "heart", "soul", "eyes", "hand", "hands",
}


def compute_pmi(in_window: int, total_for_term: int, window_positions: int, all_positions: int) -> float | None:
    if not (0 < in_window <= total_for_term <= all_positions):
        return None
    if not (in_window <= window_positions <= all_positions):
        return None
    p_joint = in_window / all_positions
    p_term = total_for_term / all_positions
    p_win = window_positions / all_positions
    return math.log2(p_joint / (p_term * p_win))


def compute_llr(k11: int, term_tot: int, win_tot: int, n_tot: int) -> float:
    """Dunning 2x2 log-likelihood ratio G^2."""
    k12 = max(0, term_tot - k11)
    k21 = max(0, win_tot - k11)
    k22 = max(0, n_tot - k11 - k12 - k21)

    def _ent(a, b, c, d):
        tot = a + b + c + d
        if tot <= 0:
            return 0.0
        s = 0.0
        for x in (a, b, c, d):
            if x > 0:
                s += x * math.log(x / tot)
        return s

    return round(2.0 * (_ent(k11, k12, k21, k22) - _ent(k11 + k12, k21 + k22, 0, 0) - _ent(k11 + k21, k12 + k22, 0, 0)), 4)


def run_spacy_windows(passages: list[dict], model_name: str, max_passages: int = 800) -> pd.DataFrame:
    """Targeted spaCy dependency/POS extraction strictly on bounded A_discovery seed-hit windows."""
    import spacy

    nlp = spacy.load(model_name, disable=["ner"])
    rel_counter: Counter[tuple[str, str, str, str]] = Counter()
    rel_examples: dict[tuple[str, str, str, str], str] = {}

    texts = [p["excerpt"] for p in passages[:max_passages]]
    seeds_list = [p["seed_term"] for p in passages[:max_passages]]

    for doc, seed_term in zip(nlp.pipe(texts, batch_size=64), seeds_list):
        seed_low = seed_term.casefold()
        for tok in doc:
            if tok.text.casefold() != seed_low and tok.lemma_.casefold() != seed_low:
                continue
            # Bird as subject/object of verb
            if tok.dep_ in ("nsubj", "nsubjpass", "dobj", "pobj") and tok.head.pos_ in ("VERB", "AUX"):
                lem = tok.head.lemma_.casefold()
                if lem not in STOPWORDS and len(lem) >= 3 and lem.isalpha():
                    key = (tok.dep_, "head_verb", lem, tok.head.pos_)
                    rel_counter[key] += 1
                    rel_examples.setdefault(key, f"{tok.text} -> {tok.head.text}")
            # Adjectival / compound / possessive modifiers of bird
            for ch in tok.children:
                if ch.dep_ in ("amod", "compound", "poss", "nmod") and ch.pos_ in ("ADJ", "NOUN", "VERB"):
                    lem = ch.lemma_.casefold()
                    if lem not in STOPWORDS and len(lem) >= 3 and lem.isalpha():
                        key = (ch.dep_, "child_mod", lem, ch.pos_)
                        rel_counter[key] += 1
                        rel_examples.setdefault(key, f"{ch.text} {tok.text}")

    rows = [
        {
            "relation": dep,
            "direction": direction,
            "lemma": lem,
            "pos": pos,
            "count": cnt,
            "example": rel_examples[(dep, direction, lem, pos)],
            "parser_version": f"spacy_{spacy.__version__}_{model_name}",
        }
        for (dep, direction, lem, pos), cnt in rel_counter.most_common(500)
        if cnt >= 2
    ]
    return pd.DataFrame(rows)


def main() -> None:
    ap = argparse.ArgumentParser(description="WP2.2 Stage 10 (Method D): Corpus-driven discovery on A_discovery only")
    ap.add_argument("--config", default="wp2/scanner/config/wp22.yaml")
    ap.add_argument("--scan-run-id", default="wp22_scan_discovery_v0")
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--status", action="store_true")
    args = ap.parse_args()

    cfg = load_config(args.config)
    disc_dir = resolve_path(cfg["paths"]["discovery_dir"])
    work_dir = resolve_path(cfg["paths"]["work_dir"])
    summary_json = work_dir / "checkpoints" / "method_d_corpus_summary.json"

    if args.status:
        print(summary_json.read_text(encoding="utf-8") if summary_json.exists() else json.dumps({"status": "not_run"}))
        return

    # Strictly A_discovery IDs ONLY (leakage guard)
    disc_meta = pd.read_csv(disc_dir / "a_discovery_ids.csv")
    disc_id_set = set(disc_meta["canonical_poem_id"].astype(str))
    period_map = dict(zip(disc_meta["canonical_poem_id"].astype(str), disc_meta["analysis_period"].astype(str)))
    author_map = dict(zip(disc_meta["canonical_poem_id"].astype(str), disc_meta["author_id"].astype(str)))

    scan_dir = work_dir / "scans" / args.scan_run_id
    hits_df = pd.read_parquet(scan_dir / "scanner_hits.parquet")
    status_df = pd.read_parquet(scan_dir / "scanner_poem_status.parquet")

    # Enforce leakage guard on scan outputs
    assert set(status_df["canonical_poem_id"].astype(str)).issubset(disc_id_set), "LEAKAGE GUARD: non-discovery poem in scan!"

    # Load poem texts strictly for A_discovery
    corpus_df = pd.read_parquet(
        resolve_path(cfg["input"]["corpus_index_parquet"]),
        columns=["canonical_poem_id", "partition", "poem_text"],
    )
    corpus_df = corpus_df[
        (corpus_df["partition"] == "A") & (corpus_df["canonical_poem_id"].astype(str).isin(disc_id_set))
    ].sort_values("canonical_poem_id")

    # Group strong seed hits by poem
    strong_hits = hits_df[(hits_df["context_status"] == "retained") & (hits_df["strength"] == "clear")]
    weak_or_sup_hits = hits_df[(hits_df["strength"] == "weak") | (hits_df["context_status"] == "suppressed")]

    strong_by_poem: dict[str, list[tuple[int, int, str]]] = defaultdict(list)
    for r in strong_hits.itertuples(index=False):
        strong_by_poem[str(r.canonical_poem_id)].append((int(r.start), int(r.end), str(r.exact_text)))

    weak_by_poem: dict[str, list[tuple[int, int, str, str]]] = defaultdict(list)
    for r in weak_or_sup_hits.itertuples(index=False):
        weak_by_poem[str(r.canonical_poem_id)].append((int(r.start), int(r.end), str(r.exact_text), str(r.sense_id)))

    win_radius = int(cfg["discovery"]["collocation_window_tokens"])
    total_positions = 0
    window_positions = 0

    term_total = Counter()
    term_in_win = Counter()
    term_poems: dict[str, set[str]] = defaultdict(set)
    term_win_poems: dict[str, set[str]] = defaultdict(set)
    term_win_authors: dict[str, set[str]] = defaultdict(set)
    term_win_periods: dict[str, set[str]] = defaultdict(set)
    ngram_counts = Counter()
    ngram_authors: dict[str, set[str]] = defaultdict(set)

    spacy_passages: list[dict] = []
    ambig_concordances: dict[str, list[dict]] = defaultdict(list)
    ambig_author_counts: dict[str, Counter] = defaultdict(Counter)

    # Track high-impact ambiguous terms for CONTEXT LLM jobs & human review
    target_ambig_keys = {
        "swallow", "swallows", "crane", "cranes", "bill", "bills", "kite", "kites", "lark", "larks",
        "wing", "wings", "winged", "plume", "plumes", "feather", "feathers", "nest", "nests",
        "egg", "eggs", "cage", "caged", "net", "nets", "snare", "hawk", "hawks", "gull", "gulls",
        "crow", "crows", "warble", "warbling", "trill", "trills", "chirp", "chirping", "coo",
        "brood", "perch", "soar", "soaring", "flutter", "swoop", "roost", "flock", "flocks",
        "drake", "martin", "swift", "jay", "rook", "dove", "doves",
    }

    print(f"[10_mine_corpus] Mining {len(corpus_df)} A_discovery poems (window=+/-{win_radius} tokens)...")
    for row in corpus_df.itertuples(index=False):
        cid = str(row.canonical_poem_id)
        body = str(row.poem_text)
        auth = author_map[cid]
        per = period_map[cid]

        toks, _ = tokenize_with_structure(body)
        n_tok = len(toks)
        total_positions += n_tok
        if n_tok == 0:
            continue

        # Build merged strong-seed windows for this poem
        seed_tok_indices = []
        p_strong = strong_by_poem.get(cid, [])
        if p_strong:
            hit_starts = {s for s, _, _ in p_strong}
            for ti, tk in enumerate(toks):
                if tk.start in hit_starts:
                    seed_tok_indices.append(ti)

        merged_intervals: list[tuple[int, int]] = []
        for si in seed_tok_indices:
            lo = max(0, si - win_radius)
            hi = min(n_tok, si + win_radius + 1)
            if merged_intervals and lo <= merged_intervals[-1][1]:
                merged_intervals[-1] = (merged_intervals[-1][0], max(merged_intervals[-1][1], hi))
            else:
                merged_intervals.append((lo, hi))

        in_win_mask = bytearray(n_tok)
        for lo, hi in merged_intervals:
            for k in range(lo, hi):
                in_win_mask[k] = 1
        window_positions += sum(in_win_mask)

        # Collect spaCy windows (bounded, capped per poem & total)
        if seed_tok_indices and len(spacy_passages) < 1000:
            si = seed_tok_indices[0]
            lo = max(0, si - 12)
            hi = min(n_tok, si + 13)
            c0, c1 = toks[lo].start, toks[hi - 1].end
            if c1 - c0 <= 600:
                spacy_passages.append(
                    {"canonical_poem_id": cid, "seed_term": toks[si].key, "excerpt": body[c0:c1]}
                )

        # Count tokens + window associations
        for ti, tk in enumerate(toks):
            k = tk.key
            term_total[k] += 1
            term_poems[k].add(cid)
            if in_win_mask[ti]:
                term_in_win[k] += 1
                term_win_poems[k].add(cid)
                term_win_authors[k].add(auth)
                term_win_periods[k].add(per)

            # Collect capped multi-author concordances for ambiguous terms (max 6 per term, max 2 per author)
            if k in target_ambig_keys and len(ambig_concordances[k]) < 6 and ambig_author_counts[k][auth] < 2:
                lo = max(0, ti - 14)
                hi = min(n_tok, ti + 15)
                c0, c1 = toks[lo].start, toks[hi - 1].end
                excerpt = body[c0:c1]
                if len(excerpt) <= 420:
                    ambig_concordances[k].append(
                        {
                            "passage_id": f"{cid}_t{ti}",
                            "canonical_poem_id": cid,
                            "author_id": auth,
                            "period": per,
                            "token_index": ti,
                            "excerpt": excerpt,
                        }
                    )
                    ambig_author_counts[k][auth] += 1

        # Mine 2-3 token n-grams anchored on seed hits (for WP3 phrase/collocation discovery)
        for si in seed_tok_indices:
            for n_len in (2, 3):
                for start_i in range(max(0, si - n_len + 1), min(si + 1, n_tok - n_len + 1)):
                    sub_toks = toks[start_i : start_i + n_len]
                    # Do not cross stanza breaks
                    if len({t.stanza_id for t in sub_toks}) > 1:
                        continue
                    phrase = " ".join(t.key for t in sub_toks)
                    ngram_counts[phrase] += 1
                    ngram_authors[phrase].add(auth)

    # Export A_discovery token vocabulary
    vocab_rows = [
        {"token_key": k, "total_count": cnt, "poem_count": len(term_poems[k])}
        for k, cnt in term_total.most_common()
    ]
    vocab_df = pd.DataFrame(vocab_rows)
    atomic_write_parquet(vocab_df, disc_dir / "a_discovery_vocab.parquet")

    # Compute collocation table (min_window_count >= 3, min_authors >= 2)
    min_wc = int(cfg["discovery"]["min_window_count_priority"])
    min_auth = int(cfg["discovery"]["min_independent_authors_priority"])
    colloc_rows = []
    for k, win_cnt in term_in_win.items():
        if k in STOPWORDS or len(k) < 3 or not any(ch.isalpha() for ch in k):
            continue
        n_auth = len(term_win_authors[k])
        if win_cnt < min_wc or n_auth < min_auth:
            continue
        tot = term_total[k]
        pmi = compute_pmi(win_cnt, tot, window_positions, total_positions)
        if pmi is None or pmi <= 0.5:
            continue
        llr = compute_llr(win_cnt, tot, window_positions, total_positions)
        colloc_rows.append(
            {
                "token_key": k,
                "in_window_count": win_cnt,
                "total_count": tot,
                "window_poem_count": len(term_win_poems[k]),
                "window_author_count": n_auth,
                "window_period_count": len(term_win_periods[k]),
                "pmi": round(pmi, 4),
                "llr": llr,
                "priority_score": round(pmi * math.log2(1 + win_cnt) * math.log2(1 + n_auth), 4),
            }
        )
    colloc_df = pd.DataFrame(colloc_rows).sort_values("priority_score", ascending=False).reset_index(drop=True)
    atomic_write_parquet(colloc_df, disc_dir / "collocations_a_discovery.parquet")

    # Export 2-3 token candidate avian phrases (for WP3 handoff)
    phrase_rows = [
        {
            "phrase": ph,
            "count": cnt,
            "distinct_authors": len(ngram_authors[ph]),
            "historical_status": "unverified",
            "wp3_handoff": True,
        }
        for ph, cnt in ngram_counts.most_common(1500)
        if cnt >= 3 and len(ngram_authors[ph]) >= 2
    ]
    phrases_df = pd.DataFrame(phrase_rows)
    atomic_write_parquet(phrases_df, disc_dir / "candidate_phrases_a_discovery.parquet")

    # Targeted spaCy grammatical extraction
    print(f"[10_mine_corpus] Running targeted spaCy ({cfg['discovery']['spacy_model']}) on {len(spacy_passages)} seed windows...")
    spacy_df = run_spacy_windows(spacy_passages, cfg["discovery"]["spacy_model"], max_passages=800)
    atomic_write_parquet(spacy_df, disc_dir / "grammatical_relations_a_discovery.parquet")

    # Save ambiguous concordances for Method C CONTEXT jobs
    llm_context_batches = []
    for term, plist in sorted(ambig_concordances.items(), key=lambda kv: (-term_total[kv[0]], kv[0])):
        if len(plist) >= 3:
            llm_context_batches.append(
                {
                    "candidate_term": term,
                    "proposed_sense": f"Potential avian-related sense of '{term}' in 1798-1929 English poetry",
                    "corpus_a_discovery_freq": int(term_total[term]),
                    "passages": plist[:5],
                }
            )
    atomic_write_json(disc_dir / "ambiguous_concordances_for_llm.json", llm_context_batches)

    # Sample 40 seed-no-hit discovery poems for exploratory recall inspection (never holdout/B)
    no_hit_ids = status_df[status_df["scanner_stratum"] == "no_hit"]["canonical_poem_id"].tolist()
    sample_no_hits = corpus_df[corpus_df["canonical_poem_id"].isin(no_hit_ids[:40])][
        ["canonical_poem_id", "poem_text"]
    ].copy()
    sample_no_hits["snippet"] = sample_no_hits["poem_text"].str.slice(0, 300)
    sample_no_hits[["canonical_poem_id", "snippet"]].to_csv(disc_dir / "exploratory_no_hit_sample.csv", index=False)

    summary = {
        "stage": "10_mine_corpus",
        "created_at": utc_now_iso(),
        "git_commit": git_commit_sha(),
        "scan_run_id": args.scan_run_id,
        "discovery_poems_mined": int(len(corpus_df)),
        "total_token_positions": int(total_positions),
        "merged_seed_window_positions": int(window_positions),
        "unique_vocab_tokens": int(len(vocab_df)),
        "priority_collocations": int(len(colloc_df)),
        "candidate_phrases_wp3": int(len(phrases_df)),
        "spacy_windows_parsed": min(800, len(spacy_passages)),
        "spacy_relations_extracted": int(len(spacy_df)),
        "ambiguous_term_context_batches": int(len(llm_context_batches)),
        "top_25_collocations": colloc_df.head(25)["token_key"].tolist() if len(colloc_df) else [],
    }
    atomic_write_json(summary_json, summary)
    print(
        f"[10_mine_corpus] DONE | vocab={len(vocab_df)} | collocations={len(colloc_df)} | "
        f"phrases={len(phrases_df)} | spacy_rels={len(spacy_df)} | context_batches={len(llm_context_batches)}"
    )


if __name__ == "__main__":
    main()
