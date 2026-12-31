#!/usr/bin/env python3
"""WP2.2 Stage 08: Compile reviewed senses, variants, rules, and context policies into a scanner bundle."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd
import yaml

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from wp2.scanner.lib.provenance import (
    atomic_write_json,
    git_commit_sha,
    load_config,
    resolve_path,
    sha256_json,
    utc_now_iso,
)
from wp2.scanner.lib.tokenizer import TOKEN_RE, normalize_key


def _inflect_simple(lemma: str, pos: str) -> list[tuple[str, str]]:
    """Controlled deterministic inflectional/possessive expansion for P0 discovery seed mode."""
    low = lemma.casefold().strip()
    out: list[tuple[str, str]] = [(low, "base")]
    if " " in low or "-" in low:
        return out
    if pos.startswith("n"):
        if low.endswith(("s", "sh", "ch", "x", "z")):
            pl = low + "es"
        elif low.endswith("y") and len(low) > 2 and low[-2] not in "aeiou":
            pl = low[:-1] + "ies"
        elif low == "goose":
            pl = "geese"
        else:
            pl = low + "s"
        out.append((pl, "plural"))
        out.append((low + "'s", "possessive_sg"))
        if not pl.endswith("s"):
            out.append((pl + "'s", "possessive_pl"))
        if low == "wing":
            out.append(("winged", "derived_adj"))
            out.append(("wing'd", "archaic_adj"))
        elif low == "feather":
            out.append(("feathered", "derived_adj"))
            out.append(("feather'd", "archaic_adj"))
        elif low == "plume":
            out.append(("plumed", "derived_adj"))
            out.append(("plum'd", "archaic_adj"))
        elif low == "nest":
            out.append(("nesting", "participle"))
            out.append(("nested", "past"))
    elif pos.startswith("v"):
        if low.endswith("e"):
            out.extend([(low + "s", "3sg"), (low + "d", "past"), (low[:-1] + "ing", "participle")])
        else:
            out.extend([(low + "s", "3sg"), (low + "ed", "past"), (low + "ing", "participle")])
    # Deduplicate preserving order
    seen = set()
    uniq = []
    for f, vt in out:
        if f not in seen:
            seen.add(f)
            uniq.append((f, vt))
    return uniq


def build_from_seed_senses(cfg: dict) -> dict:
    """Build v0 discovery scanner bundle from P0 seed_senses.csv + context_policies.yaml."""
    cfg_dir = resolve_path(cfg["paths"]["config_dir"])
    seeds = pd.read_csv(cfg_dir / "seed_senses.csv").fillna("")
    ctx = yaml.safe_load((cfg_dir / "context_policies.yaml").read_text(encoding="utf-8"))

    rules = []
    ridx = 0
    for r in seeds.itertuples(index=False):
        sid = str(r.seed_sense_id)
        lemma = str(r.lemma).strip()
        pos = str(r.pos).strip()
        pol = str(r.proposed_match_policy).strip()
        strength = "clear" if pol == "standalone_strong" else "weak"
        domains = [d.strip() for d in str(r.domains).split("|") if d.strip()]
        forms = _inflect_simple(lemma, pos)
        if lemma == "birdsong":
            forms.extend([("bird song", "variant_space"), ("bird-song", "variant_hyphen"), ("bird's song", "variant_poss"), ("birds' song", "variant_poss_pl")])

        for f_idx, (form, vtype) in enumerate(forms, start=1):
            tks = [normalize_key(m.group(0)) for m in TOKEN_RE.finditer(form)]
            if not tks:
                continue
            ridx += 1
            rules.append(
                {
                    "rule_id": f"R0_{ridx:05d}",
                    "variant_id": f"V0_{sid}_{f_idx:02d}",
                    "sense_id": sid,
                    "surface_form": form,
                    "token_keys": tks,
                    "match_policy": pol,
                    "strength": strength,
                    "association_class": str(r.association_class),
                    "domains": domains,
                    "context_rule_id": str(r.context_rule_id),
                    "case_policy": "insensitive",
                    "phrase_boundary_policy": "standard_line_wrap",
                    "active": True,
                }
            )

    bundle = {
        "mode": "discovery_v0_seed",
        "frozen": False,
        "created_at": utc_now_iso(),
        "git_commit": git_commit_sha(),
        "scanner_version": f"{cfg['scanner']['scanner_version']}_seed",
        "lexicon_version": "wp22_lexicon_v0_seed",
        "rules": rules,
        "context_policies": ctx["rules"],
    }
    bundle["bundle_sha256"] = sha256_json({"rules": rules, "context_policies": ctx["rules"]})
    return bundle


def build_from_governed_tables(cfg: dict, frozen: bool) -> dict:
    """Build scanner bundle from normalized reviewed tables in work/tables/ (Stage 06-07)."""
    work_dir = resolve_path(cfg["paths"]["work_dir"])
    tables_dir = work_dir / "tables"
    senses = pd.read_csv(tables_dir / "avian_senses.csv").fillna("")
    variants = pd.read_csv(tables_dir / "avian_variants.csv").fillna("")
    rules_df = pd.read_csv(tables_dir / "avian_rules.csv").fillna("")
    ctx_json = json.loads((tables_dir / "avian_context_rules.json").read_text(encoding="utf-8"))

    sense_map = senses.set_index("sense_id").to_dict(orient="index")
    var_map = variants.set_index("variant_id").to_dict(orient="index")

    compiled = []
    for r in rules_df.itertuples(index=False):
        if str(r.active).lower() not in ("true", "1", "yes"):
            continue
        if str(r.match_policy) == "manual_only":
            continue
        s_info = sense_map.get(str(r.sense_id))
        v_info = var_map.get(str(r.variant_id))
        if not s_info or not v_info:
            raise ValueError(f"Broken foreign key in rule {r.rule_id}: sense={r.sense_id}, variant={r.variant_id}")
        if s_info["admission_status"] != "active":
            continue
        form = str(v_info["surface_form"])
        tks = [normalize_key(m.group(0)) for m in TOKEN_RE.finditer(form)]
        if not tks:
            continue
        compiled.append(
            {
                "rule_id": str(r.rule_id),
                "variant_id": str(r.variant_id),
                "sense_id": str(r.sense_id),
                "surface_form": form,
                "token_keys": tks,
                "match_policy": str(r.match_policy),
                "strength": str(r.strength),
                "association_class": str(s_info["association_class"]),
                "domains": [d.strip() for d in str(s_info["domains"]).split("|") if d.strip()],
                "context_rule_id": str(r.context_rule_id),
                "case_policy": str(r.case_policy) or "insensitive",
                "phrase_boundary_policy": str(r.phrase_boundary_policy) or "standard_line_wrap",
                "active": True,
            }
        )

    bundle = {
        "mode": "frozen_release" if frozen else "discovery_governed",
        "frozen": bool(frozen),
        "created_at": utc_now_iso(),
        "git_commit": git_commit_sha(),
        "scanner_version": cfg["scanner"]["scanner_version"],
        "lexicon_version": cfg["scanner"]["lexicon_version"],
        "rules": compiled,
        "context_policies": ctx_json["rules"],
    }
    bundle["bundle_sha256"] = sha256_json({"rules": compiled, "context_policies": ctx_json["rules"]})
    return bundle


def main() -> None:
    ap = argparse.ArgumentParser(description="WP2.2 Stage 08: Build compiled scanner rule bundle")
    ap.add_argument("--config", default="wp2/scanner/config/wp22.yaml")
    ap.add_argument("--mode", choices=["seed", "discovery", "frozen"], default="seed")
    args = ap.parse_args()

    cfg = load_config(args.config)
    work_dir = resolve_path(cfg["paths"]["work_dir"])

    if args.mode == "seed":
        bundle = build_from_seed_senses(cfg)
        out_path = work_dir / "scanner_bundle_seed.json"
    elif args.mode == "discovery":
        bundle = build_from_governed_tables(cfg, frozen=False)
        out_path = work_dir / "scanner_bundle_discovery.json"
    else:
        bundle = build_from_governed_tables(cfg, frozen=True)
        out_path = work_dir / "scanner_bundle_frozen.json"

    atomic_write_json(out_path, bundle, indent=2)
    print(
        f"[08_build_scanner] mode={args.mode} | rules={len(bundle['rules'])} | "
        f"sha256={bundle['bundle_sha256'][:12]}... -> {out_path.relative_to(REPO_ROOT)}"
    )


if __name__ == "__main__":
    main()
