"""Unit tests for src/author_audit.py: Time-Slice Author Entropy H_norm(t) and Posthumous Audit."""

import numpy as np
import pandas as pd
import pytest

from src.author_audit import (
    AUTHOR_VITAL_DATES,
    audit_posthumous_collections,
    compute_author_timeslice_dominance_matrix,
    compute_slice_author_entropy,
    normalized_shannon_entropy,
)


def test_normalized_shannon_entropy_properties():
    """Verify H_norm is in [0, 1], equals 1.0 for uniform, and 0.0 for single author."""
    # Single author -> 0.0
    assert normalized_shannon_entropy(np.array([100])) == 0.0

    # Uniform distribution across 4 authors -> 1.0
    uniform_counts = np.array([25, 25, 25, 25])
    assert pytest.approx(normalized_shannon_entropy(uniform_counts), abs=1e-5) == 1.0

    # Skewed distribution: dominance
    skewed = np.array([90, 5, 3, 2])
    h_skewed = normalized_shannon_entropy(skewed)
    assert 0.0 < h_skewed < 1.0
    assert h_skewed < 0.50  # Highly concentrated dominance


def test_compute_slice_author_entropy_flags_dominance():
    """Verify that decades with single author > 20% are flagged as imbalanced."""
    df_toy = pd.DataFrame(
        {
            "author": ["Author A"] * 30 + ["Author B"] * 70,  # Author B has 70% share > 20%
            "first_pub_year": [1855] * 100,
            "word_count": [100] * 100,
        }
    )

    audit_df = compute_slice_author_entropy(df_toy, year_col="first_pub_year", dominance_threshold=0.20)
    assert len(audit_df) == 1
    row = audit_df.iloc[0]
    assert row["decade"] == "1850s"
    assert row["top_doc_author"] == "Author B"
    assert pytest.approx(row["top_doc_share"], abs=1e-3) == 0.70
    assert bool(row["flag_imbalanced"]) is True


def test_compute_author_timeslice_dominance_matrix():
    """Verify author-level dominance contributions across chunks and words."""
    df_toy = pd.DataFrame(
        {
            "author": ["Author A", "Author A", "Author B"],
            "first_pub_year": [1860, 1865, 1868],
            "word_count": [100, 100, 800],  # Author B has only 1 chunk (33%) but 80% of words
        }
    )

    matrix_df = compute_author_timeslice_dominance_matrix(df_toy, year_col="first_pub_year")
    assert len(matrix_df) == 2

    row_a = matrix_df[matrix_df["author"] == "Author A"].iloc[0]
    row_b = matrix_df[matrix_df["author"] == "Author B"].iloc[0]

    assert pytest.approx(row_a["p_doc_share"], abs=1e-3) == 2 / 3
    assert pytest.approx(row_a["p_word_share"], abs=1e-3) == 0.20
    assert pytest.approx(row_b["p_doc_share"], abs=1e-3) == 1 / 3
    assert pytest.approx(row_b["p_word_share"], abs=1e-3) == 0.80

    # Author B has dominance flag
    assert bool(row_b["flag_dominant"]) is True


def test_audit_posthumous_collections():
    """Verify detection of books published > 5 years post-mortem."""
    df_toy = pd.DataFrame(
        {
            "author": ["Emily Dickinson", "Walt Whitman"],
            "first_pub_year": [1896, 1881],  # Dickinson d. 1886 (+10 yrs), Whitman d. 1892 (alive)
            "gutenberg_id": ["12241", "1322"],
            "title": ["Poems Third Series", "Leaves of Grass"],
            "word_count": [5000, 50000],
        }
    )

    post_df = audit_posthumous_collections(df_toy, year_col="first_pub_year", threshold_years=5)
    assert len(post_df) == 1
    assert post_df.iloc[0]["author"] == "Emily Dickinson"
    assert post_df.iloc[0]["years_posthumous"] == 10
    assert post_df.iloc[0]["death_year"] == 1886


def test_vital_dates_coverage():
    """Ensure key canonical poets have vital dates recorded."""
    for poet in [
        "Emily Dickinson",
        "Gerard Manley Hopkins",
        "Henry David Thoreau",
        "Joseph Rodman Drake",
        "Robert Browning",
        "Christina Rossetti",
        "William Morris",
        "Walt Whitman",
        "Paul Laurence Dunbar",
    ]:
        assert poet in AUTHOR_VITAL_DATES
        vital = AUTHOR_VITAL_DATES[poet]
        assert vital["birth"] < vital["death"]
        assert len(vital["nationality"]) > 0
