#!/usr/bin/env python3
"""WP2.2 Stage 03 (Method B): Offline Princeton WordNet 3.0 semantic network expansion."""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import deque
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from wp2.scanner.lib.provenance import (
    atomic_write_json,
    atomic_write_parquet,
    git_commit_sha,
    load_config,
    resolve_path,
    utc_now_iso,
)

# Curated, gloss-verified seed synsets for selective avian-domain expansion (no generic verb/hypernym walks)
CURATED_SEEDS: list[tuple[str, str, str, int]] = [
    # (synset_name, association_class, domain_id, max_hyponym_depth)
    ("feather.n.01", "B", "ANATOMY_SURFACE", 2),
    ("plumage.n.01", "B", "ANATOMY_SURFACE", 2),
    ("wing.n.01", "C", "ANATOMY_LIMB", 1),
    ("pinion.n.01", "B", "ANATOMY_LIMB", 1),
    ("beak.n.02", "B", "ANATOMY_LIMB", 1),
    ("talon.n.01", "B", "ANATOMY_LIMB", 1),
    ("bird_nest.n.01", "B", "NEST_REPRO", 2),
    ("nest.n.01", "C", "NEST_REPRO", 1),
    ("egg.n.01", "C", "NEST_REPRO", 0),
    ("fledgling.n.01", "B", "AGE_SEX_STAGE", 1),
    ("nestling.n.01", "B", "AGE_SEX_STAGE", 1),
    ("hatch.v.01", "C", "NEST_REPRO", 1),
    ("brood.n.01", "C", "NEST_REPRO", 1),
    ("birdsong.n.01", "B", "VOCALIZATION", 2),
    ("chirp.v.01", "B", "VOCALIZATION", 2),
    ("twitter.v.01", "B", "VOCALIZATION", 1),
    ("warble.v.01", "C", "VOCALIZATION", 1),
    ("caw.v.01", "B", "VOCALIZATION", 1),
    ("coo.v.01", "B", "VOCALIZATION", 1),
    ("cackle.v.01", "B", "VOCALIZATION", 1),
    ("crow.v.03", "B", "VOCALIZATION", 1),
    ("squawk.v.01", "B", "VOCALIZATION", 1),
    ("hoot.v.01", "B", "VOCALIZATION", 1),
    ("soar.v.01", "D", "FLIGHT_MOVE", 1),
    ("flutter.v.01", "D", "FLIGHT_MOVE", 1),
    ("swoop.v.01", "D", "FLIGHT_MOVE", 1),
    ("perch.v.01", "D", "FLIGHT_MOVE", 1),
    ("roost.v.01", "B", "HABITAT_ROOST", 1),
    ("roost.n.01", "B", "HABITAT_ROOST", 1),
    ("rookery.n.01", "B", "HABITAT_ROOST", 1),
    ("dovecote.n.01", "B", "HABITAT_ROOST", 1),
    ("aerie.n.01", "B", "HABITAT_ROOST", 1),
    ("aviary.n.01", "B", "CAPTIVITY_CARE", 1),
    ("birdcage.n.01", "B", "CAPTIVITY_CARE", 1),
    ("cage.n.01", "D", "CAPTIVITY_CARE", 0),
    ("fowler.n.01", "B", "HUNT_TRAP", 1),
    ("falconry.n.01", "B", "HUNT_TRAP", 1),
    ("falconer.n.01", "B", "HUNT_TRAP", 1),
    ("birdlime.n.01", "B", "HUNT_TRAP", 1),
    ("snare.n.01", "D", "HUNT_TRAP", 0),
    ("flock.n.02", "C", "FEED_BEHAVIOUR", 1),
    ("covey.n.01", "B", "FEED_BEHAVIOUR", 1),
    ("peck.v.01", "B", "FEED_BEHAVIOUR", 1),
    ("preen.v.03", "B", "FEED_BEHAVIOUR", 1),
    ("molt.v.01", "B", "FEED_BEHAVIOUR", 1),
    ("phoenix.n.01", "A", "TAXON_MYTHIC", 0),
    ("roc.n.01", "A", "TAXON_MYTHIC", 0),
]

MERONYM_ROOTS = [
    ("bird.n.01", "B", "ANATOMY_SURFACE"),
    ("feather.n.01", "B", "ANATOMY_SURFACE"),
    ("wing.n.01", "C", "ANATOMY_LIMB"),
    ("bird_nest.n.01", "B", "NEST_REPRO"),
]

# Non-avian biological part terms inherited from general anatomy that should be flagged/filtered
GENERIC_ANATOMY_SKIP = {
    "head", "eye", "leg", "foot", "skin", "bone", "blood", "heart", "lung",
    "brain", "muscle", "nerve", "tissue", "neck", "back", "breast", "belly",
    "toe", "foot", "ear", "tongue", "throat", "stomach", "liver", "kidney",
}


def load_wordnet(nltk_data_dir: Path):
    os.environ["NLTK_DATA"] = str(nltk_data_dir)
    import nltk

    if str(nltk_data_dir) not in nltk.data.path:
        nltk.data.path.insert(0, str(nltk_data_dir))
    from nltk.corpus import wordnet as wn

    return wn


def collect_alternative_senses(wn, form: str, current_synset_name: str, bird_synsets: set[str]) -> tuple[int, int, str]:
    key_form = form.replace(" ", "_")
    all_syns = wn.synsets(key_form)
    total = len(all_syns)
    non_avian = [s for s in all_syns if s.name() != current_synset_name and s.name() not in bird_synsets]
    sample_non_avian = "; ".join(f"{s.name()}: {s.definition()[:60]}" for s in non_avian[:3])
    return total, len(non_avian), sample_non_avian


def main() -> None:
    ap = argparse.ArgumentParser(description="WP2.2 Stage 03 (Method B): WordNet 3.0 expansion")
    ap.add_argument("--config", default="wp2/scanner/config/wp22.yaml")
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    cfg = load_config(args.config)
    work_dir = resolve_path(cfg["paths"]["work_dir"])
    out_parquet = work_dir / "candidates_method_b_wordnet.parquet"
    summary_json = work_dir / "checkpoints" / "method_b_wordnet_summary.json"

    if args.status:
        print(summary_json.read_text(encoding="utf-8") if summary_json.exists() else json.dumps({"status": "not_run"}))
        return

    wn = load_wordnet(resolve_path(cfg["resources"]["nltk_data_dir"]))

    # Step 1: Recursive hyponyms of bird.n.01
    root = wn.synset("bird.n.01")
    bird_synset_names: set[str] = set()
    rows: list[dict] = []

    queue = deque([(root, (root.name(),), 0)])
    seen: set[str] = set()
    while queue:
        syn, path, depth = queue.popleft()
        if syn.name() in seen:
            continue
        seen.add(syn.name())
        bird_synset_names.add(syn.name())
        domain = "TAXON_GENERIC" if depth <= 1 else "TAXON_SPECIES"
        for lemma in syn.lemmas():
            form = lemma.name().replace("_", " ")
            rows.append(
                {
                    "candidate_form": form,
                    "normalized_form": form.casefold(),
                    "sense_key": lemma.key(),
                    "synset": syn.name(),
                    "pos": syn.pos(),
                    "gloss": syn.definition(),
                    "relation": "root" if depth == 0 else "hyponym",
                    "relation_depth": depth,
                    "path": " > ".join(path),
                    "proposed_class": "A",
                    "proposed_domain": domain,
                    "source_id": "WordNet_3.0",
                    "method": "semantic_network",
                }
            )
        for child in sorted(syn.hyponyms(), key=lambda s: s.name()):
            queue.append((child, path + (child.name(),), depth + 1))

    # Step 2: Selective meronyms of curated avian roots
    meronym_synsets_seen: set[str] = set()
    for root_name, cls, dom in MERONYM_ROOTS:
        try:
            syn = wn.synset(root_name)
        except Exception:
            continue
        for rel, items in (
            ("part_meronym", syn.part_meronyms()),
            ("substance_meronym", syn.substance_meronyms()),
            ("member_meronym", syn.member_meronyms()),
        ):
            for child in sorted(items, key=lambda s: s.name()):
                meronym_synsets_seen.add(child.name())
                for lemma in child.lemmas():
                    form = lemma.name().replace("_", " ")
                    if form.casefold() in GENERIC_ANATOMY_SKIP:
                        continue
                    rows.append(
                        {
                            "candidate_form": form,
                            "normalized_form": form.casefold(),
                            "sense_key": lemma.key(),
                            "synset": child.name(),
                            "pos": child.pos(),
                            "gloss": child.definition(),
                            "relation": rel,
                            "relation_depth": 1,
                            "path": f"{root_name} > {child.name()}",
                            "proposed_class": cls,
                            "proposed_domain": dom,
                            "source_id": "WordNet_3.0",
                            "method": "semantic_network",
                        }
                    )

    # Step 3: Curated domain seed synsets (bounded hyponym/troponym depth + derivationally related forms)
    curated_synsets_found = 0
    curated_missing = []
    curated_all_synsets: set[str] = set(bird_synset_names) | meronym_synsets_seen
    for syn_name, cls, dom, max_depth in CURATED_SEEDS:
        try:
            seed_syn = wn.synset(syn_name)
        except Exception:
            curated_missing.append(syn_name)
            continue
        curated_synsets_found += 1
        q = deque([(seed_syn, (seed_syn.name(),), 0)])
        local_seen: set[str] = set()
        while q:
            syn, path, depth = q.popleft()
            if syn.name() in local_seen:
                continue
            local_seen.add(syn.name())
            curated_all_synsets.add(syn.name())
            for lemma in syn.lemmas():
                form = lemma.name().replace("_", " ")
                rows.append(
                    {
                        "candidate_form": form,
                        "normalized_form": form.casefold(),
                        "sense_key": lemma.key(),
                        "synset": syn.name(),
                        "pos": syn.pos(),
                        "gloss": syn.definition(),
                        "relation": "curated_seed" if depth == 0 else "curated_hyponym",
                        "relation_depth": depth,
                        "path": " > ".join(path),
                        "proposed_class": cls,
                        "proposed_domain": dom,
                        "source_id": "WordNet_3.0",
                        "method": "semantic_network",
                    }
                )
                # Direct derivational forms only at depth 0
                if depth == 0:
                    for drv in lemma.derivationally_related_forms():
                        dform = drv.name().replace("_", " ")
                        dsyn = drv.synset()
                        rows.append(
                            {
                                "candidate_form": dform,
                                "normalized_form": dform.casefold(),
                                "sense_key": drv.key(),
                                "synset": dsyn.name(),
                                "pos": dsyn.pos(),
                                "gloss": dsyn.definition(),
                                "relation": "derivational_form",
                                "relation_depth": 1,
                                "path": f"{syn.name()} -> {dsyn.name()}",
                                "proposed_class": cls,
                                "proposed_domain": dom,
                                "source_id": "WordNet_3.0",
                                "method": "semantic_network",
                            }
                        )
            if depth < max_depth:
                for child in sorted(syn.hyponyms(), key=lambda s: s.name()):
                    q.append((child, path + (child.name(),), depth + 1))

    # Deduplicate by (normalized_form, sense_key, synset) preserving first path
    df = pd.DataFrame(rows).drop_duplicates(subset=["normalized_form", "sense_key", "synset"]).reset_index(drop=True)

    # Annotate competing non-avian senses via wn.synsets(form)
    totals, non_avians, samples, ambig_flags = [], [], [], []
    for r in df.itertuples(index=False):
        tot, na, samp = collect_alternative_senses(wn, r.candidate_form, r.synset, curated_all_synsets)
        totals.append(tot)
        non_avians.append(na)
        samples.append(samp)
        ambig_flags.append(na > 0)

    df["wn_total_synsets_for_form"] = totals
    df["wn_non_avian_synsets_count"] = non_avians
    df["wn_competing_senses_sample"] = samples
    df["ambiguity_flag"] = ambig_flags
    df["historical_status"] = "modern_only_evidence"

    # Match against A_discovery token vocabulary (read-only stats, keeping absent rare direct names too)
    disc_ids_path = resolve_path(cfg["paths"]["discovery_dir"]) / "a_discovery_ids.csv"
    summary = {
        "stage": "03_expand_wordnet",
        "created_at": utc_now_iso(),
        "git_commit": git_commit_sha(),
        "wordnet_root": root.name(),
        "wordnet_root_gloss": root.definition(),
        "bird_hyponym_synsets": len(bird_synset_names),
        "curated_seeds_found": curated_synsets_found,
        "curated_seeds_missing": curated_missing,
        "total_sense_rows": int(len(df)),
        "unique_normalized_forms": int(df["normalized_form"].nunique()),
        "ambiguous_forms_count": int(df.loc[df["ambiguity_flag"], "normalized_form"].nunique()),
        "by_class": {str(k): int(v) for k, v in df["proposed_class"].value_counts().sort_index().items()},
        "by_domain": {str(k): int(v) for k, v in df["proposed_domain"].value_counts().sort_index().items()},
        "discovery_ids_present": disc_ids_path.exists(),
    }

    if args.dry_run:
        print(json.dumps(summary, indent=2))
        return

    atomic_write_parquet(df, out_parquet)
    atomic_write_json(summary_json, summary)
    print(
        f"[03_expand_wordnet] Exported {len(df)} sense rows ({summary['unique_normalized_forms']} unique forms; "
        f"{summary['ambiguous_forms_count']} with competing senses) -> {out_parquet.relative_to(REPO_ROOT)}"
    )


if __name__ == "__main__":
    main()
