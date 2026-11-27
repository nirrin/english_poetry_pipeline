"""Phase 2: Multidimensional Taxonomy Classification (category_classifier.py).

Characterizes the likely literary functions of topics without pre-admitting themes,
enforcing grammar-constrained decoding via Ollama JSON schema and evaluating
multidimensional literary roles, author-idiolect diagnostics, and combinational gating.
"""

from __future__ import annotations

import json
import logging
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional

import ollama
from pydantic import BaseModel, Field

from src.validation.evidence_profiles import get_topic_profile

logger = logging.getLogger(__name__)


class PrimaryCategory(str, Enum):
    substantive_theme = "substantive_theme"
    thematic_candidate = "thematic_candidate"
    motif_imagery = "motif_imagery"
    setting_subject = "setting_subject"
    style_register = "style_register"
    author_idiolect_cycle = "author_idiolect_cycle"
    mixed_or_noise = "mixed_or_noise"


class TopicClassificationOutput(BaseModel):
    """Grammar-constrained JSON schema for unified LLM topic characterization."""
    canonical_title: Optional[str] = Field(
        default=None,
        description="Concise 2 to 3 word academic title grounded in evidence (e.g. 'Avian Lyricism', 'Sensory Color')."
    )
    subtitle: Optional[str] = Field(
        default=None,
        description="3 to 6 word explanatory subtitle capturing scope or dual axes."
    )
    primary_category: PrimaryCategory = Field(
        description="Primary literary function of the topic."
    )
    secondary_categories: List[PrimaryCategory] = Field(
        default_factory=list,
        description="Optional secondary literary functions."
    )
    top_signature_keywords: List[str] = Field(
        default_factory=list,
        description="Top 5-8 distinctive signature lemmata anchoring the topic."
    )
    literary_rationale: str = Field(
        description="Detailed literary explanation based purely on vocabulary and exemplars without external labels."
    )
    confidence: float = Field(
        ge=0.0, le=1.0,
        description="Confidence score in the classification (0.0 to 1.0)."
    )
    is_author_idiolect_suspect: bool = Field(
        description="Whether the vocabulary appears driven by an individual author's personal mannerisms or idiolect."
    )
    idiolect_notes: Optional[str] = Field(
        default=None,
        description="Observations regarding potential single-author idiolect dominance."
    )
    eligible_for_combinational_theme: bool = Field(
        description="Whether this topic is suitable for combinational theme synthesis (e.g. motif + setting)."
    )

    @property
    def short_title(self) -> Optional[str]:
        return self.canonical_title

    @property
    def category_type(self) -> str:
        return self.primary_category.value

    @property
    def rationale(self) -> str:
        return self.literary_rationale


class FullTopicClassification(BaseModel):
    """Complete classification record combining LLM analysis and quantitative author audit."""
    topic_id: str
    numeric_id: int
    llm_classification: TopicClassificationOutput
    author_diversity: Dict[str, Any]
    is_statistically_idiolect: bool
    theme_generation_path: str  # 'direct_proposition', 'combinational_synthesis', 'excluded'


def build_classification_prompt(profile: Dict[str, Any]) -> str:
    """Construct evidence-based prompt for literary function classification."""
    top_static = ", ".join(profile["top_terms_static"][:20])
    early_terms = ", ".join(profile["top_terms_dynamic"].get("1800s", [])[:10])
    late_terms = ", ".join(profile["top_terms_dynamic"].get("1920s", [])[:10])
    emerging = ", ".join(profile["lexical_drift"]["emerging_words"][:8])
    declining = ", ".join(profile["lexical_drift"]["declining_words"][:8])

    exemplar_texts = []
    for ex in profile["exemplars"][:5]:
        exemplar_texts.append(
            f"- [{ex['decade_label']}, {ex['author']}] (theta={ex['theta_loading']}, opt_a_wt={ex['option_a_weight']}):\n"
            f"  \"{ex['cleaned_text_excerpt'].replace(chr(10), ' ')}\""
        )
    exemplar_block = "\n".join(exemplar_texts)

    prompt = f"""You are an expert computational literary scholar evaluating an unsupervised lexical topic derived from a corpus of 19th- and early 20th-century poetry.
The topic has been completely blinded of any human-assigned interpretive title. Evaluate it STRICTLY on the basis of its vocabulary and poetic exemplars.

Topic Identifier: {profile['topic_id']}

Top Static Lemmata:
{top_static}

Temporal Diction Trajectory:
- Early (1800s): {early_terms}
- Late (1920s): {late_terms}
- Emerging modern vocabulary: {emerging}
- Declining older vocabulary: {declining}

Exemplary Passages:
{exemplar_block}

Produce a structured JSON characterization adhering to the Unified Literary Topic Schema:
1. canonical_title: Concise 2 to 3 word academic title (e.g. 'Chivalric Romance', 'Sensory Color', 'Elegiac Grief').
2. subtitle: 3 to 6 word explanatory subtitle capturing scope or dual axes.
3. primary_category: Classify into exactly one of:
   - 'substantive_theme': Abstract thematic, philosophical, or existential concern (e.g. mortality, justice, spiritual yearning).
   - 'thematic_candidate': Plausible substantive concern lacking deep philosophical development across contexts.
   - 'motif_imagery': Concrete recurrent sensory imagery or symbolic apparatus (e.g. gold, fire, sea shells, towers).
   - 'setting_subject': Topographical, historical, geographical, or situational backdrop (e.g. pastoral landscape, maritime coastline, battlefield).
   - 'style_register': Prosodic, rhetorical, syntactic, or tonal register (e.g. exclamation, dynamic verbs, colloquial speech).
   - 'author_idiolect_cycle': Idiosyncratic authorial mannerisms or dialect project.
   - 'mixed_or_noise': Residual, incoherent, or accidental collocation.
4. top_signature_keywords: List of 5-8 distinctive signature lemmata anchoring the topic.
5. literary_rationale: Concise literary-historical justification (max 2 sentences).
6. confidence: Confidence score between 0.0 and 1.0.
7. is_author_idiolect_suspect: Boolean indicating whether vocabulary is driven by an individual poet's idiolect.
8. eligible_for_combinational_theme: Boolean indicating whether this topic can combine with substantive themes.

Answer strictly with JSON adhering to the specified schema."""
    return prompt


class CategoryClassifier:
    """Classifies topic literary functions using grammar-constrained decoding."""

    def __init__(
        self,
        model: str = "llama3:latest",
        temperature: float = 0.2,
        backend: str = "ollama_json_schema",
        max_retries: int = 2,
    ) -> None:
        self.model = model
        self.temperature = temperature
        self.backend = backend
        self.max_retries = max_retries

    def classify_topic(
        self,
        topic_profile: Dict[str, Any],
        mock_output: Optional[TopicClassificationOutput] = None,
    ) -> FullTopicClassification:
        """Classify a single topic profile into the multidimensional taxonomy."""
        topic_id = topic_profile["topic_id"]
        numeric_id = topic_profile["numeric_id"]
        auth_div = topic_profile["author_diversity_diagnostics"]

        # Statistical idiolect check: exp_shannon < 4.0 or top author share > 35%
        top_share = auth_div["top_authors"][0]["share"] if auth_div["top_authors"] else 0.0
        exp_shannon = auth_div["exp_shannon"]
        is_stat_idiolect = (exp_shannon < 4.0) or (top_share > 0.35)

        if mock_output is not None:
            llm_result = mock_output
        elif self.backend == "mock":
            # Deterministic mock based on profile contents for fast testing
            primary = PrimaryCategory.thematic_candidate
            static_terms = set(topic_profile["top_terms_static"][:10])
            if any(w in static_terms for w in ["god", "soul", "spirit", "faith", "death"]):
                primary = PrimaryCategory.substantive_theme
            elif any(w in static_terms for w in ["sea", "shore", "wave", "water", "hill"]):
                primary = PrimaryCategory.setting_subject
            elif any(w in static_terms for w in ["gold", "fire", "stone", "red", "color"]):
                primary = PrimaryCategory.motif_imagery
            elif any(w in static_terms for w in ["say", "tell", "speak", "voice", "cry"]):
                primary = PrimaryCategory.style_register

            top_keys = topic_profile.get("top_terms_static", [])[:6]
            title_stem = " & ".join([w.title() for w in top_keys[:2]]) if top_keys else "Poetic Theme"
            llm_result = TopicClassificationOutput(
                canonical_title=title_stem,
                subtitle=f"{title_stem} & Canonical Tropes",
                primary_category=primary,
                secondary_categories=[],
                top_signature_keywords=top_keys,
                literary_rationale="Rule-based classification based on top distinctive lemmata and historical stanzas.",
                confidence=0.88,
                is_author_idiolect_suspect=is_stat_idiolect,
                idiolect_notes=f"Top author share is {top_share:.2%}.",
                eligible_for_combinational_theme=(primary in {PrimaryCategory.motif_imagery, PrimaryCategory.setting_subject, PrimaryCategory.style_register}),
            )
        else:
            prompt = build_classification_prompt(topic_profile)
            schema = TopicClassificationOutput.model_json_schema()

            attempts = 0
            last_err = None
            llm_result = None

            while attempts <= self.max_retries:
                try:
                    res = ollama.chat(
                        model=self.model,
                        messages=[{"role": "user", "content": prompt}],
                        format=schema,
                        options={"temperature": self.temperature},
                    )
                    content = res["message"]["content"]
                    llm_result = TopicClassificationOutput.model_validate_json(content)
                    break
                except Exception as e:
                    last_err = e
                    attempts += 1
                    logger.warning("Retry %d/%d for topic %s: %s", attempts, self.max_retries, topic_id, e)

            if llm_result is None:
                raise RuntimeError(f"Failed to classify topic {topic_id} after retries: {last_err}")

        # Gatekeeping rule
        primary = llm_result.primary_category
        if primary in {PrimaryCategory.substantive_theme, PrimaryCategory.thematic_candidate}:
            path = "direct_proposition"
        elif primary in {PrimaryCategory.motif_imagery, PrimaryCategory.setting_subject, PrimaryCategory.style_register}:
            path = "combinational_synthesis" if llm_result.eligible_for_combinational_theme else "excluded"
        else:
            path = "excluded"

        return FullTopicClassification(
            topic_id=topic_id,
            numeric_id=numeric_id,
            llm_classification=llm_result,
            author_diversity=auth_div,
            is_statistically_idiolect=is_stat_idiolect,
            theme_generation_path=path,
        )


def classify_all_topics(
    profiles_path: Path = Path("artifacts/topic_evidence_profiles.json"),
    output_path: Path = Path("artifacts/topic_classifications.json"),
    classifier: Optional[CategoryClassifier] = None,
) -> Dict[str, Any]:
    """Run multidimensional classification across all topics."""
    if classifier is None:
        classifier = CategoryClassifier()

    with open(profiles_path, "r", encoding="utf-8") as f:
        profiles = json.load(f)

    results = {}
    for topic_id, profile in profiles.items():
        logger.info("Classifying topic %s ...", topic_id)
        res = classifier.classify_topic(profile)
        results[topic_id] = res.model_dump()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    logger.info("Saved classifications for %d topics to %s.", len(results), output_path)
    return results
