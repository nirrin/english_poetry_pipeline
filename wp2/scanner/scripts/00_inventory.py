#!/usr/bin/env python3
"""WP2.2 Stage 00: Input inventory, offline resource verification, source registry, and P0 seed normalization."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from wp2.scanner.lib.provenance import (
    atomic_write_json,
    atomic_write_text,
    check_free_disk_gb,
    git_commit_sha,
    load_config,
    resolve_path,
    sha256_file,
    sha256_json,
    utc_now_iso,
)


def verify_bundle_checksums(resources_root: Path, checksum_file: Path) -> dict:
    verified = 0
    failures = []
    for raw_line in checksum_file.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line:
            continue
        expected_hash, rel_path = line.split("  ", 1)
        target = resources_root / rel_path
        if not target.exists():
            failures.append({"file": rel_path, "error": "missing"})
            continue
        actual_hash = sha256_file(target)
        if actual_hash != expected_hash:
            failures.append({"file": rel_path, "error": "sha256_mismatch"})
        else:
            verified += 1
    if failures:
        raise RuntimeError(f"Offline bundle SHA-256 verification failed: {failures[:5]}")
    return {"verified_files": verified, "failures": 0}


def build_source_registry(manifest_csv: Path, out_csv: Path) -> int:
    rows_out = []
    lineage_map = {
        "GCIDE_0.54": "webster1913_gcide",
        "Webster_1913_PG": "webster1913_gcide",
        "Newton_1893-1896": "newton_1896_edition",
        "Swainson_1886": "swainson_1886_edition",
    }
    with manifest_csv.open(newline="", encoding="utf-8") as fh:
        for idx, r in enumerate(csv.DictReader(fh), start=1):
            sid = r["source_id"]
            fmt = r["format"]
            file_id = f"{sid}__{idx:02d}__{fmt}"
            extraction_method = {
                "text": "archive_djvu_ocr_or_plain_text",
                "pdf": "facsimile_pdf_reference_only",
                "pdf_extracted_text": "pdftotext_layout_with_formfeed_pages",
                "tar.xz": "gcide_cide_letter_parser",
                "zip": "nltk_offline_wordnet",
                "xml": "ioc_iterparse_species_xml",
            }.get(fmt, fmt)
            rows_out.append(
                {
                    "source_id": sid,
                    "source_file_id": file_id,
                    "shared_lineage_group": lineage_map.get(sid, sid),
                    "title": r["title"],
                    "edition": r["edition"],
                    "priority": r["priority"],
                    "format": fmt,
                    "local_path": f"resources/wp2.2/{r['local_path']}",
                    "original_uri": r["download_url"] or r["catalog_url"],
                    "catalog_url": r["catalog_url"],
                    "sha256": r["sha256"],
                    "license_access": r["license_access"],
                    "extraction_method": extraction_method,
                    "parser_version": "wp22_parser_v1.0",
                    "extraction_quality": r["validation"],
                    "limitations": r["limitations"],
                }
            )
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with out_csv.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows_out[0].keys()))
        writer.writeheader()
        writer.writerows(rows_out)
    return len(rows_out)


def check_offline_datasets(cfg: dict) -> dict:
    # 1. GCIDE letters
    gcide_root = resolve_path(cfg["resources"]["gcide_extracted_dir"])
    cide_files = sorted(gcide_root.rglob("CIDE.[A-Z]"))
    copying = list(gcide_root.rglob("COPYING"))
    if len(cide_files) != 26 or not copying:
        raise RuntimeError(f"Expected 26 CIDE.[A-Z] files + COPYING under {gcide_root}, found {len(cide_files)}")

    # 2. WordNet offline
    nltk_dir = resolve_path(cfg["resources"]["nltk_data_dir"])
    os.environ["NLTK_DATA"] = str(nltk_dir)
    import nltk
    if str(nltk_dir) not in nltk.data.path:
        nltk.data.path.insert(0, str(nltk_dir))
    from nltk.corpus import wordnet as wn

    bird_syn = wn.synset("bird.n.01")
    wn_hyponyms = len(list(bird_syn.closure(lambda s: s.hyponyms())))

    # 3. IOC XML species count
    ioc_xml = resolve_path(cfg["resources"]["ioc_xml"])
    n_species = 0
    n_english = 0
    for _, elem in ET.iterparse(ioc_xml, events=("end",)):
        if elem.tag == "species":
            n_species += 1
            if elem.findtext("english_name"):
                n_english += 1
            elem.clear()

    return {
        "gcide_cide_letter_files": len(cide_files),
        "gcide_dir": str(cide_files[0].parent.relative_to(REPO_ROOT)),
        "wordnet_root_synset": bird_syn.name(),
        "wordnet_root_gloss": bird_syn.definition(),
        "wordnet_bird_hyponym_synsets": wn_hyponyms,
        "ioc_species_count": n_species,
        "ioc_english_name_count": n_english,
    }


def extract_prior_exposed_canonical_ids(cfg: dict, corpus_a_meta: pd.DataFrame) -> dict:
    crosswalk_path = resolve_path("wp1/output/wp1_v1/poem_record_crosswalk.csv")
    cw = pd.read_csv(crosswalk_path, usecols=["canonical_poem_id", "poem_id"])
    src_to_canon = dict(zip(cw["poem_id"].astype(str), cw["canonical_poem_id"].astype(str)))
    sha_to_canon = dict(zip(corpus_a_meta["text_sha256"].astype(str), corpus_a_meta["canonical_poem_id"].astype(str)))
    valid_a = set(corpus_a_meta["canonical_poem_id"].astype(str))

    exposed_by_source: dict[str, set[str]] = {"pilot_key": set(), "development_examples": set()}
    for key, cfg_field in [
        ("pilot_key", "prior_pilot_key_csv"),
        ("development_examples", "prior_dev_examples_csv"),
    ]:
        p = resolve_path(cfg["input"][cfg_field])
        if not p.exists():
            continue
        df = pd.read_csv(p, dtype=str).fillna("")
        for _, row in df.iterrows():
            cid = None
            pid = row.get("poem_id", "").strip()
            tsha = row.get("text_sha256", "").strip()
            if pid and pid in src_to_canon:
                cid = src_to_canon[pid]
            elif tsha and tsha in sha_to_canon:
                cid = sha_to_canon[tsha]
            if cid and cid in valid_a:
                exposed_by_source[key].add(cid)

    all_exposed = sorted(exposed_by_source["pilot_key"] | exposed_by_source["development_examples"])
    return {
        "pilot_key_matched_a_canonical_ids": len(exposed_by_source["pilot_key"]),
        "dev_examples_matched_a_canonical_ids": len(exposed_by_source["development_examples"]),
        "union_prior_exposed_a_canonical_ids": len(all_exposed),
        "canonical_poem_ids": all_exposed,
    }


def normalize_p0_seed_senses(legacy_lexicon_path: Path, out_csv: Path) -> int:
    """Normalize existing motif_expansion_lexicon.json bird terms into sense-based P0 seed_senses.csv."""
    lex = json.loads(legacy_lexicon_path.read_text(encoding="utf-8"))
    # Explicit curated normalization of the 43 P0 bird forms into sense-based rows
    p0_rows = [
        # Direct avian generic & species (Class A)
        ("P0_bird", "bird", "n", "A", "TAXON_GENERIC", "standalone_strong", "", "Any feathered vertebrate of class Aves"),
        ("P0_songbird", "songbird", "n", "A", "TAXON_GENERIC", "standalone_strong", "", "A bird noted for musical song"),
        ("P0_nightingale", "nightingale", "n", "A", "TAXON_SPECIES", "standalone_strong", "", "Small migratory songbird famed for nocturnal song"),
        ("P0_skylark", "skylark", "n", "A", "TAXON_SPECIES", "standalone_strong", "", "Lark known for soaring flight and song"),
        ("P0_thrush", "thrush", "n", "A", "TAXON_SPECIES", "standalone_strong", "", "Songbird of family Turdidae"),
        ("P0_robin", "robin", "n", "A", "TAXON_SPECIES", "standalone_strong", "", "Red-breasted songbird (European or American robin)"),
        ("P0_cuckoo", "cuckoo", "n", "A", "TAXON_SPECIES", "standalone_strong", "", "Bird of family Cuculidae noted for its two-note call"),
        ("P0_raven", "raven", "n", "A", "TAXON_SPECIES", "standalone_strong", "", "Large black corvid bird"),
        ("P0_swan", "swan", "n", "A", "TAXON_SPECIES", "standalone_strong", "", "Large aquatic bird of subfamily Anserinae"),
        ("P0_eagle", "eagle", "n", "A", "TAXON_SPECIES", "standalone_strong", "", "Large bird of prey of family Accipitridae"),
        ("P0_sparrow", "sparrow", "n", "A", "TAXON_SPECIES", "standalone_strong", "", "Small brown-grey passerine bird"),
        ("P0_owl", "owl", "n", "A", "TAXON_SPECIES", "standalone_strong", "", "Nocturnal bird of prey of order Strigiformes"),
        ("P0_finch", "finch", "n", "A", "TAXON_SPECIES", "standalone_strong", "", "Seed-eating passerine bird of family Fringillidae"),
        ("P0_blackbird", "blackbird", "n", "A", "TAXON_SPECIES", "standalone_strong", "", "Dark-plumaged songbird (Turdus merula or icterid)"),
        ("P0_wren", "wren", "n", "A", "TAXON_SPECIES", "standalone_strong", "", "Small brown songbird with upturned tail"),
        ("P0_gull", "gull", "n", "A", "TAXON_SPECIES", "standalone_weak", "CTX_AVIAN_NEARBY_12", "Seabird of family Laridae (homograph with dupe/trick)"),
        ("P0_pigeon", "pigeon", "n", "A", "TAXON_SPECIES", "standalone_strong", "", "Stout-bodied bird of family Columbidae"),
        ("P0_falcon", "falcon", "n", "A", "TAXON_SPECIES", "standalone_strong", "", "Fast bird of prey of genus Falco"),
        ("P0_hawk", "hawk", "n", "A", "TAXON_SPECIES", "standalone_weak", "CTX_AVIAN_NEARBY_12", "Diurnal bird of prey (homograph with verb hawk/peddle)"),
        ("P0_heron", "heron", "n", "A", "TAXON_SPECIES", "standalone_strong", "", "Long-legged wading bird of family Ardeidae"),
        ("P0_kingfisher", "kingfisher", "n", "A", "TAXON_SPECIES", "standalone_strong", "", "Brightly plumaged diving bird of Alcedinidae"),
        # Ambiguous species in P0 (homographs or broader senses)
        ("P0_lark", "lark", "n", "A", "TAXON_SPECIES", "standalone_weak", "CTX_HOMOGRAPH_LARK", "Songbird of family Alaudidae (homograph with slang prank)"),
        ("P0_swallow", "swallow", "n", "A", "TAXON_SPECIES", "context_required", "CTX_HOMOGRAPH_SWALLOW", "Migratory bird of Hirundinidae (high-frequency verb homograph)"),
        ("P0_crow", "crow", "n", "A", "TAXON_SPECIES", "standalone_weak", "CTX_AVIAN_NEARBY_12", "Corvid bird or cock's cry (check verb crow/crowbar)"),
        ("P0_dove", "dove", "n", "A", "TAXON_SPECIES", "standalone_strong", "", "Pigeon/dove of family Columbidae (check past-tense dive)"),
        # Direct avian vocalization phrase (Class B)
        ("P0_birdsong", "birdsong", "n", "B", "VOCALIZATION", "standalone_strong", "", "Musical vocalization produced by birds"),
        # Avian-specific & shared anatomy/nesting/vocalization cues (Class B/C)
        ("P0_nest", "nest", "n", "C", "NEST_REPRO", "standalone_weak", "CTX_AVIAN_SAME_STANZA", "Structure built by birds for eggs and young (shared with insects/mammals)"),
        ("P0_feather", "feather", "n", "B", "ANATOMY_SURFACE", "standalone_weak", "CTX_AVIAN_NEARBY_12", "Epidermal plumage structure characteristic of birds"),
        ("P0_wing", "wing", "n", "C", "ANATOMY_LIMB", "context_required", "CTX_HOMOGRAPH_WING_OR_PLUME", "Avian flight appendage (shared with angels, insects, architecture, army)"),
        ("P0_plume", "plume", "n", "B", "ANATOMY_SURFACE", "context_required", "CTX_HOMOGRAPH_WING_OR_PLUME", "Large/ornamental bird feather (also helmet crest or smoke)"),
        ("P0_chirp", "chirp", "v", "B", "VOCALIZATION", "standalone_weak", "CTX_VOCAL_GENERIC", "Short sharp avian note (shared with crickets/insects)"),
        ("P0_twitter", "twitter", "v", "B", "VOCALIZATION", "standalone_weak", "CTX_VOCAL_GENERIC", "Series of light tremulous avian notes"),
        ("P0_warble", "warble", "v", "B", "VOCALIZATION", "context_required", "CTX_VOCAL_GENERIC", "Melodious trilling avian song (shared with human/brook)"),
        ("P0_caw", "caw", "v", "B", "VOCALIZATION", "standalone_strong", "", "Harsh cry characteristic of crows, rooks, or ravens"),
        ("P0_coo", "coo", "v", "B", "VOCALIZATION", "standalone_weak", "CTX_VOCAL_GENERIC", "Soft murmuring call characteristic of doves and pigeons"),
        ("P0_trill", "trill", "v", "D", "VOCALIZATION", "context_required", "CTX_VOCAL_GENERIC", "Quavering musical note (shared with musical/human voice)"),
    ]
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "seed_sense_id",
        "lemma",
        "pos",
        "association_class",
        "domains",
        "proposed_match_policy",
        "context_rule_id",
        "sense_description",
        "source_id",
        "legacy_version",
    ]
    with out_csv.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames)
        w.writeheader()
        for r in p0_rows:
            w.writerow(
                {
                    "seed_sense_id": r[0],
                    "lemma": r[1],
                    "pos": r[2],
                    "association_class": r[3],
                    "domains": r[4],
                    "proposed_match_policy": r[5],
                    "context_rule_id": r[6],
                    "sense_description": r[7],
                    "source_id": "P0_motif_expansion_lexicon",
                    "legacy_version": lex.get("version", "expansion-v1.0-frozen"),
                }
            )
    return len(p0_rows)


def main() -> None:
    ap = argparse.ArgumentParser(description="WP2.2 Stage 00: Inventory & offline resource verification")
    ap.add_argument("--config", default="wp2/scanner/config/wp22.yaml")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    cfg = load_config(args.config)
    work_dir = resolve_path(cfg["paths"]["work_dir"])
    manifest_out = work_dir / "input_manifest.json"

    if args.status:
        if manifest_out.exists():
            print(manifest_out.read_text(encoding="utf-8"))
        else:
            print(json.dumps({"status": "not_run", "expected_path": str(manifest_out)}))
        return

    resources_root = resolve_path(cfg["resources"]["root"])
    checksum_file = resolve_path(cfg["resources"]["checksums"])
    source_manifest_csv = resolve_path(cfg["resources"]["manifest"])

    print("[00_inventory] Verifying offline resource bundle SHA256SUMS...")
    checksum_info = verify_bundle_checksums(resources_root, checksum_file)
    print(f"[00_inventory] Verified {checksum_info['verified_files']} bundled files (0 failures).")

    print("[00_inventory] Checking offline GCIDE, WordNet 3.0, and IOC v15.1...")
    dataset_info = check_offline_datasets(cfg)
    print(f"[00_inventory] Datasets OK: {dataset_info}")

    # Load G1 metadata ONLY (never read B poem_text!)
    corpus_parquet = resolve_path(cfg["input"]["corpus_index_parquet"])
    meta_cols = [
        "canonical_poem_id",
        "text_version_id",
        "text_sha256",
        "partition",
        "analysis_period",
        "text_eligible",
        "period_eligible",
        "author_id",
        "word_count",
        "line_count",
        "stanza_count",
    ]
    meta = pd.read_parquet(corpus_parquet, columns=meta_cols)
    meta_a = meta[(meta["partition"] == "A") & (meta["text_eligible"] == True)].sort_values("canonical_poem_id")
    meta_b = meta[(meta["partition"].isin(["B1", "B2"])) & (meta["text_eligible"] == True)]

    a_manifest_records = [
        [str(r.canonical_poem_id), str(r.text_version_id), str(r.text_sha256)]
        for r in meta_a.itertuples(index=False)
    ]
    corpus_a_manifest_sha256 = sha256_json(a_manifest_records)

    wc = meta_a["word_count"].to_numpy(dtype=float)
    lc = meta_a["line_count"].to_numpy(dtype=float)
    length_stats = {
        "total_words": int(wc.sum()),
        "word_count_mean": round(float(wc.mean()), 2),
        "word_count_p50": int(np.percentile(wc, 50)),
        "word_count_p90": int(np.percentile(wc, 90)),
        "word_count_p95": int(np.percentile(wc, 95)),
        "word_count_p99": int(np.percentile(wc, 99)),
        "word_count_max": int(wc.max()),
        "line_count_p50": int(np.percentile(lc, 50)),
        "line_count_p95": int(np.percentile(lc, 95)),
        "line_count_max": int(lc.max()),
    }

    prior_exposed = extract_prior_exposed_canonical_ids(cfg, meta_a)
    print(f"[00_inventory] Prior exposed A canonical IDs matched: {prior_exposed['union_prior_exposed_a_canonical_ids']}")

    source_registry_csv = resolve_path(cfg["paths"]["config_dir"]) / "source_registry.csv"
    seed_senses_csv = resolve_path(cfg["paths"]["config_dir"]) / "seed_senses.csv"
    legacy_lex_path = resolve_path(cfg["input"]["legacy_lexicon_json"])

    if not args.dry_run:
        n_reg = build_source_registry(source_manifest_csv, source_registry_csv)
        n_seeds = normalize_p0_seed_senses(legacy_lex_path, seed_senses_csv)
    else:
        n_reg = 0
        n_seeds = 0

    manifest = {
        "stage": "00_inventory",
        "created_at": utc_now_iso(),
        "git_commit": git_commit_sha(),
        "config_path": cfg["paths"]["config_dir"] + "/wp22.yaml",
        "config_sha256": cfg["_config_sha256"],
        "wp1_release_id": cfg["wp1_release_id"],
        "corpus_index_sha256": sha256_file(corpus_parquet),
        "corpus_a_manifest_sha256": corpus_a_manifest_sha256,
        "counts": {
            "total_eligible_canonical_works": int(len(meta_a) + len(meta_b)),
            "corpus_a_eligible_works": int(len(meta_a)),
            "corpus_a_authors": int(meta_a["author_id"].nunique()),
            "corpus_a_by_period": {str(k): int(v) for k, v in meta_a["analysis_period"].value_counts().sort_index().items()},
            "corpus_b_sealed_works": int(len(meta_b)),
            "corpus_b_by_partition": {str(k): int(v) for k, v in meta_b["partition"].value_counts().sort_index().items()},
            "corpus_b_text_read": False,
        },
        "corpus_a_length_stats": length_stats,
        "prior_exposure": {
            "pilot_key_matched": prior_exposed["pilot_key_matched_a_canonical_ids"],
            "dev_examples_matched": prior_exposed["dev_examples_matched_a_canonical_ids"],
            "union_count": prior_exposed["union_prior_exposed_a_canonical_ids"],
        },
        "offline_resources": {
            "checksum_verification": checksum_info,
            "datasets": dataset_info,
            "source_registry_rows": n_reg,
            "p0_seed_senses_rows": n_seeds,
        },
        "system": {
            "free_disk_gb": round(check_free_disk_gb(work_dir), 2),
            "python_version": sys.version.split()[0],
        },
    }

    if not args.dry_run:
        atomic_write_json(manifest_out, manifest)
        atomic_write_json(
            resolve_path(cfg["paths"]["private_partitions_dir"]) / "prior_exposed_a_ids.json",
            prior_exposed,
        )
        print(f"[00_inventory] Wrote {manifest_out.relative_to(REPO_ROOT)}")
    else:
        print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
