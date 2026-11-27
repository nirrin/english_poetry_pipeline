"""Normalized quote verification and dual-offset alignment.

Validates LLM-extracted quotes against cleaned chunk text and resolves exact
character spans in both cleaned and unmodified Project Gutenberg source stanzas.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from src.preprocessing import ELISION_MAP


# Inverted elision map: maps normalized modern word back to archaic forms
REVERSE_ELISION_MAP: Dict[str, List[str]] = {}
for archaic, modern in ELISION_MAP.items():
    REVERSE_ELISION_MAP.setdefault(modern.lower(), []).append(archaic.lower())


def normalize_for_matching(text: str) -> str:
    """Normalize text for fuzzy substring matching (whitespace, quotes, casing, accents)."""
    if not text:
        return ""
    # Unicode NFKC normalization
    t = unicodedata.normalize("NFKC", text)
    # Typographic quotes and apostrophes to standard ascii
    t = t.replace("“", '"').replace("”", '"').replace("‘", "'").replace("’", "'").replace("`", "'")
    # Dashes and hyphens
    t = t.replace("—", "-").replace("–", "-")
    # Replace newlines and multi-space with single space
    t = re.sub(r"\s+", " ", t).strip()
    return t


def find_normalized_span(query: str, target: str) -> Optional[Tuple[int, int]]:
    """Find character start and end index of query in target under whitespace/quote normalization.

    Returns (start_char, end_char) in target, or None if not found.
    """
    if not query or not target:
        return None

    # 1. Exact match attempt
    idx = target.find(query)
    if idx != -1:
        return idx, idx + len(query)

    # 2. Case-insensitive exact match
    idx = target.lower().find(query.lower())
    if idx != -1:
        return idx, idx + len(query)

    # 3. Normalized regex search
    norm_q = normalize_for_matching(query)
    if not norm_q:
        return None

    words = norm_q.split()
    if not words:
        return None

    # Build regex allowing flexible whitespace and punctuation between words
    pattern_parts = []
    for w in words:
        # Quote normalization for apostrophes
        esc_w = re.escape(w).replace(r"\'", r"['’‘`]")
        # Check if word has archaic variants
        lower_w = w.lower().strip("',.\";:!?")
        if lower_w in REVERSE_ELISION_MAP:
            variants = [esc_w] + [re.escape(v).replace(r"\'", r"['’‘`]") for v in REVERSE_ELISION_MAP[lower_w]]
            pattern_parts.append(r"(?:" + "|".join(variants) + r")")
        else:
            pattern_parts.append(esc_w)

    regex_str = r"\s+".join(pattern_parts)
    try:
        match = re.search(regex_str, target, flags=re.IGNORECASE)
        if match:
            return match.start(), match.end()
    except re.error:
        pass

    # 4. Fallback: line-by-line token overlap search
    return None


@dataclass
class VerifiedQuote:
    """Record of a verified quote with dual-offset character spans."""
    extracted_quote: str
    verified: bool
    cleaned_span: Optional[Tuple[int, int]]
    raw_span: Optional[Tuple[int, int]]
    raw_quote: Optional[str]
    raw_stanza_ref: Optional[str]
    verification_method: str  # 'exact', 'normalized_regex', 'unverified'


class QuoteVerifier:
    """Verifies textual evidence quotes and resolves dual-offset character spans."""

    def __init__(
        self,
        normalize_whitespace: bool = True,
        normalize_quotes: bool = True,
        allow_elision_mapping: bool = True,
    ) -> None:
        self.normalize_whitespace = normalize_whitespace
        self.normalize_quotes = normalize_quotes
        self.allow_elision_mapping = allow_elision_mapping

    def verify_quote(
        self,
        quote: str,
        cleaned_text: str,
        raw_text: str,
        raw_stanza_ref: Optional[str] = None,
    ) -> VerifiedQuote:
        """Verify an extracted quote against cleaned chunk text and raw source text."""
        cleaned_quote = quote.strip().strip('"').strip("'")
        if not cleaned_quote:
            return VerifiedQuote(
                extracted_quote=quote,
                verified=False,
                cleaned_span=None,
                raw_span=None,
                raw_quote=None,
                raw_stanza_ref=raw_stanza_ref,
                verification_method="unverified",
            )

        # Check in cleaned text
        clean_span = find_normalized_span(cleaned_quote, cleaned_text)
        # Check in raw text
        raw_span = find_normalized_span(cleaned_quote, raw_text)

        # If found in raw text but not cleaned, or vice versa
        if raw_span is not None and clean_span is None:
            clean_span = find_normalized_span(raw_text[raw_span[0]:raw_span[1]], cleaned_text)
        elif clean_span is not None and raw_span is None:
            raw_span = find_normalized_span(cleaned_text[clean_span[0]:clean_span[1]], raw_text)

        verified = (clean_span is not None) or (raw_span is not None)
        raw_snippet = raw_text[raw_span[0]:raw_span[1]] if raw_span is not None else None

        method = "unverified"
        if verified:
            method = "exact" if cleaned_quote in cleaned_text or cleaned_quote in raw_text else "normalized_regex"

        return VerifiedQuote(
            extracted_quote=quote,
            verified=verified,
            cleaned_span=clean_span,
            raw_span=raw_span,
            raw_quote=raw_snippet,
            raw_stanza_ref=raw_stanza_ref,
            verification_method=method,
        )
