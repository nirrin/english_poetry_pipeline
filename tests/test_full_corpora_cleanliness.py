"""Full-corpus cleanliness & integrity verification over ALL 24,075 poems across
both Corpus A (data/corpus/all_poems.parquet) and Corpus B
(data/corpus_b_separate/corpus_b_poems.parquet).
"""
from __future__ import annotations

import importlib
import re
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
PARSER = importlib.import_module("scripts.02c_parse_and_segment")
PARQUET_A = ROOT / "data/corpus/all_poems.parquet"
PARQUET_B = ROOT / "data/corpus_b_separate/corpus_b_poems.parquet"
AUDIT_CSV = ROOT / "data/corpus/year_column_audit.csv"


@pytest.fixture(scope="module")
def full_corpora():
    df_a = pd.read_parquet(PARQUET_A)
    df_b = pd.read_parquet(PARQUET_B)
    return df_a, df_b


def test_full_corpora_schema_window_and_300_authors(full_corpora):
    df_a, df_b = full_corpora
    expected_cols = [
        "poem_id", "gutenberg_id", "title", "author", "country",
        "poem_title", "poem_text", "year", "birth", "death",
        "nationality", "sex", "norton_5th_poems", "book_count",
    ]
    assert list(df_a.columns) == expected_cols
    assert list(df_b.columns) == expected_cols
    assert df_a["poem_id"].is_unique and df_b["poem_id"].is_unique
    assert (df_a["poem_text"].str.strip() == "").sum() == 0
    assert (df_b["poem_text"].str.strip() == "").sum() == 0
    assert df_a["year"].astype(int).between(1798, 1929).all()
    assert df_b["year"].astype(int).between(1798, 1929).all()
    assert pd.concat([df_a[["author"]], df_b[["author"]]])["author"].nunique() == 300


@pytest.mark.parametrize("corpus_idx", [0, 1], ids=["Corpus_A", "Corpus_B"])
def test_full_corpora_zero_pg_markup_or_trailing_colophons(full_corpora, corpus_idx):
    df = full_corpora[corpus_idx]
    forbidden = [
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
    for pat in forbidden:
        hits = df[df["poem_text"].str.contains(pat, case=False, na=False)]
        assert len(hits) == 0, f"Found {len(hits)} matches for {pat}: {hits['poem_id'].head(5).tolist()}"

    colophon_re = re.compile(
        r"(?:ERRATA\.?|ERRATUM\.?|PRINTED BY\s+[A-Z]|Printed by\s+[A-Z].*Press\.?|"
        r"THE FIRST EDITION OF THIS BOOK CONSISTS)\s*$",
        re.S,
    )
    tail_hits = df[df["poem_text"].str.contains(colophon_re, na=False)]
    assert len(tail_hits) == 0, f"Trailing colophons found: {tail_hits['poem_id'].head(5).tolist()}"


@pytest.mark.parametrize("corpus_idx", [0, 1], ids=["Corpus_A", "Corpus_B"])
def test_full_corpora_zero_tocs_indexes_ads_letters_or_caption_splits(full_corpora, corpus_idx):
    df = full_corpora[corpus_idx]
    ad_or_index_re = re.compile(
        r"(?:\b(?:12mo|8vo|crown 8vo|fcap)\b.*\b(?:muslin|cloth|boards|price|\$\s*\d)\b|"
        r"\boffers for sale\b|\bindex of first lines\b|\bindex of titles\b|"
        r"\btable of contents\b|\bmy dear sir\s*:--|\byours truly,\s*\n|"
        r"^\s*NOTE\s*\(\d{4}\)|^\s*MS\.\s+[A-Z].*preserved in the british museum|"
        r"\bentered according to act of congress\b)",
        re.I | re.M | re.S,
    )
    toc_hits = []
    ad_hits = []
    caption_hits = []
    tragedy_hits = []

    for _, r in df.iterrows():
        pid = str(r["poem_id"])
        title = str(r["poem_title"])
        text = str(r["poem_text"])
        lines = text.splitlines()
        if PARSER._is_contents_listing_span(lines):
            toc_hits.append((pid, title))
        if ad_or_index_re.search(text[:1_500]):
            ad_hits.append((pid, title))
        if re.search(r'["”]\s*\]\s*$', title.strip()):
            caption_hits.append((pid, title))
        if re.search(r"\btragedy\.?\s+in\s+five\s+acts\b", title, re.I):
            tragedy_hits.append((pid, title))

    assert not toc_hits, f"TOC spans found: {toc_hits[:10]}"
    assert not ad_hits, f"Ad/index/letter/copyright spans found: {ad_hits[:10]}"
    assert not caption_hits, f"Orphaned illustration-caption titles found: {caption_hits[:10]}"
    assert not tragedy_hits, f"5-act tragedy titles found: {tragedy_hits[:10]}"


def test_full_corpora_year_audit_alignment(full_corpora):
    df_a, df_b = full_corpora
    aud = pd.read_csv(AUDIT_CSV)
    assert len(aud) == len(df_a) + len(df_b)
    assert aud.isna().sum().sum() == 0
    assert set(aud[aud["corpus"] == "A"]["poem_id"]) == set(df_a["poem_id"])
    assert set(aud[aud["corpus"] == "B"]["poem_id"]) == set(df_b["poem_id"])
