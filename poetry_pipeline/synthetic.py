"""Adversarial Synthetic Unit Testing Generator.

Generates pastiche historical poems (1800–1920) strictly constrained to the taxonomy,
strictly forbidding literal taxonomy keywords, with figurative displacement (metaphor,
allegory), along with ambiguous edge cases.
"""

from __future__ import annotations
import json
import os
import re
from typing import Any, Dict, List, Optional, Sequence


DEFAULT_TAXONOMY = [
    "mortality_decay",
    "love_romantic",
    "devotion_religious",
    "nature_sublime",
    "social_alienation",
    "youth_innocence",
]

# Words forbidden from appearing literally in the poems to test figurative displacement
FORBIDDEN_KEYWORDS = [
    "mortality", "decay", "mortal",
    "love", "romantic", "romance", "lover",
    "devotion", "religious", "religion", "devout", "pious", "piety",
    "nature", "sublime", "sublimity",
    "alienation", "alienated", "alien", "society", "social",
    "youth", "innocence", "innocent",
]


class AdversarialSyntheticGenerator:
    """Generates synthetic historical poems to validate NLI figurative resolution."""

    def __init__(
        self,
        taxonomy: Optional[Sequence[str]] = None,
        provider: str = "ollama",
        model: str = "llama3",
    ):
        self.taxonomy = list(taxonomy or DEFAULT_TAXONOMY)
        self.provider = provider
        self.model = model

        if self.provider == "ollama":
            import ollama
            self.client = ollama
        else:
            from openai import OpenAI
            self.client = OpenAI(
                api_key=os.environ.get("OPENAI_API_KEY", "ollama"),
                base_url=os.environ.get("OPENAI_BASE_URL", "http://localhost:11434/v1"),
            )

    def _generate_chunk(
        self,
        count: int,
        start_id: int,
        target_ambiguous: int,
        style: str,
    ) -> List[Dict[str, Any]]:
        """Generate a small chunk of poems to avoid context truncation."""
        prompt = f"""You are a master pastiche poet mimicking 1800–1920 English literature.
Generate a JSON array of exactly {count} poems in the {style} style.

Taxonomy: {self.taxonomy}

CRITICAL RULES:
1. For each poem, choose exactly one primary theme and one distinct secondary theme from the taxonomy.
2. ABSOLUTELY FORBIDDEN: Do NOT use the words 'mortal', 'mortality', 'decay', 'love', 'lover', 'romantic', 'devotion', 'religious', 'nature', 'sublime', 'alienation', 'alien', 'youth', 'innocence' in any poem.
   Express all themes purely through figurative displacement (e.g. metaphors of autumn frost, withering petals, church bells, mountain crags, crowded solitary streets, spring blossoms).
3. Flag exactly {target_ambiguous} of these {count} poems as "is_ambiguous_edge_case": true (blending two themes subtly so boundary discernment is challenging). The rest must be false.
4. Each poem should be a concise pastiche (4 to 8 lines).

Output strictly a JSON array matching this format:
[
  {{
    "id": "syn_{start_id:03d}",
    "text": "First line of verse\\nSecond line of verse\\nThird line of verse\\nFourth line of verse",
    "primary_ground_truth": "mortality_decay",
    "secondary_ground_truth": "nature_sublime",
    "is_ambiguous_edge_case": false
  }}
]"""

        content = ""
        if self.provider == "ollama":
            res = self.client.chat(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                options={"temperature": 0.7},
            )
            content = res["message"]["content"]
        else:
            res = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
            )
            content = res.choices[0].message.content or ""

        # Parse array with strict=False to tolerate unescaped newlines in LLM output
        match = re.search(r"\[\s*\{.*\}\s*\]", content, re.DOTALL)
        if match:
            try:
                items = json.loads(match.group(0), strict=False)
                if isinstance(items, list):
                    return items
            except Exception:
                pass

        # Try individual object matching with strict=False
        objects = []
        for obj_match in re.finditer(r"\{[^{}]*\}", content):
            try:
                parsed = json.loads(obj_match.group(0), strict=False)
                if "text" in parsed and "primary_ground_truth" in parsed:
                    objects.append(parsed)
            except Exception:
                continue
        return objects

    def generate_corpus(
        self,
        total_poems: int = 50,
        ambiguous_ratio: float = 0.20,
        chunk_size: int = 2,
    ) -> List[Dict[str, Any]]:
        """Generate the full synthetic adversarial evaluation corpus."""
        styles = [
            "High Romantic (Wordsworth/Keats/Shelley)",
            "Victorian (Tennyson/Browning/Rossetti)",
            "Early Modernist (Yeats/Hardy/Eliot)",
        ]
        all_poems: List[Dict[str, Any]] = []
        current_id = 1
        total_ambiguous_needed = int(round(total_poems * ambiguous_ratio))
        ambiguous_generated = 0

        print(f"Generating {total_poems} adversarial synthetic poems ({total_ambiguous_needed} ambiguous edge cases)...", flush=True)

        while len(all_poems) < total_poems:
            remaining = total_poems - len(all_poems)
            this_chunk_size = min(chunk_size, remaining)
            style = styles[(len(all_poems) // chunk_size) % len(styles)]

            # Allocate ambiguous cases
            needed_amb = total_ambiguous_needed - ambiguous_generated
            this_amb = 1 if needed_amb > 0 and (len(all_poems) % 4 == 0 or remaining <= needed_amb) else 0

            items = self._generate_chunk(
                count=this_chunk_size,
                start_id=current_id,
                target_ambiguous=this_amb,
                style=style,
            )

            for item in items:
                p_gt = item.get("primary_ground_truth", "")
                s_gt = item.get("secondary_ground_truth", "")
                if p_gt not in self.taxonomy:
                    p_gt = self._match_closest(p_gt)
                if s_gt not in self.taxonomy or s_gt == p_gt:
                    s_gt = [t for t in self.taxonomy if t != p_gt][0]

                text = item.get("text", "").strip()
                if not text or len(text.split()) < 10:
                    continue

                is_amb = bool(item.get("is_ambiguous_edge_case", False))
                if is_amb and ambiguous_generated < total_ambiguous_needed:
                    ambiguous_generated += 1
                elif is_amb and ambiguous_generated >= total_ambiguous_needed:
                    is_amb = False

                poem_record = {
                    "id": f"syn_{current_id:03d}",
                    "text": text,
                    "primary_ground_truth": p_gt,
                    "secondary_ground_truth": s_gt,
                    "is_ambiguous_edge_case": is_amb,
                    "style": style,
                    "literal_keyword_violations": self.check_keyword_violations(text),
                }
                all_poems.append(poem_record)
                current_id += 1
                print(f"  Generated poem {len(all_poems)}/{total_poems} [ambiguous: {is_amb}, primary: {p_gt}]", flush=True)

                if len(all_poems) >= total_poems:
                    break

            # Save incremental progress
            try:
                os.makedirs("data/synthetic", exist_ok=True)
                with open("data/synthetic/synthetic_ground_truth.json", "w") as f_inc:
                    json.dump(all_poems, f_inc, indent=2)
            except Exception:
                pass

        return all_poems

    def _match_closest(self, val: str) -> str:
        val_lower = val.lower().replace(" ", "_")
        for t in self.taxonomy:
            if t in val_lower or val_lower in t:
                return t
        return self.taxonomy[0]

    @staticmethod
    def check_keyword_violations(text: str) -> List[str]:
        """Detect any inadvertent leaks of literal forbidden taxonomy words."""
        found = []
        text_lower = text.lower()
        for kw in FORBIDDEN_KEYWORDS:
            if re.search(r"\b" + re.escape(kw) + r"\b", text_lower):
                found.append(kw)
        return found
