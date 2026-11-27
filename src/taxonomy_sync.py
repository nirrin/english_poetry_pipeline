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
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class UnifiedTopicProfileOutput(BaseModel):
    """Unified topic characterization schema shared across Two-Tier and D-ETM pipelines."""
    canonical_title: str = Field(description="Concise 2 to 3 word academic title.")
    subtitle: str = Field(description="3 to 6 word explanatory subtitle capturing scope or dual axes.")
    primary_category: str = Field(
        description="Primary literary function (substantive_theme, thematic_candidate, motif_imagery, setting_subject, style_register, author_idiolect_cycle, mixed_or_noise)."
    )
    eligible_for_combinational_theme: bool = Field(default=True)
    is_author_idiolect_suspect: bool = Field(default=False)
    top_signature_keywords: List[str] = Field(default_factory=list)
    literary_rationale: str = Field(description="1-2 sentence evidence-based academic justification.")
    confidence: float = Field(default=0.90, ge=0.0, le=1.0)

    @property
    def short_title(self) -> str:
        return self.canonical_title

    @property
    def category_type(self) -> str:
        return self.primary_category

    @property
    def rationale(self) -> str:
        return self.literary_rationale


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
    """Construct a grounded Topic Inspection Card prompt for Qwen2.5-14B adhering to the Unified Schema."""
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
        f"You are an expert computational literary historian evaluating an unsupervised poetic topic cluster (Facet {facet_id}).\n"
        f"Top Lemmas: {', '.join(top_lemmas)}\n"
        f"Most Common Poetic Forms: {', '.join(surface_words)}\n"
        f"Representative Original Excerpts:\n" + "\n".join(excerpts) + "\n\n"
        f"Respond strictly in valid JSON adhering to the Unified Literary Topic Schema:\n"
        f'{{\n'
        f'  "canonical_title": "Concise 2-3 word academic title (e.g. \'Avian Lyricism\', \'Sensory Color\')",\n'
        f'  "subtitle": "3-6 word explanatory subtitle capturing scope or dual axes",\n'
        f'  "primary_category": "one of: substantive_theme, thematic_candidate, motif_imagery, setting_subject, style_register, author_idiolect_cycle",\n'
        f'  "eligible_for_combinational_theme": true,\n'
        f'  "is_author_idiolect_suspect": false,\n'
        f'  "top_signature_keywords": ["lemma1", "lemma2", ...],\n'
        f'  "literary_rationale": "1-2 sentence scholarly justification grounded strictly in the keywords and excerpts above",\n'
        f'  "confidence": 0.95\n'
        f'}}'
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


def generate_unified_profile_from_evidence(
    facet_id: int,
    top_lemmas: Sequence[str],
    lemma_to_surface: Dict[str, Counter],
    top_author: Optional[str] = None,
    is_author_flagged: bool = False,
) -> UnifiedTopicProfileOutput:
    """Generate complete UnifiedTopicProfileOutput using deterministic evidence synthesis."""
    surfaces = [most_common_surface(w, lemma_to_surface).title() for w in top_lemmas[:6]]
    title = generate_grounded_title_from_evidence(
        facet_id=facet_id,
        top_lemmas=top_lemmas,
        lemma_to_surface=lemma_to_surface,
        top_author=top_author,
        is_author_flagged=is_author_flagged,
    )
    keywords = [w.lower() for w in top_lemmas[:10]]
    if is_author_flagged:
        cat = "author_idiolect_cycle"
    elif any(k in keywords for k in ["god", "soul", "spirit", "faith", "death", "love", "sin", "truth"]):
        cat = "substantive_theme"
    elif any(k in keywords for k in ["sea", "shore", "wave", "water", "mountain", "hill", "city", "street"]):
        cat = "setting_subject"
    elif any(k in keywords for k in ["say", "tell", "speak", "voice", "cry", "sing", "rhyme", "meter"]):
        cat = "style_register"
    elif any(k in keywords for k in ["gold", "flower", "rose", "bird", "wing", "star", "sun", "light"]):
        cat = "motif_imagery"
    else:
        cat = "thematic_candidate"

    sub = f"{surfaces[0]} & {surfaces[1]} Tropes" if len(surfaces) >= 2 else "Poetic Motif"
    rationale = f"Cluster grounded in prominent historical lemmata: {', '.join(top_lemmas[:5])}."

    return UnifiedTopicProfileOutput(
        canonical_title=title,
        subtitle=sub,
        primary_category=cat,
        eligible_for_combinational_theme=(cat in {"motif_imagery", "setting_subject", "style_register"}),
        is_author_idiolect_suspect=is_author_flagged,
        top_signature_keywords=list(top_lemmas[:6]),
        literary_rationale=rationale,
        confidence=0.88,
    )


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
