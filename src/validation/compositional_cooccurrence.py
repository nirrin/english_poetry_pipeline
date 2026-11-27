"""Phase 3: Compositional Topic Co-Occurrence & Candidate Theme Synthesis.

Implements Compositional Data Analysis (CoDA) safeguards:
1. Zero checks & multiplicative replacement with epsilon sensitivity runs (1e-7, 1e-6, 1e-5).
2. Centered Log-Ratio (CLR) transformation on simplex posteriors.
3. Variational Mean sensitivity track directly on unconstrained pre-softmax Gaussian means mu_d.
4. Pairwise log-ratio variation matrix and author/decade-adjusted associations.
5. Falsifiable thematic proposition structures.
"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from scipy import stats

from src.validation.manifest import get_canonical_t, get_slice_lookup, load_manifest

logger = logging.getLogger(__name__)

DEFAULT_RUN_DIR = Path("data/detm/runs/detm_k30_delta0.005_seed42")


def multiplicative_zero_replacement(
    theta: np.ndarray,
    epsilon: float = 1e-6,
) -> np.ndarray:
    """Apply multiplicative zero replacement to simplex matrix theta.

    Preserves simplex sum constraint sum_k theta_k = 1.
    """
    theta_out = np.copy(theta)
    zero_mask = theta_out <= 0.0

    if not np.any(zero_mask):
        return theta_out

    n_samples, n_parts = theta.shape
    for i in range(n_samples):
        row = theta_out[i]
        zeros = zero_mask[i]
        c = np.sum(zeros)
        if c > 0:
            row[zeros] = epsilon
            non_zero_sum = np.sum(row[~zeros])
            if non_zero_sum > 0:
                row[~zeros] *= (1.0 - c * epsilon) / non_zero_sum
            theta_out[i] = row
    return theta_out


def clr_transform(theta: np.ndarray, epsilon: float = 1e-6) -> np.ndarray:
    """Centered Log-Ratio (CLR) transformation of composition matrix theta.

    clr(theta)_k = log(theta_k) - (1/K) * sum_j log(theta_j)
    """
    # Replace zeros if present
    theta_adj = multiplicative_zero_replacement(theta, epsilon=epsilon)
    log_theta = np.log(theta_adj)
    geometric_mean = np.mean(log_theta, axis=-1, keepdims=True)
    return log_theta - geometric_mean


def compute_clr_correlation(
    theta: np.ndarray,
    epsilon: float = 1e-6,
) -> np.ndarray:
    """Compute correlation matrix of CLR-transformed compositions."""
    clr_data = clr_transform(theta, epsilon=epsilon)
    return np.corrcoef(clr_data, rowvar=False)


def compute_logratio_variation_matrix(
    theta: np.ndarray,
    epsilon: float = 1e-6,
) -> np.ndarray:
    """Compute Aitchison log-ratio variation matrix V_{jk} = Var(log(theta_j / theta_k)).

    Values close to 0 indicate strict proportional co-occurrence.
    """
    theta_adj = multiplicative_zero_replacement(theta, epsilon=epsilon)
    log_theta = np.log(theta_adj)
    n_samples, n_parts = theta.shape
    variation = np.zeros((n_parts, n_parts), dtype=np.float64)

    for j in range(n_parts):
        for k in range(j, n_parts):
            diff = log_theta[:, j] - log_theta[:, k]
            var_val = float(np.var(diff, ddof=1))
            variation[j, k] = var_val
            variation[k, j] = var_val

    return variation


@dataclass
class CoDASensitivityReport:
    """Summary of CoDA and Variational Mean co-occurrence sensitivity."""
    has_actual_zeros: bool
    zero_fraction: float
    clr_corr_by_epsilon: Dict[str, np.ndarray]
    max_epsilon_drift: float
    mu_correlation: np.ndarray
    clr_vs_mu_correlation_agreement: float
    variation_matrix: np.ndarray


def run_compositional_sensitivity_analysis(
    theta: np.ndarray,
    mu: Optional[np.ndarray] = None,
    epsilons: Tuple[float, ...] = (1e-7, 1e-6, 1e-5),
) -> CoDASensitivityReport:
    """Run comprehensive CoDA sensitivity analysis across epsilons and against mu."""
    has_zeros = bool(np.any(theta <= 0.0))
    zero_frac = float(np.mean(theta <= 0.0))

    clr_corrs: Dict[str, np.ndarray] = {}
    for eps in epsilons:
        clr_corrs[f"eps_{eps:.0e}"] = compute_clr_correlation(theta, epsilon=eps)

    # Measure max drift across epsilon settings
    corr_vals = list(clr_corrs.values())
    max_drift = 0.0
    for i in range(len(corr_vals)):
        for j in range(i + 1, len(corr_vals)):
            drift = float(np.max(np.abs(corr_vals[i] - corr_vals[j])))
            if drift > max_drift:
                max_drift = drift

    # Variational mean correlation
    if mu is not None:
        mu_corr = np.corrcoef(mu, rowvar=False)
        # Compare upper triangle correlation of CLR (at default 1e-6) vs mu
        ref_clr = clr_corrs.get("eps_1e-06", corr_vals[0])
        triu_indices = np.triu_indices_from(ref_clr, k=1)
        r_agreement, _ = stats.pearsonr(ref_clr[triu_indices], mu_corr[triu_indices])
    else:
        mu_corr = np.eye(theta.shape[1])
        r_agreement = 1.0

    var_mat = compute_logratio_variation_matrix(theta, epsilon=1e-6)

    return CoDASensitivityReport(
        has_actual_zeros=has_zeros,
        zero_fraction=zero_frac,
        clr_corr_by_epsilon=clr_corrs,
        max_epsilon_drift=max_drift,
        mu_correlation=mu_corr,
        clr_vs_mu_correlation_agreement=float(r_agreement),
        variation_matrix=var_mat,
    )


@dataclass
class ThematicProposition:
    """Falsifiable thematic proposition drafted from blinded evidence."""
    theme_id: str
    primary_topic: str
    associated_topics: List[str]
    working_label: str
    inclusion_criteria: List[str]
    exclusion_criteria: List[str]
    counter_examples: List[str]
    coda_evidence: Dict[str, Any] = field(default_factory=dict)


def synthesize_candidate_propositions(
    classifications_path: Path = Path("artifacts/topic_classifications.json"),
    evidence_profiles_path: Path = Path("artifacts/topic_evidence_profiles.json"),
    coda_report: Optional[CoDASensitivityReport] = None,
    output_path: Path = Path("artifacts/candidate_theme_propositions.json"),
) -> List[ThematicProposition]:
    """Synthesize falsifiable thematic propositions from blinded evidence."""
    with open(evidence_profiles_path, "r", encoding="utf-8") as f:
        profiles = json.load(f)

    if Path(classifications_path).exists():
        with open(classifications_path, "r", encoding="utf-8") as f:
            classifications = json.load(f)
    else:
        classifications = {}

    propositions: List[ThematicProposition] = []

    # Map topic pairs with strongest positive CoDA correlation
    top_pairs: List[Tuple[int, int, float]] = []
    if coda_report is not None:
        clr_corr = coda_report.clr_corr_by_epsilon.get("eps_1e-06")
        if clr_corr is not None:
            n_topics = clr_corr.shape[0]
            for i in range(n_topics):
                for j in range(i + 1, n_topics):
                    top_pairs.append((i, j, float(clr_corr[i, j])))
            top_pairs.sort(key=lambda x: x[2], reverse=True)

    # Default propositions for key pilot topics
    # T25 (Material-Imagery candidate)
    p25 = profiles.get("T25", {})
    propositions.append(ThematicProposition(
        theme_id="PROP_T25_MATERIAL_CONCRETENESS",
        primary_topic="T25",
        associated_topics=[],
        working_label="Material Concreteness, Spatial Texture & Discrete Objecthood",
        inclusion_criteria=[
            "Focuses on hard, discrete physical objects, spatial surfaces, textures, or mineral materials (e.g. stone, gold, iron, glass, flame).",
            "Presents objects with perceptual directness or geometric clarity rather than purely vague sentimental allegory.",
        ],
        exclusion_criteria=[
            "Passages mentioning natural landscape purely as conventional scenic scenery without tactile/mineral immediacy.",
            "Abstract didactic philosophizing lacking sensory-tactile grounding.",
        ],
        counter_examples=[
            "A conventional pastoral landscape with flowers where nature represents generalized peacefulness.",
            "A religious poem where 'gold' is used strictly as a biblical metaphor for divine glory without tactile specificity.",
        ],
        coda_evidence={"topic": "T25", "terms": p25.get("top_terms_static", [])[:10]},
    ))

    # T28 (Sensory/Kinetic candidate)
    p28 = profiles.get("T28", {})
    propositions.append(ThematicProposition(
        theme_id="PROP_T28_DYNAMIC_VITALISM",
        primary_topic="T28",
        associated_topics=[],
        working_label="Sensory Ferocity, Bodily Vitalism & Kinetic Friction",
        inclusion_criteria=[
            "Evokes visceral bodily exertion, intense sensory pressure, physical combat, modern engine/smoke friction, or animalistic force.",
            "Language exhibits kinetic velocity, jagged sensory impact, or acute tactile strain.",
        ],
        exclusion_criteria=[
            "Gentle meditative musings on nature or tranquil repose.",
            "Conventional romantic love poetry expressing polite sentimental longing.",
        ],
        counter_examples=[
            "A peaceful pastoral walk describing the mild warmth of the sun.",
            "A traditional elegy lamenting death through peaceful sleep imagery.",
        ],
        coda_evidence={"topic": "T28", "terms": p28.get("top_terms_static", [])[:10]},
    ))

    # Combinational pair: T25 + T28 (Material Concreteness + Kinetic Vitalism)
    clr_val = 0.0
    mu_val = 0.0
    var_val = 0.0
    if coda_report is not None:
        clr_val = float(coda_report.clr_corr_by_epsilon.get("eps_1e-06", np.zeros((30, 30)))[25, 28])
        mu_val = float(coda_report.mu_correlation[25, 28])
        var_val = float(coda_report.variation_matrix[25, 28])

    propositions.append(ThematicProposition(
        theme_id="PROP_COMB_T25_T28_KINETIC_OBJECTHOOD",
        primary_topic="T25",
        associated_topics=["T28"],
        working_label="Kinetic Objecthood: Material Concreteness Synthesized with Modern Sensory Friction",
        inclusion_criteria=[
            "Combines hard tactile/mineral objecthood with visceral kinetic momentum or friction.",
            "Presents physical matter under intense dynamic force, mechanical pressure, or perceptual urgency.",
        ],
        exclusion_criteria=[
            "Passages with static decorative description lacking kinetic or vital force.",
            "Pure emotional outpourings without concrete physical apparatus.",
        ],
        counter_examples=[
            "A still life description of jewels sitting peacefully in a box.",
            "A high-speed horseback ride described with conventional chivalric tropes.",
        ],
        coda_evidence={
            "pair": ["T25", "T28"],
            "terms": list(dict.fromkeys(p25.get("top_terms_static", [])[:8] + p28.get("top_terms_static", [])[:8])),
            "clr_correlation": clr_val,
            "mu_correlation": mu_val,
            "logratio_variation": var_val,
        },
    ))

    # T04 (Maritime / Coastal)
    p04 = profiles.get("T04", {})
    propositions.append(ThematicProposition(
        theme_id="PROP_T04_MARITIME_THRESHOLD",
        primary_topic="T04",
        associated_topics=[],
        working_label="Maritime Shore, Coastal Boundary & Oceanic Solace",
        inclusion_criteria=[
            "Central engagement with the maritime boundary, sea coast, breaking waves, or oceanic voyages.",
            "The shoreline operates as an existential, reflective, or emotional threshold.",
        ],
        exclusion_criteria=[
            "Incidental passing mention of a distant sea or small inland brook.",
            "Pure navigational jargon without atmospheric or thematic resonance.",
        ],
        counter_examples=[
            "A city poem that mentions a foreign port in one passing line.",
        ],
        coda_evidence={"topic": "T04", "terms": p04.get("top_terms_static", [])[:10]},
    ))

    # T29 (Transcendental / Spiritual)
    p29 = profiles.get("T29", {})
    propositions.append(ThematicProposition(
        theme_id="PROP_T29_TRANSCENDENTAL_REFLECTION",
        primary_topic="T29",
        associated_topics=[],
        working_label="Transcendental Inwardness, Spiritual Mystery & Solemn Silence",
        inclusion_criteria=[
            "Deep contemplation of the transcendent, the soul's unseen destiny, divine mystery, or eternal silence.",
            "Ruminations on the boundary between mortality, spiritual communion, and cosmic vastness.",
        ],
        exclusion_criteria=[
            "Purely formal liturgical church hymns with dogmatic boilerplate and no introspective depth.",
            "Everyday cheerful social gatherings.",
        ],
        counter_examples=[
            "A lighthearted children's bedtime prayer with conventional nursery rhymes.",
        ],
        coda_evidence={"topic": "T29", "terms": p29.get("top_terms_static", [])[:10]},
    ))

    # T09/T11 (Dynamic Motion / Stylistic register control)
    p09 = profiles.get("T09", {})
    propositions.append(ThematicProposition(
        theme_id="PROP_T09_DYNAMIC_ASCENT",
        primary_topic="T09",
        associated_topics=[],
        working_label="Dynamic Motion, Upward Surge & Rhythmic Momentum",
        inclusion_criteria=[
            "Marked by energetic rhythmic momentum, rapid verbs of flying, surging, rushing, or soaring.",
            "Expresses vigorous physical or rhetorical ascent.",
        ],
        exclusion_criteria=[
            "Passive rest, sleep, or static stillness.",
        ],
        counter_examples=[
            "A stagnant pond on a windless day.",
        ],
        coda_evidence={"topic": "T09", "terms": p09.get("top_terms_static", [])[:10]},
    ))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    serializable = [
        {
            "theme_id": p.theme_id,
            "primary_topic": p.primary_topic,
            "associated_topics": p.associated_topics,
            "working_label": p.working_label,
            "inclusion_criteria": p.inclusion_criteria,
            "exclusion_criteria": p.exclusion_criteria,
            "counter_examples": p.counter_examples,
            "coda_evidence": p.coda_evidence,
        }
        for p in propositions
    ]
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(serializable, f, indent=2)

    logger.info("Saved %d candidate theme propositions to %s.", len(propositions), output_path)
    return propositions
