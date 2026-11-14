"""Two-Tier Hierarchical Topic Discovery with Reflective Improvement (Alternative A).

A data-driven, inductive pipeline for uncovering major poetic topics and temporal trends
across the 1798-1929 Project Gutenberg English Poetry corpus without prior assumptions.
"""

from src.config import PipelineConfig
from src.discovery import TopicDiscoveryEngine, DiscoveryResult
from src.hierarchy import HierarchicalTopicAgglomerator, TwoTierTaxonomy
from src.reflection import DiagnosticReflectionEngine, ReflectionAuditReport
from src.synthesis import InductiveTopicSynthesizer
from src.pipeline import TwoTierReflectivePipeline

__all__ = [
    "PipelineConfig",
    "TopicDiscoveryEngine",
    "DiscoveryResult",
    "HierarchicalTopicAgglomerator",
    "TwoTierTaxonomy",
    "DiagnosticReflectionEngine",
    "ReflectionAuditReport",
    "InductiveTopicSynthesizer",
    "TwoTierReflectivePipeline",
]
