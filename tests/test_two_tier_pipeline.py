"""Unit tests for Two-Tier Hierarchical Topic Discovery Pipeline (Alternative A, v0.3.0)."""

from __future__ import annotations
import json
import numpy as np
import pandas as pd
import pytest

from src.config import PipelineConfig, POETIC_STOPWORDS
from src.discovery import TopicDiscoveryEngine, DiscoveryResult
from src.hierarchy import HierarchicalTopicAgglomerator, TwoTierTaxonomy
from src.reflection import DiagnosticReflectionEngine
from src.synthesis import InductiveTopicSynthesizer
from src.pipeline import TwoTierReflectivePipeline


@pytest.fixture
def mini_poetry_df() -> pd.DataFrame:
    """Fixture creating 24 diverse mini poems across 3 distinct semantic domains."""
    poems = [
        # Domain 1: Maritime / Ocean
        {"canonical_poem_id": "P-101", "poet": "Samuel Coleridge", "poem_title": "The Ancient Mariner", "decade": 1790,
         "poem_text": "The ship was cheered the harbour cleared merrily did we drop below the kirk below the hill below the lighthouse top."},
        {"canonical_poem_id": "P-102", "poet": "Samuel Coleridge", "poem_title": "Ocean Waves", "decade": 1790,
         "poem_text": "Water water everywhere and all the boards did shrink water water everywhere nor any drop to drink."},
        {"canonical_poem_id": "P-103", "poet": "Lord Byron", "poem_title": "Roll On Ocean", "decade": 1810,
         "poem_text": "Roll on thou deep and dark blue Ocean roll ten thousand fleets sweep over thee in vain."},
        {"canonical_poem_id": "P-104", "poet": "Lord Byron", "poem_title": "The Sea Tempest", "decade": 1810,
         "poem_text": "The sea was boiling with foaming tides and howling winds that tore the sails asunder upon the deep."},
        {"canonical_poem_id": "P-105", "poet": "William Wordsworth", "poem_title": "Sea Shore", "decade": 1800,
         "poem_text": "Listen the mighty Being is awake and doth with his eternal motion make a sound like thunder everlastingly."},
        {"canonical_poem_id": "P-106", "poet": "John Keats", "poem_title": "On the Sea", "decade": 1810,
         "poem_text": "It keeps eternal whisperings around desolate shores and with its waves doth feed twice ten thousand caverns."},
        {"canonical_poem_id": "P-107", "poet": "Percy Shelley", "poem_title": "A Summer Evening Churchyard", "decade": 1810,
         "poem_text": "The wind has fallen the ship sleeps on the wave motionless in the midnight ocean under silent stars."},
        {"canonical_poem_id": "P-108", "poet": "Alfred Tennyson", "poem_title": "Crossing the Bar", "decade": 1880,
         "poem_text": "Sunset and evening star and one clear call for me and may there be no moaning of the bar when I put out to sea."},

        # Domain 2: Warfare / Chivalric Battle
        {"canonical_poem_id": "P-201", "poet": "Alfred Tennyson", "poem_title": "Charge of the Light Brigade", "decade": 1850,
         "poem_text": "Half a league half a league half a league onward into the valley of Death rode the six hundred cannon to right of them."},
        {"canonical_poem_id": "P-202", "poet": "Alfred Tennyson", "poem_title": "The Revenge", "decade": 1870,
         "poem_text": "At Flores in the Azores Sir Richard Grenville lay and the Spanish fleet with fifty-three sail came flying along the bay."},
        {"canonical_poem_id": "P-203", "poet": "Robert Browning", "poem_title": "Cavalier Tunes", "decade": 1840,
         "poem_text": "Boot saddle to horse and away rescue my castle before the break of day with swords and lances drawn."},
        {"canonical_poem_id": "P-204", "poet": "Robert Browning", "poem_title": "Incident of the French Camp", "decade": 1840,
         "poem_text": "You know we French stormed Ratisbon a mile or so away on a little mound Napoleon stood on our storming day."},
        {"canonical_poem_id": "P-205", "poet": "Thomas Hardy", "poem_title": "The Man He Killed", "decade": 1900,
         "poem_text": "Had he and I but met by some old ancient inn we should have sat us down to wet right many a nipperkin but ranged as infantry."},
        {"canonical_poem_id": "P-206", "poet": "Wilfred Owen", "poem_title": "Anthem for Doomed Youth", "decade": 1910,
         "poem_text": "What passing-bells for these who die as cattle only the monstrous anger of the guns only the stuttering rifles rapid rattle."},
        {"canonical_poem_id": "P-207", "poet": "Wilfred Owen", "poem_title": "Dulce et Decorum Est", "decade": 1910,
         "poem_text": "Bent double like old beggars under sacks knock-kneed coughing like hags we cursed through sludge till on haunting flares."},
        {"canonical_poem_id": "P-208", "poet": "Siegfried Sassoon", "poem_title": "Attack", "decade": 1910,
         "poem_text": "At dawn the ridge emerges massed and dun in the wild purple of the glowing sun shivering tank crews dread the barrage."},

        # Domain 3: Romantic Love / Courtship
        {"canonical_poem_id": "P-301", "poet": "Elizabeth Browning", "poem_title": "How Do I Love Thee", "decade": 1850,
         "poem_text": "How do I love thee let me count the ways I love thee to the depth and breadth and height my soul can reach."},
        {"canonical_poem_id": "P-302", "poet": "Elizabeth Browning", "poem_title": "Beloved", "decade": 1850,
         "poem_text": "Beloved my beloved when I think that thou hast come to me so late in life my heart doth leap with joy and tears."},
        {"canonical_poem_id": "P-303", "poet": "Robert Browning", "poem_title": "Meeting at Night", "decade": 1840,
         "poem_text": "The gray sea and the long black land and the yellow half-moon large and low a tap at the pane the quick sharp scratch."},
        {"canonical_poem_id": "P-304", "poet": "Christina Rossetti", "poem_title": "A Birthday", "decade": 1860,
         "poem_text": "My heart is like a singing bird whose nest is in a watered shoot my heart is like an apple-tree whose boughs are bent with fruit."},
        {"canonical_poem_id": "P-305", "poet": "Christina Rossetti", "poem_title": "Remember", "decade": 1860,
         "poem_text": "Remember me when I am gone away gone far away into the silent land when you can no more hold me by the hand."},
        {"canonical_poem_id": "P-306", "poet": "John Keats", "poem_title": "Bright Star", "decade": 1810,
         "poem_text": "Bright star would I were stedfast as thou art not in lone splendour hung aloft the night but pillow'd upon my fair love's breast."},
        {"canonical_poem_id": "P-307", "poet": "Lord Byron", "poem_title": "She Walks in Beauty", "decade": 1810,
         "poem_text": "She walks in beauty like the night of cloudless climes and starry skies and all that's best of dark and bright meet in her aspect."},
        {"canonical_poem_id": "P-308", "poet": "Percy Shelley", "poem_title": "Love's Philosophy", "decade": 1810,
         "poem_text": "The fountains mingle with the river and the rivers with the ocean the winds of heaven mix for ever with a sweet emotion."},
    ]
    return pd.DataFrame(poems)


def test_config_adaptation():
    """Verify that configuration adapts cleanly to varying cohort sizes."""
    cfg = PipelineConfig()
    adapted_200 = cfg.adapt_for_sample_size(200)
    assert adapted_200.hdbscan_min_cluster_size <= 10
    assert adapted_200.target_nr_facets <= 20
    assert adapted_200.target_nr_macro_pillars <= 6

    adapted_10k = cfg.adapt_for_sample_size(9767)
    assert adapted_10k.target_nr_facets == 60
    assert adapted_10k.target_nr_macro_pillars == 12


def test_poetic_stopwords_completeness():
    """Verify standard and poetic stopwords are merged without duplicates."""
    cfg = PipelineConfig()
    sw = cfg.get_full_stopwords()
    assert "thee" in sw
    assert "thou" in sw
    assert "hath" in sw
    assert "er" in sw
    assert len(sw) > len(POETIC_STOPWORDS)


@pytest.mark.integration
def test_chunk_mean_long_poem_embedding():
    """Verify that long poems (>250 words) are processed via chunk-mean pooling without truncation."""
    cfg = PipelineConfig(embedding_strategy="chunk_mean", chunk_max_tokens=50, chunk_overlap=10)
    engine = TopicDiscoveryEngine(cfg)

    long_poem = "\n\n".join([f"Stanza {i}: The ocean rolls and winds howl across the deep dark waters with salt and foam upon the surging wave." for i in range(10)])
    assert len(long_poem.split()) > 150

    embs = engine.compute_embeddings([long_poem], show_progress_bar=False)
    assert embs.shape == (1, 384)
    # Check L2 normalization
    norm = np.linalg.norm(embs[0])
    assert abs(norm - 1.0) < 1e-4


@pytest.mark.integration
def test_discovery_engine_outlier_preservation(mini_poetry_df):
    """Test unsupervised embedding and granular facet discovery with outlier tracking."""
    cfg = PipelineConfig(preserve_outliers=True).adapt_for_sample_size(len(mini_poetry_df))
    engine = TopicDiscoveryEngine(cfg)

    docs = mini_poetry_df["poem_text"].tolist()
    embeddings = engine.compute_embeddings(docs, show_progress_bar=False)
    assert embeddings.shape == (len(docs), 384)

    discovery = engine.discover_facets(docs, embeddings=embeddings)
    assert len(discovery.topic_ids) >= 1
    assert len(discovery.doc_assignments) == len(docs)
    assert len(discovery.raw_assignments) == len(docs)
    assert len(discovery.is_outlier) == len(docs)
    assert "exceeding_192_words" in discovery.token_length_stats


def test_hierarchical_agglomeration_and_cohesion():
    """Test mathematical grouping of facet centroids into macro pillars with intra-pillar cohesion."""
    cfg = PipelineConfig()
    agglomerator = HierarchicalTopicAgglomerator(cfg)

    rng = np.random.RandomState(42)
    topic_ids = [0, 1, 2, 3, 4, 5]
    centroids = {t: rng.randn(384).astype(np.float32) for t in topic_ids}
    for t in centroids:
        centroids[t] /= np.linalg.norm(centroids[t])

    discovery = DiscoveryResult(
        topic_ids=topic_ids,
        topic_sizes={t: 10 for t in topic_ids},
        doc_assignments=[0] * 60,
        raw_assignments=[0] * 60,
        is_outlier=[False] * 60,
        top_keywords={t: [f"word_{t}_{i}" for i in range(5)] for t in topic_ids},
        centroids=centroids,
        embeddings=rng.randn(60, 384).astype(np.float32),
        feature_names=["word"],
        topic_model=None,
    )

    taxonomy = agglomerator.build_hierarchy(discovery, target_macro_pillars=3)
    assert len(taxonomy.macro_pillars) == 3
    for p in taxonomy.macro_pillars.values():
        assert hasattr(p, "cohesion_score")
        assert hasattr(p, "nearest_competing_pillar_id")
        assert p.nearest_competing_distance > 0.0


def test_diagnostic_reflection_with_effective_authors(mini_poetry_df):
    """Test statistical diagnostics: N_effective (1/HHI) and relative temporal enrichment."""
    cfg = PipelineConfig()
    reflection_engine = DiagnosticReflectionEngine(cfg)

    docs = mini_poetry_df["poem_text"].tolist()
    rng = np.random.RandomState(42)
    embs = rng.randn(len(docs), 384).astype(np.float32)
    assignments = [0 if r["poet"] == "Samuel Coleridge" else 1 for _, r in mini_poetry_df.iterrows()]

    discovery = DiscoveryResult(
        topic_ids=[0, 1],
        topic_sizes={0: 2, 1: len(docs) - 2},
        doc_assignments=assignments,
        raw_assignments=assignments,
        is_outlier=[False] * len(docs),
        top_keywords={0: ["sea", "mariner", "ship"], 1: ["love", "war", "battle"]},
        centroids={0: embs[0], 1: embs[1]},
        embeddings=embs,
        feature_names=["word"],
        topic_model=None,
    )

    agglomerator = HierarchicalTopicAgglomerator(cfg)
    taxonomy = agglomerator.build_hierarchy(discovery, target_macro_pillars=2)

    audit = reflection_engine.audit(mini_poetry_df, discovery, taxonomy)
    assert 0 in audit.facet_diagnostics
    diag_0 = audit.facet_diagnostics[0]
    assert diag_0["n_effective_authors"] == 1.0  # Coleridge dominates 100% -> 1/HHI = 1.0
    assert "max_enrichment_val" in diag_0


@pytest.mark.integration
def test_end_to_end_multi_label_pipeline(mini_poetry_df):
    """Test full pipeline run producing non-exclusive multi-label topic scores."""
    pipeline = TwoTierReflectivePipeline(PipelineConfig(require_source_provenance=False))
    output = pipeline.run(mini_poetry_df, use_llm=False)

    df_out = output.assignments_df
    assert len(df_out) == len(mini_poetry_df)

    # Verify multi-label continuous attribution columns
    assert "primary_macro_pillar" in df_out.columns
    assert "primary_macro_score" in df_out.columns
    assert "secondary_macro_pillar" in df_out.columns
    assert "secondary_macro_score" in df_out.columns
    assert "all_macro_scores_json" in df_out.columns
    assert "is_outlier" in df_out.columns
    assert "is_theme_abstained" in df_out.columns
    assert "facet_synthesis_source" in df_out.columns
    assert "macro_synthesis_source" in df_out.columns
    assert "book_title" in df_out.columns
    assert "first_publication_year" in df_out.columns
    assert "date_confidence" in df_out.columns

    # Verify scores are continuous and between 0.0 and 1.0
    for _, row in df_out.iterrows():
        assert 0.0 <= row["primary_macro_score"] <= 1.0
        assert 0.0 <= row["secondary_macro_score"] <= 1.0
        assert row["date_confidence"] in ["high", "medium", "low"]
        assert row["facet_synthesis_source"] in ["llm_batched", "heuristic_fallback", "unknown"]
        scores_dict = json.loads(row["all_macro_scores_json"])
        assert len(scores_dict) > 0
