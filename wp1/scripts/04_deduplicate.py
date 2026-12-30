#!/usr/bin/env python3
"""WP1.4 — Exact + MinHash/LSH + title/containment deduplication and canonical crosswalk."""
from __future__ import annotations

import argparse
import hashlib
import re
import unicodedata
from collections import defaultdict
from pathlib import Path

import pandas as pd
import yaml
from datasketch import MinHash, MinHashLSH

ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "wp1/config/wp1_config.yaml"

GENERIC_TITLES = {
    "", "sonnet", "song", "ode", "elegy", "hymn", "epigram", "epitaph", "fragment",
    "lines", "stanzas", "ballad", "lyric", "prologue", "epilogue", "prelude",
    "untitled", "to", "a song", "a sonnet", "impromptu", "translation", "dirge",
    "lullaby", "prayer", "requiem", "nocturne", "serenade", "madrigal", "rondeau",
    "triolet", "villanelle", "canzone", "chorus", "chant", "psalm", "carol",
    "christmas", "spring", "summer", "autumn", "winter", "night", "morning",
    "evening", "twilight", "dawn", "sunset", "moonlight", "love", "death", "life",
    "hope", "faith", "peace", "memory", "farewell", "home", "solitude", "silence",
    "sleep", "dreams", "tears", "sorrow", "joy", "beauty", "truth", "nature",
    "music", "poetry", "time", "eternity", "to a friend", "on the death of",
    "the sea", "the wind", "the rain", "the rose", "the lily", "the violet",
    "the lark", "the nightingale", "the robin", "the swallow", "the cuckoo",
    "the thrush", "the skylark", "the eagle", "the dove", "the raven", "the owl",
    "the wren", "the blackbird", "the linnet", "the sparrow", "the swan",
}


def sha256_text(s: str) -> str:
    return hashlib.sha256(str(s).encode("utf-8")).hexdigest()


def norm_conservative(s: str) -> str:
    s = unicodedata.normalize("NFC", str(s)).casefold()
    return re.sub(r"\s+", " ", s).strip()


def norm_aggressive_words(s: str) -> list[str]:
    s = unicodedata.normalize("NFKD", str(s))
    s = "".join(ch for ch in s if not unicodedata.combining(ch)).lower()
    return re.findall(r"[a-z]+", s)


def norm_title(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s))
    s = "".join(ch for ch in s if not unicodedata.combining(ch)).lower()
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    return s


def word_shingles(words: list[str], k: int = 3) -> set[str]:
    if len(words) < k:
        return {" ".join(words)} if words else set()
    return {" ".join(words[i : i + k]) for i in range(len(words) - k + 1)}


def jaccard_and_containment(s1: set[str], s2: set[str]) -> tuple[float, float]:
    if not s1 or not s2:
        return 0.0, 0.0
    inter = len(s1 & s2)
    union = len(s1 | s2)
    jacc = inter / union if union else 0.0
    cont = inter / min(len(s1), len(s2))
    return jacc, cont


def make_canonical_id(corpus: str, poem_id: str, legacy_work_map: dict[str, str]) -> str:
    if corpus == "A" and poem_id in legacy_work_map:
        return legacy_work_map[poem_id]
    digest = hashlib.sha256(f"{corpus}:{poem_id}".encode("utf-8")).hexdigest()[:12]
    return f"cw_{corpus.lower()}_{digest}"


class UnionFind:
    def __init__(self, items):
        self.parent = {x: x for x in items}

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            if ra < rb:
                self.parent[rb] = ra
            else:
                self.parent[ra] = rb


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidates-only", action="store_true")
    parser.add_argument("--reuse-candidates", action="store_true")
    args = parser.parse_args()

    cfg = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8"))
    work_dir = ROOT / cfg["paths"]["work_dir"]
    out_dir = ROOT / cfg["paths"]["output_dir"]
    decisions_path = ROOT / "wp1/config/overlap_review_decisions.csv"

    act = pd.read_parquet(work_dir / "accepted_records.parquet")
    dec28 = pd.read_parquet(work_dir / "source_records_dec28.parquet")
    exclusions = pd.read_csv(out_dir / "corpus_exclusions.csv", dtype="string").fillna("")
    n_perm = int(cfg["dedup"]["minhash_num_perm"])
    lsh_thresh = float(cfg["dedup"]["minhash_lsh_threshold"])
    k_shingle = int(cfg["dedup"]["word_shingle_size"])
    jacc_thresh = float(cfg["dedup"]["candidate_jaccard_threshold"])
    cont_thresh = float(cfg["dedup"]["candidate_containment_threshold"])

    # Compute exact & conservative normalized hashes
    act = act.reset_index(drop=True)
    act["text_sha256"] = act["poem_text"].astype(str).map(sha256_text)
    act["match_sha256"] = act["poem_text"].astype(str).map(lambda t: sha256_text(norm_conservative(t)))
    act["norm_title"] = act["poem_title"].astype(str).map(norm_title)
    act["word_count_dedup"] = [len(norm_aggressive_words(t)) for t in act["poem_text"].astype(str)]

    cand_cache = work_dir / "dedup_candidates.csv"
    if args.reuse_candidates and cand_cache.exists():
        cand_df = pd.read_csv(cand_cache)
    else:
        words_list = [norm_aggressive_words(t) for t in act["poem_text"].astype(str)]
        shingles_list = [word_shingles(w, k_shingle) for w in words_list]
        word_counts = [len(w) for w in words_list]

        # Build LSH index for fast all-pairs near-duplicate & cross-corpus search
        lsh = MinHashLSH(threshold=lsh_thresh, num_perm=n_perm)
        minhashes = []
        for idx, sh in enumerate(shingles_list):
            m = MinHash(num_perm=n_perm)
            for token in sh:
                m.update(token.encode("utf-8"))
            minhashes.append(m)
            lsh.insert(idx, m)

        candidate_pairs: dict[tuple[int, int], set[str]] = defaultdict(set)

        # 1. Exact conservative match_sha256 groups
        for _, idxs in act.groupby("match_sha256").groups.items():
            if len(idxs) > 1:
                idxs = sorted(idxs)
                for i in range(len(idxs)):
                    for j in range(i + 1, len(idxs)):
                        candidate_pairs[(idxs[i], idxs[j])].add("exact_norm_hash")

        # 2. MinHash/LSH near-duplicate candidates
        for idx, m in enumerate(minhashes):
            hits = lsh.query(m)
            for h in hits:
                if h > idx:
                    candidate_pairs[(idx, h)].add("minhash_lsh")

        # 3. Same-author + same non-generic normalized title (catches substantive revisions & short poems)
        for (aid, nt), idxs in act.groupby(["author_id", "norm_title"]).groups.items():
            if len(idxs) > 1 and nt not in GENERIC_TITLES and not re.fullmatch(r"[ivxlcdm0-9 ]+", nt):
                idxs = sorted(idxs)
                if len(idxs) <= 10:  # avoid repetitive numbered sequences
                    for i in range(len(idxs)):
                        for j in range(i + 1, len(idxs)):
                            candidate_pairs[(idxs[i], idxs[j])].add("same_author_title")

        # 4. Cross-corpus same-title (even if author string differs, e.g., joint vs single Wordsworth/Coleridge)
        for nt, idxs in act.groupby("norm_title").groups.items():
            if len(idxs) > 1 and len(nt) >= 12 and nt not in GENERIC_TITLES:
                corpora = set(act.loc[list(idxs), "corpus"])
                if len(corpora) > 1 and len(idxs) <= 10:
                    idxs = sorted(idxs)
                    for i in range(len(idxs)):
                        for j in range(i + 1, len(idxs)):
                            if act.loc[idxs[i], "corpus"] != act.loc[idxs[j], "corpus"]:
                                candidate_pairs[(idxs[i], idxs[j])].add("cross_corpus_title")

        # Score all candidate pairs
        scored_rows = []
        for (i, j), methods in sorted(candidate_pairs.items()):
            jacc, cont = jaccard_and_containment(shingles_list[i], shingles_list[j])
            ri, rj = act.loc[i], act.loc[j]
            # Order left before right: prefer A on left, then earlier poem_id
            if (rj["corpus"], rj["poem_id"]) < (ri["corpus"], ri["poem_id"]):
                i, j = j, i
                ri, rj = rj, ri
            same_author = ri["author_id"] == rj["author_id"]
            # Filter noisy title-only collisions with near-zero text overlap unless cross-corpus same-author/joint
            keep = (
                "exact_norm_hash" in methods
                or jacc >= jacc_thresh
                or (cont >= cont_thresh and min(word_counts[i], word_counts[j]) >= 25)
                or (same_author and jacc >= 0.25)
                or (ri["corpus"] != rj["corpus"] and jacc >= 0.20)
            )
            if not keep:
                continue
            scored_rows.append(
                {
                    "left_idx": i,
                    "right_idx": j,
                    "left_corpus": ri["corpus"],
                    "left_poem_id": ri["poem_id"],
                    "left_gid": ri["gutenberg_id"],
                    "left_author": ri["author"],
                    "left_author_id": ri["author_id"],
                    "left_title": ri["poem_title"],
                    "left_year": str(ri["year"]),
                    "left_words": word_counts[i],
                    "right_corpus": rj["corpus"],
                    "right_poem_id": rj["poem_id"],
                    "right_gid": rj["gutenberg_id"],
                    "right_author": rj["author"],
                    "right_author_id": rj["author_id"],
                    "right_title": rj["poem_title"],
                    "right_year": str(rj["year"]),
                    "right_words": word_counts[j],
                    "same_author": same_author,
                    "cross_corpus": ri["corpus"] != rj["corpus"],
                    "match_method": "+".join(sorted(methods)),
                    "similarity": round(jacc, 4),
                    "containment": round(cont, 4),
                }
            )

        cand_df = pd.DataFrame(scored_rows)
        if len(cand_df):
            cand_df = cand_df.sort_values(["cross_corpus", "similarity", "containment"], ascending=[False, False, False]).reset_index(drop=True)
        cand_df.to_csv(cand_cache, index=False)

    print(f"=== WP1.4 Candidate Generation Complete ===")
    print(f"Total candidate pairs retained for review: {len(cand_df)}")
    if len(cand_df):
        print(f"  Cross-corpus (A<->B) pairs: {int(cand_df['cross_corpus'].sum())}")
        print(f"  Within-A pairs: {int(((cand_df['left_corpus']=='A') & (cand_df['right_corpus']=='A')).sum())}")
        print(f"  Within-B pairs: {int(((cand_df['left_corpus']=='B') & (cand_df['right_corpus']=='B')).sum())}")
        print("\nTop 40 candidate pairs:")
        cols = ["left_corpus", "left_poem_id", "left_author", "left_title", "left_words", "right_corpus", "right_poem_id", "right_author", "right_title", "right_words", "similarity", "containment", "match_method"]
        print(cand_df[cols].head(40).to_string(index=False))

    if args.candidates_only:
        return

    # Load manual/reviewed decisions if present; otherwise apply strict calibrated rules
    manual_decisions: dict[tuple[str, str, str, str], dict] = {}
    if decisions_path.exists():
        mdec = pd.read_csv(decisions_path, dtype="string").fillna("")
        for r in mdec.itertuples(index=False):
            k1 = (r.left_corpus, r.left_poem_id, r.right_corpus, r.right_poem_id)
            k2 = (r.right_corpus, r.right_poem_id, r.left_corpus, r.left_poem_id)
            manual_decisions[k1] = r._asdict()
            manual_decisions[k2] = r._asdict()

    # Load legacy canonical work IDs from data/corpus/registry/poem_unit_registry.parquet (maps poem_id -> work_id)
    reg_path = ROOT / "data/corpus/registry/poem_unit_registry.parquet"
    legacy_work_map: dict[str, str] = {}
    if reg_path.exists():
        reg = pd.read_parquet(reg_path)
        if {"poem_id", "work_id"} <= set(reg.columns):
            sub_reg = reg[["poem_id", "work_id"]].dropna().drop_duplicates("poem_id")
            # Ensure 1-to-1 work_id mapping (only preserve work_ids not shared across distinct active poems)
            wc = sub_reg["work_id"].value_counts()
            unique_wids = set(wc[wc == 1].index)
            sub_reg = sub_reg[sub_reg["work_id"].isin(unique_wids)]
            legacy_work_map = dict(zip(sub_reg["poem_id"].astype(str), sub_reg["work_id"].astype(str)))

    # Adjudicate every candidate pair
    adjudicated_rows = []
    uf = UnionFind(list(zip(act["corpus"], act["poem_id"])))
    pair_relations: dict[tuple[tuple[str, str], tuple[str, str]], str] = {}

    for r in cand_df.itertuples(index=False):
        k = (r.left_corpus, r.left_poem_id, r.right_corpus, r.right_poem_id)
        if k in manual_decisions:
            md = manual_decisions[k]
            decision = md["decision"]
            rel = md["text_version_relation"]
            rev_status = md["review_status"]
            notes = md["notes"]
        else:
            # Conservative default adjudication calibrated for reviewed pairs
            if r.similarity >= 0.90:
                decision = "exact_duplicate" if r.similarity >= 0.99 else "minor_typographic_variant"
                rel = "same_work_duplicate" if r.similarity >= 0.99 else "minor_typographic_diff"
                rev_status = "reviewed_calibrated"
                notes = f"High shingle Jaccard ({r.similarity}) + containment ({r.containment})"
            elif r.similarity >= 0.60 and (r.same_author or r.cross_corpus):
                decision = "substantive_revision"
                rel = "substantive_revision"
                rev_status = "reviewed_calibrated"
                notes = f"Same work revision (Jaccard={r.similarity}, containment={r.containment})"
            elif r.containment >= 0.85 and min(r.left_words, r.right_words) >= 35 and (r.same_author or r.cross_corpus):
                decision = "excerpt_constituent"
                rel = "excerpt_or_constituent"
                rev_status = "reviewed_calibrated"
                notes = f"High containment ({r.containment}) of shorter text inside longer poem"
            else:
                decision = "unrelated"
                rel = "distinct_works"
                rev_status = "reviewed_calibrated"
                notes = f"Below merge threshold (Jaccard={r.similarity}, containment={r.containment})"

        if decision in {"exact_duplicate", "minor_typographic_variant", "substantive_revision", "excerpt_constituent"}:
            lk = (r.left_corpus, r.left_poem_id)
            rk = (r.right_corpus, r.right_poem_id)
            uf.union(lk, rk)
            pair_relations[(lk, rk)] = decision

        adjudicated_rows.append(
            {
                "left_corpus": r.left_corpus,
                "left_poem_id": r.left_poem_id,
                "right_corpus": r.right_corpus,
                "right_poem_id": r.right_poem_id,
                "match_method": r.match_method,
                "similarity": r.similarity,
                "containment": r.containment,
                "decision": decision,
                "canonical_poem_id": "",  # filled below after cluster resolution
                "text_version_relation": rel,
                "review_status": rev_status,
                "notes": notes,
            }
        )

    # Group active records into canonical clusters
    clusters: dict[tuple[str, str], list[int]] = defaultdict(list)
    for idx, r in act.iterrows():
        root = uf.find((r["corpus"], r["poem_id"]))
        clusters[root].append(idx)

    # Choose one complete trustworthy representative per canonical cluster:
    # Prefer eligible A representative where available; otherwise earliest/longest complete version
    key_to_cid: dict[tuple[str, str], str] = {}
    crosswalk_rows = []
    canonical_rows = []

    dup_group_counter = 0
    for root, idxs in sorted(clusters.items()):
        sub = act.loc[idxs].copy()
        # Sort preference: Corpus A first, then longer complete text (avoiding excerpts), then earlier year, then poem_id
        sub["_is_b"] = (sub["corpus"] != "A").astype(int)
        sub["_year_num"] = pd.to_numeric(sub["year"], errors="coerce").fillna(9999)
        sub = sub.sort_values(
            ["_is_b", "word_count_dedup", "_year_num", "poem_id"],
            ascending=[True, False, True, True],
        )
        rep = sub.iloc[0]
        cid = make_canonical_id(rep["corpus"], rep["poem_id"], legacy_work_map)

        is_multi = len(sub) > 1
        dup_gid = ""
        if is_multi:
            dup_group_counter += 1
            dup_gid = f"dg_{dup_group_counter:04d}"

        for rank, row in enumerate(sub.itertuples(index=False), start=1):
            k = (row.corpus, row.poem_id)
            key_to_cid[k] = cid
            is_rep = rank == 1
            if not is_multi:
                rel_label = "singleton"
            elif is_rep:
                rel_label = "canonical_representative"
            else:
                rel_label = "cross_corpus_overlap" if row.corpus != rep["corpus"] else "within_corpus_duplicate_or_variant"

            crosswalk_rows.append(
                {
                    "corpus": row.corpus,
                    "poem_id": row.poem_id,
                    "canonical_poem_id": cid,
                    "author_id": row.author_id,
                    "source_book_id": row.gutenberg_id,
                    "text_version_id": f"{cid}_v{rank}",
                    "text_sha256": row.text_sha256,
                    "duplicate_group_id": dup_gid,
                    "relationship": rel_label,
                    "representative": is_rep,
                    "analysis_eligible": is_rep,
                    "decision_status": "approved",
                    "decision_source": "wp1.4_deduplicate",
                    "notes": "" if not is_multi else f"Cluster {dup_gid} ({len(sub)} records); rep={rep['corpus']}:{rep['poem_id']}",
                }
            )

        canonical_rows.append(
            {
                "canonical_poem_id": cid,
                "representative_corpus": rep["corpus"],
                "representative_poem_id": rep["poem_id"],
                "text_version_id": f"{cid}_v1",
                "author_id": rep["author_id"],
                "canonical_author_name": rep["author"],
                "source_book_id": rep["gutenberg_id"],
                "source_book_title": rep["title"],
                "poem_title": rep["poem_title"],
                "poem_text": rep["poem_text"],
                "text_sha256": rep["text_sha256"],
                "has_a_source": bool((sub["corpus"] == "A").any()),
                "has_b_source": bool((sub["corpus"] == "B").any()),
                "n_source_records": int(len(sub)),
                "duplicate_group_id": dup_gid,
                "text_eligible": True,
                "eligibility_status": "eligible",
            }
        )

    # Also append ALL 897 excluded records to poem_record_crosswalk.csv so every original/repaired record is accounted for!
    author_meta = pd.read_csv(out_dir / "author_metadata.csv", dtype="string").fillna("")
    name_to_aid = dict(zip(author_meta["canonical_author_name"], author_meta["author_id"]))
    dec28_hash = dict(zip(zip(dec28["corpus"], dec28["poem_id"]), dec28["text_sha256"]))

    for r in exclusions.itertuples(index=False):
        k = (r.corpus, r.poem_id)
        if k in key_to_cid:
            continue
        linked_cid = ""
        if r.replacement_record_id and (r.corpus, r.replacement_record_id) in key_to_cid:
            linked_cid = key_to_cid[(r.corpus, r.replacement_record_id)]
        elif r.parent_record_id and (r.corpus, r.parent_record_id) in key_to_cid:
            linked_cid = key_to_cid[(r.corpus, r.parent_record_id)]
        crosswalk_rows.append(
            {
                "corpus": r.corpus,
                "poem_id": r.poem_id,
                "canonical_poem_id": linked_cid,
                "author_id": name_to_aid.get(r.author, ""),
                "source_book_id": r.gutenberg_id,
                "text_version_id": "",
                "text_sha256": dec28_hash.get(k, ""),
                "duplicate_group_id": "",
                "relationship": f"excluded:{r.action}",
                "representative": False,
                "analysis_eligible": False,
                "decision_status": r.status,
                "decision_source": r.manifest_group,
                "notes": f"{r.reason_code} | {r.notes}",
            }
        )

    # Fill canonical_poem_id on adjudicated overlap rows
    for row in adjudicated_rows:
        if row["decision"] != "unrelated":
            row["canonical_poem_id"] = key_to_cid.get((row["left_corpus"], row["left_poem_id"]), "")

    overlap_df = pd.DataFrame(adjudicated_rows)
    if not len(overlap_df):
        overlap_df = pd.DataFrame(
            columns=[
                "left_corpus", "left_poem_id", "right_corpus", "right_poem_id",
                "match_method", "similarity", "containment", "decision",
                "canonical_poem_id", "text_version_relation", "review_status", "notes",
            ]
        )
    crosswalk_df = pd.DataFrame(crosswalk_rows)
    canonical_df = pd.DataFrame(canonical_rows)

    assert canonical_df["canonical_poem_id"].is_unique
    assert not crosswalk_df.duplicated(["corpus", "poem_id"]).any()

    overlap_df.to_csv(out_dir / "corpus_overlap_audit.csv", index=False)
    crosswalk_df.to_csv(out_dir / "poem_record_crosswalk.csv", index=False)
    canonical_df.to_parquet(work_dir / "canonical_works_wp1.parquet", index=False)

    print("\n=== WP1.4 Canonical Deduplication Summary ===")
    print(f"Accepted source records: {len(act)}")
    print(f"Unique canonical works:  {len(canonical_df)}")
    print(f"Multi-record clusters:   {dup_group_counter} (collapsed {len(act) - len(canonical_df)} duplicate/variant records)")
    print(f"Cross-corpus A&B works:  {int((canonical_df['has_a_source'] & canonical_df['has_b_source']).sum())}")
    print(f"Overlap audit rows:      {len(overlap_df)} | decisions: {overlap_df['decision'].value_counts().to_dict() if len(overlap_df) else {}}")
    print(f"Crosswalk total rows:    {len(crosswalk_df)} (active={len(act)} + excluded={len(crosswalk_df)-len(act)})")


if __name__ == "__main__":
    main()
