"""Deterministic Unicode tokenizer, exact code-point half-open offsets, line/stanza mapping, and UTF-16 helper."""
from __future__ import annotations

import bisect
import re
from dataclasses import dataclass

# Matches Unicode word tokens with optional internal straight/curly apostrophe (no underscore)
TOKEN_RE = re.compile(r"[^\W_]+(?:['’][^\W_]+)*", re.UNICODE)
# Authorized intra-phrase separators: spaces/tabs, optional hyphen/dash, or a single line break (never blank line or punctuation)
SEP_RE = re.compile(r"(?:[ \t]+|[ \t]*[-‐‑][ \t]*|[ \t]*\r?\n[ \t]*)")
# Strict same-line separator (no newline)
SEP_SAME_LINE_RE = re.compile(r"(?:[ \t]+|[ \t]*[-‐‑][ \t]*)")


def normalize_key(token_surface: str) -> str:
    """Controlled lookup key normalization ONLY; never used for source offsets."""
    return token_surface.replace("’", "'").replace("‘", "'").casefold()


@dataclass(frozen=True, slots=True)
class TokenSpan:
    idx: int
    key: str
    start: int  # Unicode code-point inclusive start
    end: int    # Unicode code-point exclusive end
    line_id: int
    stanza_id: int


@dataclass(frozen=True, slots=True)
class TextStructure:
    line_starts: tuple[int, ...]
    line_ends: tuple[int, ...]
    line_stanza_ids: tuple[int, ...]


def compute_line_stanza_structure(body: str) -> TextStructure:
    """Compute 1-indexed line and stanza boundaries on immutable poem body (preserving CRLF/LF)."""
    line_starts: list[int] = []
    line_ends: list[int] = []
    line_stanzas: list[int] = []

    stanza_id = 1
    in_stanza = False
    pos = 0
    for raw_line in body.splitlines(keepends=True):
        l_start = pos
        l_content = raw_line.rstrip("\r\n")
        l_end = pos + len(l_content)
        if l_content.strip() == "":
            if in_stanza:
                stanza_id += 1
                in_stanza = False
            # Blank line gets stanza_id 0 (separator)
            line_starts.append(l_start)
            line_ends.append(l_end)
            line_stanzas.append(0)
        else:
            in_stanza = True
            line_starts.append(l_start)
            line_ends.append(l_end)
            line_stanzas.append(stanza_id)
        pos += len(raw_line)

    if not line_starts and body == "":
        return TextStructure((), (), ())
    return TextStructure(tuple(line_starts), tuple(line_ends), tuple(line_stanzas))


def span_to_line_stanza_ids(start: int, end: int, struct: TextStructure) -> tuple[list[int], list[int]]:
    """Map exact half-open [start, end) span to 1-indexed line IDs and stanza IDs (end-exclusive)."""
    if not struct.line_starts or end <= start:
        return [], []
    # Find first line whose start <= start
    first_idx = max(0, bisect.bisect_right(struct.line_starts, start) - 1)
    # Find last line whose start < end (end-exclusive avoids counting next line when hit ends at boundary)
    last_idx = max(first_idx, bisect.bisect_left(struct.line_starts, end) - 1)
    lines: list[int] = []
    stanzas: list[int] = []
    seen_st: set[int] = set()
    for i in range(first_idx, min(last_idx + 1, len(struct.line_starts))):
        lines.append(i + 1)
        st = struct.line_stanza_ids[i]
        if st > 0 and st not in seen_st:
            seen_st.add(st)
            stanzas.append(st)
    return lines, stanzas


def tokenize_with_structure(body: str) -> tuple[list[TokenSpan], TextStructure]:
    struct = compute_line_stanza_structure(body)
    spans: list[TokenSpan] = []
    line_starts = struct.line_starts
    line_stanzas = struct.line_stanza_ids
    n_lines = len(line_starts)

    for idx, m in enumerate(TOKEN_RE.finditer(body)):
        s, e = m.start(), m.end()
        if n_lines > 0:
            li = max(0, bisect.bisect_right(line_starts, s) - 1)
            line_id = li + 1
            stanza_id = line_stanzas[li] if line_stanzas[li] > 0 else 1
        else:
            line_id = 1
            stanza_id = 1
        spans.append(TokenSpan(idx=idx, key=normalize_key(m.group(0)), start=s, end=e, line_id=line_id, stanza_id=stanza_id))
    return spans, struct


def codepoint_to_utf16_offset(text: str, cp_offset: int) -> int:
    """Exact tested conversion from Python Unicode code-point index to UTF-16 code-unit index for UI."""
    if cp_offset < 0 or cp_offset > len(text):
        raise ValueError(f"cp_offset={cp_offset} out of bounds for length {len(text)}")
    return len(text[:cp_offset].encode("utf-16-le")) // 2
