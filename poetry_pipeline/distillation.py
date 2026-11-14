"""Phase 1: Grounded Taxonomy Discovery with Representative Documents.

Implements the blueprint's context-grounded distillation: feeding the LLM top cluster
keywords alongside actual representative poems to avoid reducing literary themes to mere
vocabulary or OCR artifacts.
"""

from __future__ import annotations
import json
import re
from typing import Any, Dict, List, Optional, Sequence
import ollama


SCHOLAR_SYSTEM_PROMPT = """You are a literary scholar specializing in 18th-to-20th century English poetry.
Analyze this cluster of poems.
Based on the provided keywords and representative poems, provide:
1. A short interpretive description of the unifying theme (1-2 sentences).
2. Three candidate thematic labels formatted as: broad_category + specific_subtheme (e.g. mortality_decay, nature_sublime).
If the cluster reflects only poetic form, dialect markers, OCR artifacts, or vocabulary rather than a unified theme, reply strictly with 'REJECT_INCOHERENT'.

Format your response as valid JSON:
{
  "status": "VALID" or "REJECT_INCOHERENT",
  "theme_description": "<concise description>",
  "canonical_label": "<primary_subtheme_slug>",
  "candidate_labels": ["<label1>", "<label2>", "<label3>"]
}"""


def distill_cluster(
    topic_id: int,
    keywords: Sequence[str],
    representative_docs: Sequence[str],
    model: str = "llama3",
) -> Dict[str, Any]:
    """Distill a single topic cluster using keywords and representative poem excerpts."""
    prompt = f"Topic ID: {topic_id}\nTop C-TF-IDF Keywords: {list(keywords[:12])}\n\nRepresentative Poems:\n"
    for i, doc in enumerate(representative_docs[:3]):
        # Trim document to avoid excessive prompt size while maintaining poetic texture
        clean_doc = doc.strip()[:800]
        prompt += f"--- Poem {i+1} ---\n{clean_doc}\n\n"

    try:
        response = ollama.chat(
            model=model,
            messages=[
                {"role": "system", "content": SCHOLAR_SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            options={"temperature": 0.2},
        )
        content = response["message"]["content"]
    except Exception as e:
        return {
            "topic_id": topic_id,
            "status": "ERROR",
            "error": str(e),
            "theme_description": "Failed LLM invocation",
            "canonical_label": f"topic_{topic_id}",
            "candidate_labels": [],
        }

    # Parse response
    if "REJECT_INCOHERENT" in content and "status" not in content:
        return {
            "topic_id": topic_id,
            "status": "REJECT_INCOHERENT",
            "theme_description": "Cluster rejected as incoherent or dialect/form artifact.",
            "canonical_label": None,
            "candidate_labels": [],
            "raw_response": content,
        }

    json_match = re.search(r"\{.*\}", content, re.DOTALL)
    if json_match:
        try:
            parsed = json.loads(json_match.group(0))
            parsed["topic_id"] = topic_id
            parsed["raw_response"] = content
            return parsed
        except Exception:
            pass

    return {
        "topic_id": topic_id,
        "status": "VALID",
        "theme_description": content.strip()[:200],
        "canonical_label": f"theme_{topic_id}",
        "candidate_labels": [f"theme_{topic_id}"],
        "raw_response": content,
    }
