"""LLM Arbiter for Boundary-Proximity and OOD Adjudication.

When the uncertainty gate routes ambiguous or OOD poems, the LLM Arbiter inspects
the poem alongside NLI boundary signals to determine primary and secondary themes.
Supports local Ollama (Llama 3) and remote OpenAI-compatible endpoints.
"""

from __future__ import annotations
import json
import os
import re
from typing import Any, Dict, List, Optional, Sequence


class LLMArbiter:
    """Literary scholar LLM Arbiter for resolving ambiguous or borderline poems."""

    DEFAULT_SYSTEM_PROMPT = """You are an expert literary scholar of English poetry (1798–1930).
Your task is to adjudicate the thematic content of a poem where an automated classifier detected borderline ambiguity or out-of-distribution themes.

Analyze the poem's imagery, diction, and figurative displacement (metaphor, allegory).
Select the best-matching Primary Theme and an optional Secondary Theme strictly from the provided candidate taxonomy.
If the poem truly matches none of the themes, assign "OOD_UNKNOWN".

Output ONLY valid JSON matching this schema:
{
  "primary_theme": "<label from candidate taxonomy or OOD_UNKNOWN>",
  "secondary_theme": "<label from candidate taxonomy or null>",
  "rationale": "<1-2 concise sentences explaining the literary justification>"
}"""

    def __init__(
        self,
        provider: str = "ollama",
        model: str = "llama3",
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
    ):
        self.provider = provider.lower()
        self.model = model

        if self.provider == "ollama":
            import ollama
            self.client = ollama
        elif self.provider in ("openai", "remote"):
            from openai import OpenAI
            self.client = OpenAI(
                api_key=api_key or os.environ.get("OPENAI_API_KEY", "ollama"),
                base_url=base_url or os.environ.get("OPENAI_BASE_URL", "http://localhost:11434/v1"),
            )
        else:
            raise ValueError(f"Unsupported provider: {provider}")

    def adjudicate(
        self,
        poem_text: str,
        candidate_labels: Sequence[str],
        nli_context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Adjudicate ambiguous poem with LLM.

        Args:
            poem_text: Text of the poem.
            candidate_labels: Allowed taxonomy labels.
            nli_context: Optional gating information (reason, top scores, etc.).

        Returns:
            Dict with primary_theme, secondary_theme, rationale.
        """
        user_prompt = f"Candidate Taxonomy:\n{list(candidate_labels)}\n\n"
        if nli_context:
            user_prompt += (
                f"Classification Context:\n"
                f"- Gating Reason: {nli_context.get('reason')}\n"
                f"- NLI Top Candidate: {nli_context.get('predicted_primary')}\n"
                f"- NLI Runner-up: {nli_context.get('predicted_secondary')}\n\n"
            )
        user_prompt += f"Poem Text:\n\"\"\"\n{poem_text.strip()[:2000]}\n\"\"\"\n"

        content = ""
        try:
            if self.provider == "ollama":
                res = self.client.chat(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": self.DEFAULT_SYSTEM_PROMPT},
                        {"role": "user", "content": user_prompt},
                    ],
                    options={"temperature": 0.1},
                )
                content = res["message"]["content"]
            else:
                res = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": self.DEFAULT_SYSTEM_PROMPT},
                        {"role": "user", "content": user_prompt},
                    ],
                    temperature=0.1,
                    response_format={"type": "json_object"},
                )
                content = res.choices[0].message.content or ""
        except Exception as e:
            # Fallback if inference fails
            fallback_primary = nli_context.get("predicted_primary") if nli_context else candidate_labels[0]
            fallback_secondary = nli_context.get("predicted_secondary") if nli_context else None
            return {
                "primary_theme": fallback_primary,
                "secondary_theme": fallback_secondary,
                "rationale": f"LLM Arbiter invocation failed ({e}); reverted to NLI top prediction.",
                "adjudicated_by": "fallback",
            }

        parsed = self._parse_json_response(content, candidate_labels)
        parsed["adjudicated_by"] = "llm_arbiter"
        return parsed

    def _parse_json_response(self, text: str, candidate_labels: Sequence[str]) -> Dict[str, Any]:
        """Extract and validate JSON from model response."""
        json_match = re.search(r"\{.*\}", text, re.DOTALL)
        if json_match:
            try:
                data = json.loads(json_match.group(0))
                p = data.get("primary_theme")
                s = data.get("secondary_theme")
                r = data.get("rationale", "")

                # Normalize to allowed labels if close
                allowed = set(candidate_labels)
                allowed.add("OOD_UNKNOWN")

                if p not in allowed:
                    # Find closest match if minor formatting variance
                    for cand in candidate_labels:
                        if cand.lower() in str(p).lower():
                            p = cand
                            break

                if s and s not in allowed:
                    for cand in candidate_labels:
                        if cand.lower() in str(s).lower():
                            s = cand
                            break

                return {
                    "primary_theme": p if p in allowed else (candidate_labels[0] if candidate_labels else "OOD_UNKNOWN"),
                    "secondary_theme": s if (s in allowed and s != p) else None,
                    "rationale": str(r).strip(),
                }
            except json.JSONDecodeError:
                pass

        # Regex fallback for key fields
        primary_search = re.search(r'"primary_theme":\s*"([^"]+)"', text)
        secondary_search = re.search(r'"secondary_theme":\s*"([^"]+)"', text)
        p_val = primary_search.group(1) if primary_search else candidate_labels[0]
        s_val = secondary_search.group(1) if secondary_search else None

        return {
            "primary_theme": p_val if p_val in candidate_labels else candidate_labels[0],
            "secondary_theme": s_val if s_val in candidate_labels else None,
            "rationale": "Extracted via regex fallback.",
        }
