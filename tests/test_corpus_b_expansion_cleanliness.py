"""Cleanliness and integrity verification over the 111 newly added Corpus B
expansion books (1798–1869) and the full merged Corpus A + Corpus B dataset.
"""
from __future__ import annotations

import importlib
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
PARSER = importlib.import_module("scripts.02c_parse_and_segment")
PARQUET_A = ROOT / "data/corpus/all_poems.parquet"
PARQUET_B = ROOT / "data/corpus_b_separate/corpus_b_poems.parquet"
EXP_MANIFEST = ROOT / "data/corpus_b_separate/manifest_expansion_100.csv"
AUDIT_CSV = ROOT / "data/corpus/year_column_audit.csv"


@pytest.fixture(scope="module")
def corpus_frames():
    df_a = pd.read_parquet(PARQUET_A)
    df_b = pd.read_parquet(PARQUET_B)
    exp = pd.read_csv(EXP_MANIFEST)
    exp_gids = set(exp["pg_id"].astype(str).str.strip())
    df_added = df_b[df_b["gutenberg_id"].astype(str).isin(exp_gids)].copy()
    return df_a, df_b, df_added, exp


def test_added_poems_cover_all_111_expansion_books_and_non_canonical_scope(corpus_frames):
    df_a, df_b, df_added, exp = corpus_frames
    exp_gids = set(exp["pg_id"].astype(str).str.strip())
    assert len(exp_gids) == 111
    assert set(df_added["gutenberg_id"].astype(str)) == exp_gids
    assert len(df_added) > 2_500
    assert df_added["poem_id"].is_unique
    assert (df_added["norton_5th_poems"] < 3).all(), "Expansion must only include Norton < 3 authors"
    assert df_added["year"].astype(int).between(1798, 1869).all(), "Expansion books must be 1798–1869"

    # Full corpus window & 300-author invariant
    assert df_a["year"].astype(int).between(1798, 1929).all()
    assert df_b["year"].astype(int).between(1798, 1929).all()
    combined_authors = pd.concat([df_a[["author"]], df_b[["author"]]])["author"].nunique()
    assert combined_authors == 300


def test_added_poems_contain_zero_pg_markup_or_colophons(corpus_frames):
    _, _, df_added, _ = corpus_frames
    forbidden_patterns = [
        r"\[Illustration",
        r"\[Footnote",
        r"\[End of ",
        r"\[Gothic:",
        r"\[Note\.--",
        r"\[Sidenote:",
        r"\[Transcriber",
        r"\[Picture:",
        r"\bPROJECT GUTENBERG\b",
        r"\{\d+\}",
    ]
    for pat in forbidden_patterns:
        hits = df_added[df_added["poem_text"].str.contains(pat, case=False, na=False)]
        assert len(hits) == 0, (
            f"Found {len(hits)} added poems matching forbidden markup {pat}: "
            f"{hits[['poem_id', 'poem_title']].head(5).to_dict('records')}"
        )

    # No leading PG transcriber credits or title-page copyright notices
    lead_re = re.compile(
        r"(?:transcribed from|produced by|distributed proofreading|"
        r"entered according to act of congress|printed for\s+[A-Z]|published by\s+[A-Z])",
        re.I,
    )
    lead_hits = []
    for _, r in df_added.iterrows():
        head = "\n".join(str(r["poem_text"]).splitlines()[:20])
        if lead_re.search(head):
            lead_hits.append((r["poem_id"], r["poem_title"]))
    assert not lead_hits, f"Leading PG credit / imprint found in added poems: {lead_hits[:10]}"

    # No trailing printer colophons or errata blocks
    colophon_re = re.compile(
        r"(?:ERRATA\.?|ERRATUM\.?|PRINTED BY\s+[A-Z]|Printed by\s+[A-Z].*Press\.?|"
        r"THE FIRST EDITION OF THIS BOOK CONSISTS)\s*$",
        re.S,
    )
    tail_hits = df_added[df_added["poem_text"].str.contains(colophon_re, na=False)]
    assert len(tail_hits) == 0, (
        f"Trailing colophon/errata found in added poems: "
        f"{tail_hits[['poem_id', 'poem_title']].head(5).to_dict('records')}"
    )


def test_added_poems_pass_parser_paratext_and_contents_detectors(corpus_frames):
    _, _, df_added, _ = corpus_frames
    paratext_hits = []
    toc_hits = []
    for _, r in df_added.iterrows():
        lines = str(r["poem_text"]).splitlines()
        title = str(r["poem_title"])
        if PARSER._is_unmistakable_paratext(title, lines):
            paratext_hits.append((r["poem_id"], r["gutenberg_id"], title, lines[0] if lines else ""))
        if PARSER._is_contents_listing_span(lines):
            toc_hits.append((r["poem_id"], r["gutenberg_id"], title))

    assert not paratext_hits, f"Paratext detector flagged {len(paratext_hits)} added poems: {paratext_hits[:10]}"
    assert not toc_hits, f"TOC/contents detector flagged {len(toc_hits)} added poems: {toc_hits[:10]}"


def test_added_poems_have_no_prose_paratext_or_short_stubs(corpus_frames):
    _, _, df_added, _ = corpus_frames
    bad_prose = []
    bad_short = []
    bad_ads = []

    ad_re = re.compile(
        r"(?:\b(?:12mo|8vo|crown 8vo|fcap)\b.*\b(?:muslin|cloth|boards|price|\$\s*\d)\b|"
        r"\boffers for sale\b|\bindex of first lines\b|\bindex of titles\b|"
        r"\btable of contents\b|\bmy dear sir\s*:--|\byours truly,\s*\n)",
        re.I | re.S,
    )

    for _, r in df_added.iterrows():
        pid = str(r["poem_id"])
        title = str(r["poem_title"])
        text = str(r["poem_text"])
        lines = [l.strip() for l in text.splitlines() if l.strip()]
        body = (
            lines[1:]
            if len(lines) > 1 and lines[0].lower().strip(" .,:;") == title.lower().strip(" .,:;")
            else lines
        )
        nl = len(body)
        nw = len(text.split())
        if nl < 3 or nw < 12:
            bad_short.append((pid, title, nl, nw))
            continue

        if ad_re.search(text[:1_500]):
            bad_ads.append((pid, title))

        alpha = [l for l in body if re.search(r"[A-Za-z]", l)]
        cap = sum(1 for l in alpha if re.match(r'^["\'‘“(\[_]*[A-Z]', l)) / max(1, len(alpha))
        wrap = sum(
            1
            for i in range(len(body) - 1)
            if len(body[i]) >= 55 and re.search(r"[a-z,\-]$", body[i]) and re.match(r"^[a-z]", body[i + 1])
        ) / max(1, len(body) - 1)
        mean_len = float(np.mean([len(l) for l in body]))
        if (nl >= 5 and wrap >= 0.35 and cap < 0.48) or (nl >= 6 and cap < 0.30 and mean_len >= 50):
            bad_prose.append((pid, r["gutenberg_id"], title, nl, round(cap, 2), round(wrap, 2)))

    assert not bad_short, f"Found {len(bad_short)} short/stub added rows: {bad_short[:10]}"
    assert not bad_ads, f"Found {len(bad_ads)} ad/index/letter added rows: {bad_ads[:10]}"
    assert not bad_prose, f"Found {len(bad_prose)} prose-like added rows: {bad_prose[:10]}"


def test_added_poems_have_no_speaker_split_dramas_or_classical_translations(corpus_frames):
    _, _, df_added, _ = corpus_frames
    # No orphaned illustration-caption titles ending in "]
    cap_titles = df_added[df_added["poem_title"].str.contains(r'["”]\s*\]\s*$', regex=True, na=False)]
    assert len(cap_titles) == 0, f"Orphaned illustration-caption titles: {cap_titles[['poem_id', 'poem_title']].to_dict('records')}"

    # No 5-act tragedy or classical translation headers
    trans_drama = df_added[
        df_added["poem_title"].str.contains(
            r"(?:\btragedy\b.*\bfive acts\b|^translations?\s+from\s+(?:horace|homer|virgil|theocritus|lucretius))",
            case=False,
            regex=True,
            na=False,
        )
    ]
    assert len(trans_drama) == 0, f"Tragedy/translation headers found: {trans_drama[['poem_id', 'poem_title']].to_dict('records')}"

    # No book should have >5 repeated character-name speaker titles (generic verse titles like Sonnet/Song/Hymn/Stanzas are allowed)
    allowed_generic = {"sonnet", "song", "hymn", "stanzas", "lines", "epigram", "epitaph", "ode", "ballad", "fable", "morning", "evening", "spring", "winter", "autumn", "summer"}
    speaker_splits = []
    for gid, g in df_added.groupby("gutenberg_id"):
        vc = g["poem_title"].astype(str).str.strip().str.lower().value_counts()
        for t, cnt in vc.items():
            if cnt >= 6 and t not in allowed_generic and len(t.split()) <= 2:
                speaker_splits.append((gid, t, int(cnt)))
    assert not speaker_splits, f"Possible speaker-split dialogues in added books: {speaker_splits}"


def test_year_audit_alignment_and_zero_unverified_in_expansion(corpus_frames):
    df_a, df_b, df_added, _ = corpus_frames
    aud = pd.read_csv(AUDIT_CSV)
    assert len(aud) == len(df_a) + len(df_b)
    assert aud.isna().sum().sum() == 0
    assert set(aud[aud["corpus"] == "A"]["poem_id"]) == set(df_a["poem_id"])
    assert set(aud[aud["corpus"] == "B"]["poem_id"]) == set(df_b["poem_id"])

    aud_added = aud[aud["poem_id"].isin(set(df_added["poem_id"]))]
    assert len(aud_added) == len(df_added)
    assert (aud_added["year_relates_to"] == "book").all(), (
        f"Unexpected year_relates_to in added poems: {aud_added['year_relates_to'].value_counts().to_dict()}"
    )
    assert (aud_added["probability_pct"] >= 85).all()
