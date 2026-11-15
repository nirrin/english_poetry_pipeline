"""Two-tier poetry research pipeline; heavy model dependencies load on demand."""
from importlib import import_module

_EXPORTS = {
    "PipelineConfig": "config", "TopicDiscoveryEngine": "discovery",
    "DiscoveryResult": "discovery", "HierarchicalTopicAgglomerator": "hierarchy",
    "TwoTierTaxonomy": "hierarchy", "DiagnosticReflectionEngine": "reflection",
    "ReflectionAuditReport": "reflection", "InductiveTopicSynthesizer": "synthesis",
    "TwoTierReflectivePipeline": "pipeline",
}
__all__ = list(_EXPORTS)

def __getattr__(name):
    if name not in _EXPORTS:
        raise AttributeError(name)
    return getattr(import_module(f"src.{_EXPORTS[name]}"), name)
