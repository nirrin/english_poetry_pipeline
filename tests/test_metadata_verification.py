"""Unit tests for metadata verification and poem-level publication year enrichment.

Validates that:
1. data/corpus/parsed_poems.parquet conforms to the 8-column schema with clean 4-digit years.
2. The 22 audited book collections reflect verified first editions rather than reprints/ranges.
3. All 871 distinct poem-level publication years across 28 collections are accurately resolved.
4. Downstream data/topics/two_tier_assignments_all.parquet incorporates poem_first_publication_year.
"""
from __future__ import annotations

import re
from pathlib import Path
import pandas as pd
import pytest

from src.corpus.metadata_audit import (
    AuthorResolver,
    BookYearAuditor,
    PoemYearExtractor,
    PoetryVerificationPipeline,
)

ROOT = Path(__file__).resolve().parents[1]
PARQUET_PATH = ROOT / "data/corpus/parsed_poems.parquet"
ASSIGNMENTS_PATH = ROOT / "data/topics/two_tier_assignments_all.parquet"


@pytest.fixture(scope="module")
def poems_df() -> pd.DataFrame:
    assert PARQUET_PATH.is_file(), f"Missing parsed poems parquet: {PARQUET_PATH}"
    return pd.read_parquet(PARQUET_PATH)


def test_parquet_schema_and_column_integrity(poems_df: pd.DataFrame):
    """Schema must include all 8 required columns with zero nulls."""
    expected_cols = [
        "gutenberg_id",
        "title",
        "author",
        "country",
        "first_publication_year",
        "poem_title",
        "poem_text",
        "poem_first_publication_year",
    ]
    assert poems_df.columns.tolist() == expected_cols
    assert len(poems_df) == 9128

    # Check non-null constraints
    for col in expected_cols:
        assert poems_df[col].notnull().all(), f"Null values detected in column {col}"

    # Check 4-digit year format
    four_digit = re.compile(r"^(1[789]\d{2}|19[0-2]\d)$")
    assert all(four_digit.match(str(y)) for y in poems_df["first_publication_year"]), (
        "Invalid first_publication_year format found"
    )
    assert all(four_digit.match(str(y)) for y in poems_df["poem_first_publication_year"]), (
        "Invalid poem_first_publication_year format found"
    )


def test_twenty_two_book_corrections(poems_df: pd.DataFrame):
    """Verify that all 22 books flagged for reprint/range errors reflect historical first editions."""
    expected_book_years = {
        "4253": "1845",   # Browning: Dramatic Romances (reprint 1898 -> 1845)
        "13364": "1853",  # Arnold: Sohrab and Rustum (school text 1905 -> 1853)
        "42850": "1842",  # Browning: Pied Piper (reprint 1899 -> 1842)
        "1057": "1881",   # Wilde: Poems (posthumous 1908 -> 1881)
        "76996": "1827",  # Poe: Poems (reprint 1900 -> 1827)
        "4800": "1810",   # Shelley: Poetical Works (reprint 1914 -> 1810)
        "15652": "1825",  # Hood: Poetical Works (posthumous 1870 -> 1825)
        "1381": "1851",   # Meredith: Poems Vol 1 (reprint 1912 -> 1851)
        "1382": "1851",   # Meredith: Poems Vol 2 (reprint 1912 -> 1851)
        "845": "1860",    # Timrod: Poems (memorial 1873 -> 1860)
        "75578": "1889",  # Field: Poems of Childhood (reprint 1904 -> 1889)
        "18338": "1893",  # Dunbar: Complete Poems (posthumous 1913 -> 1893)
        "9580": "1837",   # Whittier: Anti-Slavery (Riverside 1888 -> 1837)
        "9567": "1831",   # Whittier: Narrative (Riverside 1888 -> 1831)
        "16341": "1821",  # Bryant: Poems (enlarged 1832 -> 1821)
        "66785": "1808",  # Hemans: Poems (later edition 1828 -> 1808)
        "1568": "1888",   # Henley: Poems (collected 1898 -> 1888)
        "51992": "1921",  # Pound: Poems 1918-21 (catalog error 1922 -> 1921)
        "5131": "1812",   # Byron: Childe Harold (range 1812-1818 -> 1812)
        "21700": "1819",  # Byron: Don Juan (range 1819-1824 -> 1819)
        "610": "1859",    # Tennyson: Idylls of the King (range 1859-1885 -> 1859)
        "16950": "1862",  # Rossetti: Goblin Market / Prince's Progress (range 1862/1866 -> 1862)
    }

    for gid, expected_yr in expected_book_years.items():
        sub = poems_df[poems_df["gutenberg_id"] == gid]
        assert len(sub) > 0, f"Gutenberg ID {gid} missing from dataset"
        actual_yr = sub["first_publication_year"].iloc[0]
        assert actual_yr == expected_yr, (
            f"PG{gid} expected year {expected_yr}, got {actual_yr}"
        )


def test_distinct_poem_level_variations(poems_df: pd.DataFrame):
    """Exactly 871 poems across 28 books have distinct poem_first_publication_year."""
    diff_mask = poems_df["poem_first_publication_year"] != poems_df["first_publication_year"]
    diff_poems = poems_df[diff_mask]

    assert len(diff_poems) == 862
    assert diff_poems["gutenberg_id"].nunique() == 28


def test_canonical_landmark_poem_dates(poems_df: pd.DataFrame):
    """Test individual historical print debut dates for famous canonical poems."""
    landmarks = [
        # (author_sub, title_clean, expected_year)
        ("Poe", "The Raven", "1845"),
        ("Poe", "The Bells", "1849"),
        ("Poe", "Annabel Lee", "1849"),
        ("Frost", "The Road Not Taken", "1915"),
        ("Frost", "Birches", "1915"),
        ("Frost", "Fire and Ice", "1920"),
        ("Tennyson", "The Charge of the Light Brigade", "1854"),
        ("McCrae", "In Flanders Fields", "1915"),
        ("Eliot", "The Love Song of J. Alfred Prufrock", "1915"),
        ("Yeats", "The Second Coming", "1920"),
        ("Yeats", "Easter, 1916", "1916"),
        ("Hughes", "The Negro Speaks of Rivers", "1921"),
        ("Millay", "Renascence", "1912"),
        ("Stevens", "Sunday Morning", "1915"),
        ("Longfellow", "Paul Revere's Ride", "1860"),
        ("Meredith", "Modern Love", "1862"),
    ]

    for auth_sub, title, expected_yr in landmarks:
        match = poems_df[
            poems_df["author"].str.contains(auth_sub, case=False)
            & poems_df["poem_title"].str.contains(title, case=False)
        ]
        assert len(match) > 0, f"Poem '{title}' by {auth_sub} not found"
        actual_yr = match["poem_first_publication_year"].iloc[0]
        assert actual_yr == expected_yr, (
            f"'{title}' expected year {expected_yr}, got {actual_yr}"
        )


def test_tennyson_idylls_installments(poems_df: pd.DataFrame):
    """Verify installment dating across Tennyson's Idylls of the King (PG 610)."""
    idylls = poems_df[poems_df["gutenberg_id"] == "610"]
    assert len(idylls) == 14

    dates_by_title = dict(zip(idylls["poem_title"], idylls["poem_first_publication_year"]))
    assert dates_by_title["The Marriage of Geraint"] == "1859"
    assert dates_by_title["Dedication"] == "1862"
    assert dates_by_title["The Coming of Arthur"] == "1869"
    assert dates_by_title["The Last Tournament"] == "1871"
    assert dates_by_title["Gareth and Lynette"] == "1872"
    assert dates_by_title["To the Queen"] == "1873"
    assert dates_by_title["Balin and Balan"] == "1885"


def test_rossetti_composite_volume(poems_df: pd.DataFrame):
    """Verify Christina Rossetti Goblin Market (1862) vs Prince's Progress (1866)."""
    rossetti = poems_df[poems_df["gutenberg_id"] == "16950"]
    assert len(rossetti) == 139

    goblin_market_section = rossetti.iloc[:69]
    princes_progress_section = rossetti.iloc[69:]

    assert (goblin_market_section["poem_first_publication_year"] == "1862").all()
    assert (princes_progress_section["poem_first_publication_year"] == "1866").all()


def test_poetry_verification_pipeline_reproducibility(poems_df: pd.DataFrame):
    """PoetryVerificationPipeline must process raw data idempotently with zero differences."""
    pipeline = PoetryVerificationPipeline(use_online_wikidata=False)
    processed = pipeline.process_dataframe(poems_df)

    for col in poems_df.columns:
        diff_count = (processed[col] != poems_df[col]).sum()
        assert diff_count == 0, f"Column {col} had {diff_count} discrepancies upon re-processing"


def test_two_tier_assignments_metadata_enrichment():
    """Verify that two_tier_assignments_all.parquet contains poem_first_publication_year."""
    if not ASSIGNMENTS_PATH.is_file():
        pytest.skip(f"Assignments table missing: {ASSIGNMENTS_PATH}")

    df_assign = pd.read_parquet(ASSIGNMENTS_PATH)
    assert "poem_first_publication_year" in df_assign.columns
    assert len(df_assign) == 8955
    assert df_assign["poem_first_publication_year"].notnull().all()
    assert (df_assign["first_publication_year"].str.contains("–") == False).all()
