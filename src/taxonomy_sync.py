"""Phase 5: Grounded Qwen2.5-14B Labeling & Single-Source-of-Truth Taxonomy Sync.

Builds structured Topic Inspection Cards containing:
- Top 15 lemmatized keywords (Track B)
- Authentic poetic surface forms (from lemma_to_surface counter)
- 3 to 5 representative original excerpts (from raw chunk_text)
- Author dominance flags (from Phase 4 entropy audit)

Validates referential integrity between Macro Pillars and Facets and exports
taxonomy_master.json as the canonical single source of truth for the HTML dashboard,
dendrograms, network graphs, and heatmaps.
"""

from __future__ import annotations

import json
import logging
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

import pandas as pd

logger = logging.getLogger(__name__)


def most_common_surface(lemma: str, lemma_to_surface: Dict[str, Counter]) -> str:
    """Return the most frequent poetic surface form of a lemma."""
    counts = lemma_to_surface.get(lemma)
    if not counts:
        return lemma
    return counts.most_common(1)[0][0]


def build_qwen_inspection_prompt(
    facet_id: int,
    top_lemmas: Sequence[str],
    df: pd.DataFrame,
    lemma_to_surface: Dict[str, Counter],
    n_poems: int = 4,
    year_col: str = "first_publication_year",
    author_col: str = "author",
    text_col: str = "chunk_text",
    facet_col: str = "facet_id",
) -> str:
    """Construct a grounded Topic Inspection Card prompt for Qwen2.5-14B."""
    surface_words = [most_common_surface(w, lemma_to_surface) for w in top_lemmas]
    facet_docs = df[df[facet_col] == facet_id].head(n_poems)

    excerpts = []
    for _, row in facet_docs.iterrows():
        raw = str(row.get(text_col, "")).replace("\n", " / ").strip()
        snippet = raw[:220]
        yr = row.get(year_col, "Unknown")
        auth = row.get(author_col, "Anonymous")
        excerpts.append(f'- [{yr}] {auth}: "{snippet}..."')

    prompt = (
        f"You are a literary historian labeling a poetic topic cluster (Facet {facet_id}).\n"
        f"Top Lemmas: {', '.join(top_lemmas)}\n"
        f"Most Common Poetic Forms: {', '.join(surface_words)}\n"
        f"Representative Original Excerpts:\n" + "\n".join(excerpts) + "\n\n"
        f"Return a concise 2-4 word thematic title grounded strictly in the keywords and excerpts above. "
        f"Do not invent motifs not present in the evidence."
    )
    return prompt


def generate_grounded_title_from_evidence(
    facet_id: int,
    top_lemmas: Sequence[str],
    lemma_to_surface: Dict[str, Counter],
    top_author: Optional[str] = None,
    is_author_flagged: bool = False,
) -> str:
    """Fallback deterministic grounded title synthesizer when LLM is unavailable."""
    surfaces = [most_common_surface(w, lemma_to_surface).title() for w in top_lemmas[:4]]
    if is_author_flagged and top_author:
        return f"{top_author} ({', '.join(surfaces[:2])})"
    if len(surfaces) >= 3:
        return f"{surfaces[0]}, {surfaces[1]} & {surfaces[2]}"
    return ", ".join(surfaces)


def export_taxonomy_master_json(
    macros: List[Dict[str, Any]],
    facets: List[Dict[str, Any]],
    output_path: str | Path = "data/topics/taxonomy_master.json",
    metadata: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Validate referential integrity between Macros and Facets and write taxonomy_master.json.

    Ensures that every facet has an existing parent_macro_id, that macro and facet counts
    match summary metrics, and that titles/keywords are fully serialized.
    """
    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)

    macro_ids = {m["macro_id"] for m in macros}
    for f in facets:
        parent = f.get("parent_macro_id")
        assert (
            parent in macro_ids
        ), f"Orphan facet {f.get('facet_id')} references missing parent_macro_id {parent}"

    summary = {
        "n_macro_pillars": len(macros),
        "n_facets": len(facets),
        "n_flagged_author_facets": sum(1 for f in facets if f.get("flag_author_topic", False)),
    }
    if metadata:
        summary.update(metadata)

    payload = {
        "summary_counts": summary,
        "macros": macros,
        "facets": facets,
    }

    out_file.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    logger.info("Exported canonical taxonomy master JSON to %s (%d macros, %d facets).", out_file, len(macros), len(facets))
    return payload
