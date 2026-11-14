"""Multi-Label Zero-Shot NLI Classification for Poetry Themes.

Provides independent Sigmoid probabilities across candidate taxonomy labels using
DeBERTa-v3 without normalizing across classes (removing Shannon entropy bias).
"""

from __future__ import annotations
import os
from typing import Any, Dict, List, Optional, Sequence, Union
import torch
from transformers import pipeline


class MultiLabelNLIClassifier:
    """Wrapper around HuggingFace zero-shot classification with independent multi-label scoring."""

    DEFAULT_MODEL = "MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli"
    DEFAULT_HYPOTHESIS = "This poem centrally concerns the theme of {}."

    def __init__(
        self,
        model_name: Optional[str] = None,
        device: Optional[int] = None,
        hypothesis_template: Optional[str] = None,
        torch_dtype: Optional[torch.dtype] = None,
    ):
        self.model_name = model_name or self.DEFAULT_MODEL
        self.hypothesis_template = hypothesis_template or self.DEFAULT_HYPOTHESIS

        if device is None:
            self.device = 0 if torch.cuda.is_available() else -1
        else:
            self.device = device

        pipe_kwargs: Dict[str, Any] = {
            "task": "zero-shot-classification",
            "model": self.model_name,
            "device": self.device,
        }
        if torch_dtype is not None:
            pipe_kwargs["torch_dtype"] = torch_dtype
        elif torch.cuda.is_available() and self.device >= 0:
            pipe_kwargs["torch_dtype"] = torch.float16

        self.pipeline = pipeline(**pipe_kwargs)

    @staticmethod
    def format_label_for_hypothesis(label: str) -> str:
        """Convert identifier like 'mortality_decay' to natural phrase 'mortality and decay'."""
        if "_" in label:
            parts = label.split("_")
            return " and ".join(p.strip() for p in parts if p.strip())
        return label

    def predict_one(
        self,
        text: str,
        candidate_labels: Sequence[str],
        natural_phrasing: bool = True,
        max_length: int = 512,
    ) -> Dict[str, Any]:
        """Classify a single poem against candidate labels with independent Sigmoid scores.

        Args:
            text: Poem text.
            candidate_labels: List of taxonomy labels (e.g. ['mortality_decay', 'love_romantic']).
            natural_phrasing: If True, formats labels for the hypothesis template and maps back.
            max_length: Maximum token length to avoid OOM on relative attention.

        Returns:
            Dict matching zero-shot pipeline format:
                {'sequence': text, 'labels': [canonical_labels_sorted], 'scores': [sigmoid_scores_sorted]}
        """
        # Truncate text to avoid massive token expansion
        clean_text = str(text).strip()[:2000]

        raw_to_canonical: Dict[str, str] = {}
        if natural_phrasing:
            formatted_labels: List[str] = []
            for lab in candidate_labels:
                fmt = self.format_label_for_hypothesis(lab)
                formatted_labels.append(fmt)
                raw_to_canonical[fmt] = lab
            inference_labels = formatted_labels
        else:
            inference_labels = list(candidate_labels)
            raw_to_canonical = {lab: lab for lab in candidate_labels}

        res = self.pipeline(
            clean_text,
            candidate_labels=inference_labels,
            hypothesis_template=self.hypothesis_template,
            multi_label=True,  # Crucial: independent Sigmoid outputs
            truncation=True,
            max_length=max_length,
        )

        # Map back to original candidate label names while preserving descending score order
        mapped_labels = [raw_to_canonical.get(lab, lab) for lab in res["labels"]]
        return {
            "sequence": clean_text,
            "labels": mapped_labels,
            "scores": [float(s) for s in res["scores"]],
        }

    def predict_batch(
        self,
        texts: Sequence[str],
        candidate_labels: Sequence[str],
        batch_size: int = 2,
        natural_phrasing: bool = True,
        max_length: int = 512,
    ) -> List[Dict[str, Any]]:
        """Classify multiple poems with memory-safe batching."""
        clean_texts = [str(t).strip()[:2000] for t in texts]

        raw_to_canonical: Dict[str, str] = {}
        if natural_phrasing:
            formatted_labels: List[str] = []
            for lab in candidate_labels:
                fmt = self.format_label_for_hypothesis(lab)
                formatted_labels.append(fmt)
                raw_to_canonical[fmt] = lab
            inference_labels = formatted_labels
        else:
            inference_labels = list(candidate_labels)
            raw_to_canonical = {lab: lab for lab in candidate_labels}

        outputs = self.pipeline(
            clean_texts,
            candidate_labels=inference_labels,
            hypothesis_template=self.hypothesis_template,
            multi_label=True,
            batch_size=batch_size,
            truncation=True,
            max_length=max_length,
        )

        results: List[Dict[str, Any]] = []
        for res in outputs:
            mapped_labels = [raw_to_canonical.get(lab, lab) for lab in res["labels"]]
            results.append({
                "sequence": res["sequence"],
                "labels": mapped_labels,
                "scores": [float(s) for s in res["scores"]],
            })
        return results
