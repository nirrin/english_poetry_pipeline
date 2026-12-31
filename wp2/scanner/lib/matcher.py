"""Deterministic CPU avian candidate matcher: single-token hash, phrase trie, context engine, and overlap grouping."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from .tokenizer import (
    SEP_RE,
    SEP_SAME_LINE_RE,
    TextStructure,
    TokenSpan,
    normalize_key,
    span_to_line_stanza_ids,
    tokenize_with_structure,
)


@dataclass(frozen=True, slots=True)
class CompiledRule:
    rule_id: str
    variant_id: str
    sense_id: str
    surface_form: str
    token_keys: tuple[str, ...]
    match_policy: str        # standalone_strong | standalone_weak | context_required | phrase_only
    strength: str            # clear | weak
    association_class: str   # A | B | C | D | E
    domains: tuple[str, ...]
    context_rule_id: str
    case_policy: str         # insensitive | lowercase_only | exact
    phrase_boundary_policy: str  # standard_line_wrap | same_line_only


@dataclass
class _TrieNode:
    children: dict[str, "_TrieNode"] = field(default_factory=dict)
    rules: list[CompiledRule] = field(default_factory=list)


class AvianScanner:
    """Fast O(tokens * max_phrase_len) deterministic CPU scanner with exact source offsets and context evaluation."""

    def __init__(
        self,
        rules: list[CompiledRule],
        context_policies: dict[str, dict[str, Any]],
        scanner_version: str,
        lexicon_version: str,
        specialist_regexes: list[tuple[CompiledRule, re.Pattern]] | None = None,
    ) -> None:
        self.scanner_version = scanner_version
        self.lexicon_version = lexicon_version
        self.context_policies = context_policies
        self.single_index: dict[str, list[CompiledRule]] = {}
        self.trie_root = _TrieNode()
        self.max_phrase_len = 1
        self.specialist_regexes = specialist_regexes or []
        self.n_active_rules = len(rules)

        for rule in rules:
            if not rule.token_keys:
                continue
            if len(rule.token_keys) == 1:
                self.single_index.setdefault(rule.token_keys[0], []).append(rule)
            else:
                self.max_phrase_len = max(self.max_phrase_len, len(rule.token_keys))
                node = self.trie_root
                for k in rule.token_keys:
                    node = node.children.setdefault(k, _TrieNode())
                node.rules.append(rule)

        # Precompute context policy lowercase sets
        self._ctx_compiled: dict[str, dict[str, Any]] = {}
        for cid, pol in context_policies.items():
            self._ctx_compiled[cid] = {
                "window_unit": pol.get("window_unit", "tokens"),
                "distance": int(pol.get("distance", 12)),
                "require_any_domain": set(pol.get("require_any_domain", [])),
                "require_support_strength": set(pol.get("require_support_strength", ["clear", "weak_non_generic"])),
                "require_any_cue_words": {normalize_key(w) for w in pol.get("require_any_cue_words", [])},
                "exclude_nearby_terms": {normalize_key(w) for w in pol.get("exclude_nearby_terms", [])},
            }

    @classmethod
    def from_bundle(cls, bundle: dict[str, Any]) -> "AvianScanner":
        rules = []
        for r in bundle["rules"]:
            if not r.get("active", True):
                continue
            if r["match_policy"] == "manual_only":
                continue
            rules.append(
                CompiledRule(
                    rule_id=str(r["rule_id"]),
                    variant_id=str(r["variant_id"]),
                    sense_id=str(r["sense_id"]),
                    surface_form=str(r["surface_form"]),
                    token_keys=tuple(r["token_keys"]),
                    match_policy=str(r["match_policy"]),
                    strength=str(r["strength"]),
                    association_class=str(r["association_class"]),
                    domains=tuple(r["domains"]),
                    context_rule_id=str(r.get("context_rule_id") or ""),
                    case_policy=str(r.get("case_policy") or "insensitive"),
                    phrase_boundary_policy=str(r.get("phrase_boundary_policy") or "standard_line_wrap"),
                )
            )
        return cls(
            rules=rules,
            context_policies=bundle.get("context_policies", {}),
            scanner_version=bundle["scanner_version"],
            lexicon_version=bundle["lexicon_version"],
        )

    def _case_ok(self, rule: CompiledRule, surface: str) -> bool:
        if rule.case_policy == "insensitive":
            return True
        if rule.case_policy == "lowercase_only":
            return surface == surface.lower()
        if rule.case_policy == "exact":
            return surface == rule.surface_form
        return True

    def _find_raw_hits(self, body: str, tokens: list[TokenSpan]) -> list[dict[str, Any]]:
        raw: list[dict[str, Any]] = []
        n_tok = len(tokens)
        trie_children = self.trie_root.children
        single_index = self.single_index

        for i in range(n_tok):
            t0 = tokens[i]
            k0 = t0.key

            # 1. Single-token lookup
            s_rules = single_index.get(k0)
            if s_rules:
                surf = body[t0.start : t0.end]
                for rule in s_rules:
                    if not self._case_ok(rule, surf):
                        continue
                    raw.append(
                        {
                            "rule": rule,
                            "tok_start": i,
                            "tok_end": i + 1,
                            "start": t0.start,
                            "end": t0.end,
                            "exact_text": surf,
                            "stanza_id": t0.stanza_id,
                        }
                    )

            # 2. Multi-token phrase trie with authorized separator checks
            node = trie_children.get(k0)
            if node is not None:
                j = i + 1
                while j < n_tok and node is not None:
                    prev_t = tokens[j - 1]
                    cur_t = tokens[j]
                    sep_text = body[prev_t.end : cur_t.start]
                    if SEP_RE.fullmatch(sep_text) is None:
                        break
                    node = node.children.get(cur_t.key)
                    if node is None:
                        break
                    if node.rules:
                        span_start = t0.start
                        span_end = cur_t.end
                        surf = body[span_start:span_end]
                        same_line = (t0.line_id == cur_t.line_id)
                        for rule in node.rules:
                            if rule.phrase_boundary_policy == "same_line_only" and not same_line:
                                continue
                            if rule.phrase_boundary_policy == "same_line_only" and SEP_SAME_LINE_RE.fullmatch(sep_text) is None:
                                continue
                            if not self._case_ok(rule, surf):
                                continue
                            raw.append(
                                {
                                    "rule": rule,
                                    "tok_start": i,
                                    "tok_end": j + 1,
                                    "start": span_start,
                                    "end": span_end,
                                    "exact_text": surf,
                                    "stanza_id": t0.stanza_id,
                                }
                            )
                    j += 1

        # Deterministic ordering: (start, end, rule_id)
        raw.sort(key=lambda h: (h["start"], h["end"], h["rule"].rule_id))
        return raw

    def _evaluate_context(
        self, raw_hits: list[dict[str, Any]], tokens: list[TokenSpan]
    ) -> list[dict[str, Any]]:
        """Evaluate context_required policies without ever letting generic cues promote weak hits to clear."""
        n_tok = len(tokens)
        # Index independent anchor hits (standalone_strong or non-generic weak cues) by token position & stanza
        anchor_hits = [
            h
            for h in raw_hits
            if h["rule"].match_policy in ("standalone_strong", "standalone_weak", "phrase_only")
        ]

        evaluated: list[dict[str, Any]] = []
        for idx, h in enumerate(raw_hits):
            rule: CompiledRule = h["rule"]
            pol_id = rule.context_rule_id
            if rule.match_policy in ("standalone_strong", "standalone_weak", "phrase_only") and not (
                rule.match_policy == "standalone_weak" and pol_id.startswith("CTX_HOMOGRAPH_")
            ):
                evaluated.append(
                    {
                        **h,
                        "context_status": "retained",
                        "context_rule_id": pol_id,
                        "context_reason": f"policy:{rule.match_policy}",
                        "effective_strength": rule.strength,
                    }
                )
                continue

            # Context-evaluated hit (context_required or homograph-guarded weak rule)
            ctx = self._ctx_compiled.get(pol_id)
            if ctx is None:
                # Fallback if no context policy found: retain as ambiguous weak
                evaluated.append(
                    {
                        **h,
                        "context_status": "retained",
                        "context_rule_id": pol_id,
                        "context_reason": "no_policy_default_weak",
                        "effective_strength": "weak",
                    }
                )
                continue

            dist = ctx["distance"]
            w_lo = max(0, h["tok_start"] - dist)
            w_hi = min(n_tok, h["tok_end"] + dist)
            window_keys = {tokens[k].key for k in range(w_lo, w_hi) if not (h["tok_start"] <= k < h["tok_end"])}

            excl_found = sorted(window_keys & ctx["exclude_nearby_terms"])
            cue_found = sorted(window_keys & ctx["require_any_cue_words"])

            # Check independent avian anchor hit in window or stanza
            anchor_found = None
            req_domains = ctx["require_any_domain"]
            for ah in anchor_hits:
                if ah["start"] == h["start"] and ah["end"] == h["end"]:
                    continue
                if ah["rule"].sense_id == rule.sense_id:
                    continue
                if req_domains and not (set(ah["rule"].domains) & req_domains):
                    continue
                if ctx["window_unit"] == "stanza":
                    if ah["stanza_id"] == h["stanza_id"] and ah["rule"].strength == "clear":
                        anchor_found = ah["rule"].rule_id
                        break
                else:
                    if abs(ah["tok_start"] - h["tok_start"]) <= dist:
                        anchor_found = ah["rule"].rule_id
                        break

            # Decision logic:
            # - If an independent avian anchor hit is present in window/stanza -> retain (even if an exclusion word also happens to appear nearby, unless clear homograph exclusion dominates without clear anchor)
            # - Else if cue words match and NO exclusion words match -> retain
            # - Else if standalone_weak with homograph guard and NO exclusion words -> retain as weak
            # - Otherwise -> suppress (still preserved in raw hits!)
            if anchor_found is not None:
                status = "retained"
                reason = f"anchor_support:{anchor_found}"
            elif cue_found and not excl_found:
                status = "retained"
                reason = f"cue_support:{','.join(cue_found[:3])}"
            elif rule.match_policy == "standalone_weak" and not excl_found:
                status = "retained"
                reason = "weak_no_exclusion"
            elif excl_found:
                status = "suppressed"
                reason = f"excluded_by:{','.join(excl_found[:3])}"
            else:
                status = "suppressed"
                reason = "no_context_support"

            # Never promote a context-evaluated weak/context_required rule to clear
            evaluated.append(
                {
                    **h,
                    "context_status": status,
                    "context_rule_id": pol_id,
                    "context_reason": reason,
                    "effective_strength": "weak",
                }
            )
        return evaluated

    @staticmethod
    def _assign_overlap_groups(hits: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Group hits by strict half-open interval intersection (not adjacency)."""
        if not hits:
            return []
        hits.sort(key=lambda h: (h["start"], h["end"], h["rule"].rule_id))
        groups: list[dict[str, Any]] = []
        gid = 0
        cur_start = -1
        cur_end = -1
        cur_members: list[dict[str, Any]] = []

        for h in hits:
            s, e = h["start"], h["end"]
            # Half-open intersection: s < cur_end (adjacency s == cur_end starts a new group!)
            if cur_members and s < cur_end:
                cur_end = max(cur_end, e)
                h["overlap_group_id"] = f"og_{gid:04d}"
                cur_members.append(h)
            else:
                if cur_members:
                    groups.append(
                        {
                            "overlap_group_id": f"og_{gid:04d}",
                            "group_start": cur_start,
                            "group_end": cur_end,
                            "n_raw_hits": len(cur_members),
                            "n_retained_hits": sum(1 for m in cur_members if m["context_status"] == "retained"),
                            "has_clear": any(
                                m["context_status"] == "retained" and m["effective_strength"] == "clear"
                                for m in cur_members
                            ),
                        }
                    )
                gid += 1
                cur_start, cur_end = s, e
                h["overlap_group_id"] = f"og_{gid:04d}"
                cur_members = [h]

        if cur_members:
            groups.append(
                {
                    "overlap_group_id": f"og_{gid:04d}",
                    "group_start": cur_start,
                    "group_end": cur_end,
                    "n_raw_hits": len(cur_members),
                    "n_retained_hits": sum(1 for m in cur_members if m["context_status"] == "retained"),
                    "has_clear": any(
                        m["context_status"] == "retained" and m["effective_strength"] == "clear"
                        for m in cur_members
                    ),
                }
            )
        return groups

    def scan_poem(
        self,
        *,
        canonical_poem_id: str,
        text_version_id: str,
        text_sha256: str,
        body: str,
    ) -> dict[str, Any]:
        """Scan one poem deterministically and return WP2-compatible hits, overlap groups, and poem status."""
        tokens, struct = tokenize_with_structure(body)
        raw_hits = self._find_raw_hits(body, tokens)
        evaluated = self._evaluate_context(raw_hits, tokens)
        overlap_groups = self._assign_overlap_groups(evaluated)

        hit_rows: list[dict[str, Any]] = []
        n_retained = 0
        n_suppressed = 0
        has_clear = False
        has_weak = False

        for idx, h in enumerate(evaluated, start=1):
            rule: CompiledRule = h["rule"]
            # Exact substring verification guard (100% span integrity invariant)
            assert body[h["start"] : h["end"]] == h["exact_text"], "Span offset mismatch"
            line_ids, stanza_ids = span_to_line_stanza_ids(h["start"], h["end"], struct)
            if h["context_status"] == "retained":
                n_retained += 1
                if h["effective_strength"] == "clear":
                    has_clear = True
                else:
                    has_weak = True
            else:
                n_suppressed += 1

            hit_rows.append(
                {
                    "canonical_poem_id": canonical_poem_id,
                    "text_version_id": text_version_id,
                    "text_sha256": text_sha256,
                    "scanner_version": self.scanner_version,
                    "hit_id": f"{canonical_poem_id}__h{idx:05d}",
                    "rule_id": rule.rule_id,
                    "sense_id": rule.sense_id,
                    "association_class": rule.association_class,
                    "domains": "|".join(rule.domains),
                    "strength": h["effective_strength"],
                    "start": h["start"],
                    "end": h["end"],
                    "exact_text": h["exact_text"],
                    "overlap_group_id": h["overlap_group_id"],
                    "context_status": h["context_status"],
                    "context_rule_id": h["context_rule_id"],
                    "context_reason": h["context_reason"],
                    "matched_variant_id": rule.variant_id,
                    "line_ids": ",".join(str(x) for x in line_ids),
                    "stanza_ids": ",".join(str(x) for x in stanza_ids),
                }
            )

        if has_clear:
            stratum = "clear"
        elif has_weak:
            stratum = "ambiguous"
        else:
            stratum = "no_hit"

        og_rows = [
            {
                "canonical_poem_id": canonical_poem_id,
                "text_version_id": text_version_id,
                "scanner_version": self.scanner_version,
                "overlap_group_id": og["overlap_group_id"],
                "group_start": og["group_start"],
                "group_end": og["group_end"],
                "group_exact_text": body[og["group_start"] : og["group_end"]],
                "n_raw_hits": og["n_raw_hits"],
                "n_retained_hits": og["n_retained_hits"],
                "has_clear": og["has_clear"],
            }
            for og in overlap_groups
        ]

        status_row = {
            "canonical_poem_id": canonical_poem_id,
            "text_version_id": text_version_id,
            "text_sha256": text_sha256,
            "scanner_version": self.scanner_version,
            "run_status": "succeeded",
            "scanner_stratum": stratum,
            "n_raw_hits": len(hit_rows),
            "n_retained_hits": n_retained,
            "n_suppressed_hits": n_suppressed,
            "n_overlap_groups": len(og_rows),
            "error_code": "",
        }
        return {"status": status_row, "hits": hit_rows, "overlap_groups": og_rows}
