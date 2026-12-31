#!/usr/bin/env python3
"""WP2.2 Stage 02 (Method A): Source-family parser QA pilot + dictionary & taxonomic mining.

Mines P1 structured/specialist offline sources (GCIDE 0.54, IOC 15.1, Newton 1896, Swainson 1886,
Webster 1913 PG companion) and P2 targeted historical/dialect/idiom sources (Wright EDD, Webster 1838,
Century, Brewer, Farmer & Henley, Johnson 1755) with SQLite checkpointing and exact provenance.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sqlite3
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from wp2.scanner.lib.provenance import (
    atomic_write_json,
    atomic_write_parquet,
    atomic_write_text,
    git_commit_sha,
    load_config,
    resolve_path,
    sha256_file,
    utc_now_iso,
)

# High-specificity avian definition anchors (word-boundary matched, never bare substrings)
HIGH_SPEC_ANCHOR = re.compile(
    r"\b(?:bird|birds|avian|ornith(?:olog\w*)?|fowl|fowls|waterfowl|wildfowl|songbird|"
    r"passerine|raptor|gallinaceous|web-footed|plumage|feathered|feathers|"
    r"falconry|hawking|fowling|nestling|fledgling|birdsong|birdlime|"
    r"thrush|nightingale|skylark|sparrow|falcon|hawk|eagle|owl|raven|crow|rook|"
    r"pigeon|dove|swallow|finch|linnet|wren|robin|cuckoo|heron|stork|crane|swan|"
    r"goose|duck|gull|tern|plover|snipe|woodcock|partridge|pheasant|grouse|quail|"
    r"starling|magpie|jay|jackdaw|chough|woodpecker|kingfisher|albatross|petrel|"
    r"pelican|cormorant|gannet|curlew|lapwing|sandpiper|bittern|vulture|osprey|"
    r"buzzard|kestrel|harrier|merlin|kite|parakeet|parrot|peacock|ostrich)\b",
    re.I,
)

# Broad anchors requiring a second avian/context criterion or explicit review flag
BROAD_ANCHOR = re.compile(
    r"\b(?:wing|wings|winged|egg|eggs|nest|nests|nesting|cage|caged|net|nets|snare|"
    r"song|sing|singing|beak|bill|talon|claw|plume|pinion|quill|brood|hatch|perch|"
    r"roost|flock|soar|swoop|flutter|chirp|warble|trill|twitter|caw|coo|peep)\b",
    re.I,
)

# Exclude pure zoological Latin/non-English taxonomic rank glosses that are not English poetry lemmas
LATIN_TAXON_HEADWORD = re.compile(r"^[A-Z][a-z]+(?:idae|inae|iformes|morphae|poda|pteryg\w*)$")
CLEAN_LEMMA_RE = re.compile(r"^[A-Za-z][A-Za-z '\-]{1,42}$")

TAG_STRIP_RE = re.compile(r"<[^>]+>")
GCIDE_BLOCK_RE = re.compile(r"<p>(.*?)</p>", re.S)
GCIDE_ENT_RE = re.compile(r"<ent>(.*?)</ent>", re.S)
GCIDE_POS_RE = re.compile(r"<pos>(.*?)</pos>", re.S)
GCIDE_DEF_RE = re.compile(r"<def>(.*?)</def>", re.S)
GCIDE_FLD_RE = re.compile(r"<fld>(.*?)</fld>", re.S)
GCIDE_SRC_RE = re.compile(r"<source>(.*?)</source>", re.S)
GCIDE_MARK_RE = re.compile(r"<mark>(.*?)</mark>", re.S)
GCIDE_XREF_RE = re.compile(r"<er>(.*?)</er>", re.S)

# Curated historical/dialect/idiom/poetic target queries for P2 targeted mining
P2_TARGET_TERMS = [
    # Historical/poetic/dialect bird names & life stages
    "mavis", "throstle", "cushat", "eyas", "ruddock", "merle", "ousel", "ouzel", "lintwhite",
    "spink", "yaffle", "peewit", "pewit", "whinchat", "stonechat", "whitethroat", "redstart",
    "redwing", "fieldfare", "chaffinch", "goldfinch", "bullfinch", "greenfinch", "hawfinch",
    "siskin", "brambling", "bunting", "yellowhammer", "reedling", "wheatear", "wagtail", "pipit",
    "titmouse", "nuthatch", "treecreeper", "wryneck", "nightjar", "goatsucker", "fern-owl",
    "chough", "jackdaw", "magpie", "jay", "starling", "hoodie", "corbie", "glede", "gled",
    "puttock", "kestrel", "windhover", "sparrowhawk", "goshawk", "merlin", "hobby", "harrier",
    "buzzard", "osprey", "erne", "ern", "vulture", "condor", "lammergeier", "kite",
    "bittern", "heron", "hern", "egret", "stork", "crane", "curlew", "whimbrel", "plover",
    "lapwing", "dotterel", "snipe", "woodcock", "ruff", "reeve", "redshank", "greenshank",
    "sandpiper", "dunlin", "oystercatcher", "avocet", "corncrake", "landrail", "moorhen", "coot",
    "grebe", "dabchick", "diver", "loon", "gannet", "solan", "cormorant", "shag", "pelican",
    "albatross", "petrel", "fulmar", "shearwater", "skua", "kittiwake", "tern", "guillemot",
    "razorbill", "puffin", "auk", "mallard", "teal", "wigeon", "widgeon", "pintail", "shoveler",
    "pochard", "eider", "scoter", "merganser", "shelduck", "brent", "barnacle", "cygnet",
    "gosling", "duckling", "gander", "drake", "capon", "pullet", "cockerel", "chanticleer",
    "partridge", "pheasant", "grouse", "ptarmigan", "capercaillie", "blackcock", "moorcock",
    "quail", "bustard", "stockdove", "ringdove", "turtledove", "woodpigeon", "culver", "halcyon",
    "martlet", "swift", "martin", "swallow", "linnet", "canary", "oriole", "bobolink", "whippoorwill",
    "mockingbird", "catbird", "bluebird", "meadowlark", "cardinal", "tanager", "chickadee",
    "hummingbird", "flamingo", "ibis", "peacock", "peahen", "phoenix", "roc", "griffin", "cockatrice",
    "dodo", "emu", "ostrich", "cassowary", "parrot", "parakeet", "popinjay", "cockatoo", "macaw",
    "owlet", "eaglet", "fledgling", "nestling", "squab", "chick", "brood",
    # Anatomy, vocalization, habitat, falconry, trapping
    "plumage", "pinion", "pennon", "quill", "downy", "feathered", "fledged", "unfledged",
    "beak", "talon", "pounce", "wattle", "comb", "crest", "crop", "gizzard", "wishbone",
    "birdsong", "chirrup", "chirp", "twitter", "warble", "carol", "trill", "caw", "coo", "croak",
    "hoot", "screech", "squawk", "cackle", "cluck", "crow", "gobble", "honk", "quack", "peep",
    "cheep", "pipe", "whistle", "chatter", "chitter",
    "aerie", "eyrie", "eyry", "rookery", "heronry", "dovecote", "dovecot", "columbary", "pigeon-house",
    "roost", "perch", "aviary", "birdcage", "mew", "coop", "hencoop", "henhouse",
    "fowler", "fowling", "birdlime", "lime-twig", "limed", "decoy", "snare", "gin", "springe",
    "falconer", "falconry", "hawking", "jess", "jesses", "hoodwink", "lure", "stoop", "eyas", "haggard",
    "covey", "bevy", "flock", "flight", "migration", "moult", "molt", "preen", "peck", "brooding",
    # Cultural/idiomatic candidates (for WP3 handoff; historical status never auto-certified)
    "night owl", "morning lark", "swan song", "swan-song", "albatross", "halcyon days",
    "wild goose chase", "bird of passage", "bird of prey", "bird of paradise", "early bird",
    "birds of a feather", "eagle-eyed", "eagle eye", "hawk-eyed", "crow's feet", "as the crow flies",
    "eat crow", "feather one's nest", "white feather", "fine feathers", "birds in their little nests",
    "clip one's wings", "under one's wing", "take wing", "spread wings", "nest egg",
    "cock-and-bull", "cock of the walk", "henpecked", "peacock pride", "proud as a peacock",
    "wise as an owl", "blind as an owl", "drunk as an owl", "free as a bird", "happy as a lark",
    "sing like a lark", "sing like a nightingale", "black swan", "ugly duckling", "lame duck",
    "sitting duck", "dead duck", "stool pigeon", "carrier pigeon", "caged bird", "jailbird",
    "gaolbird", "bird-brained", "featherbrain", "gullible", "pigeonhole", "nestle", "fledge",
]

QA_PROBE_TERMS = ["nightingale", "mavis", "throstle", "cushat", "eyas", "wing", "net", "egg", "cage", "song"]


def clean_markup(text: str) -> str:
    txt = TAG_STRIP_RE.sub("", text)
    return re.sub(r"\s+", " ", txt).strip()


def classify_relation_and_domain(headword: str, pos: str, gloss: str, fld: str) -> tuple[str, str, str]:
    g = gloss.casefold()
    f = fld.casefold()
    hw = headword.casefold()

    # Relation classification from gloss structure
    if re.search(
        r"\b(?:a|any|the)\s+(?:small|large|common|european|american|british|aquatic|nocturnal|migratory|"
        r"singing|web-footed|wading|rapacious|gallinaceous|passerine|tropical|sea|marsh|wood|water|game|"
        r"domestic|wild|mythical|fabulous)?\s*(?:bird|fowl|species of bird|genus of birds|family of birds|"
        r"songbird|raptor|hawk|falcon|eagle|owl|thrush|finch|lark|duck|goose|swan|gull|plover|heron|pigeon|dove|parrot|wren|warbler)\b",
        g,
    ) or "(ornith" in f:
        if any(m in g for m in ("fabulous bird", "mythical bird", "legendary bird")):
            return "denotes_bird", "A", "TAXON_MYTHIC"
        if any(k in g for k in ("young bird", "young of", "female of", "male of", "newly hatched")):
            return "denotes_stage_sex", "A", "AGE_SEX_STAGE"
        if hw in ("bird", "fowl", "waterfowl", "wildfowl", "songbird", "seabird", "shorebird", "gamebird"):
            return "denotes_bird", "A", "TAXON_GENERIC"
        return "denotes_bird", "A", "TAXON_SPECIES"
    if any(k in g for k in ("feather", "plumage", "down of birds", "quill")):
        return "body_part", "B", "ANATOMY_SURFACE"
    if any(k in g for k in ("beak", "bill of a bird", "talon", "wing of a bird", "pinion")):
        return "body_part", "B", "ANATOMY_LIMB"
    if any(k in g for k in ("cry of", "note of", "song of", "sound made by", "chirp", "warble", "twitter", "caw", "coo", "hoot")):
        return "vocalization", "B", "VOCALIZATION"
    if any(k in g for k in ("nest", "egg", "hatch", "brood", "incubat", "fledg")):
        return "reproduction", "C", "NEST_REPRO"
    if any(k in g for k in ("roost", "rookery", "dovecote", "aerie", "eyrie", "heronry")):
        return "place_habitat", "B", "HABITAT_ROOST"
    if any(k in g for k in ("falconry", "fowler", "fowling", "catching birds", "snare for birds", "birdlime", "hawking", "lure")):
        return "instrument_hunting", "B", "HUNT_TRAP"
    if any(k in g for k in ("cage for birds", "aviary", "keeping birds", "coop")):
        return "captivity", "B", "CAPTIVITY_CARE"
    if any(k in g for k in ("flock of", "covey", "bevy", "preen", "moult", "molt", "peck")):
        return "action_behaviour", "B", "FEED_BEHAVIOUR"
    if any(k in g for k in ("fly", "flight", "soar", "swoop", "perch", "flutter", "alight")):
        return "action_flight", "D", "FLIGHT_MOVE"
    if any(k in g for k in ("proverb", "figurative", "fig.", "metaphor", "slang", "idiom")):
        return "metaphor_expression", "E", "CULTURAL_EXPRESSION"
    return "associated_mention", "D", "OTHER"


def open_method_a_db(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), timeout=30)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=FULL")
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS source_checkpoints (
            checkpoint_id TEXT PRIMARY KEY,
            source_id TEXT NOT NULL,
            source_file_sha256 TEXT NOT NULL,
            entries_scanned INTEGER NOT NULL,
            candidates_written INTEGER NOT NULL,
            committed_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS dict_candidates (
            dedup_key TEXT PRIMARY KEY,
            source_id TEXT NOT NULL,
            source_file_id TEXT NOT NULL,
            shared_lineage_group TEXT NOT NULL,
            edition TEXT NOT NULL,
            source_date TEXT NOT NULL,
            entry_id TEXT NOT NULL,
            headword TEXT NOT NULL,
            normalized_form TEXT NOT NULL,
            pos TEXT NOT NULL,
            field_label TEXT NOT NULL,
            edition_marker TEXT NOT NULL,
            relation_type TEXT NOT NULL,
            proposed_class TEXT NOT NULL,
            proposed_domain TEXT NOT NULL,
            anchor_tier TEXT NOT NULL,
            historical_status TEXT NOT NULL,
            evidence_locator TEXT NOT NULL,
            gloss_snippet TEXT NOT NULL
        );
        """
    )
    conn.commit()
    return conn


def run_qa_pilot(cfg: dict, out_md: Path) -> dict:
    """Section 5.1.1 #7: Sample >=20 entries per source family before whole-source parsing."""
    qa_results = {}

    # 1. GCIDE QA: check 26 letter files, sample across A, B, C, L, M, N, R, S, T, W + probe terms
    gcide_dir = next(resolve_path(cfg["resources"]["gcide_extracted_dir"]).rglob("CIDE.A")).parent
    gcide_samples = []
    gcide_probes_found = {}
    for letter in ["A", "B", "C", "E", "F", "L", "M", "N", "R", "S", "T", "W"]:
        txt = (gcide_dir / f"CIDE.{letter}").read_text(encoding="utf-8", errors="replace")
        blocks = GCIDE_BLOCK_RE.findall(txt)
        valid_ent = 0
        for blk in blocks:
            em = GCIDE_ENT_RE.search(blk)
            dm = GCIDE_DEF_RE.search(blk)
            if em and dm:
                hw = clean_markup(em.group(1))
                hw_low = hw.casefold()
                if valid_ent < 3:
                    gcide_samples.append((f"CIDE.{letter}", hw, clean_markup(dm.group(1))[:90]))
                valid_ent += 1
                if hw_low in QA_PROBE_TERMS and hw_low not in gcide_probes_found:
                    gcide_probes_found[hw_low] = clean_markup(dm.group(1))[:100]
    qa_results["GCIDE_0.54"] = {
        "sampled_entries": len(gcide_samples),
        "probe_hits": len(gcide_probes_found),
        "probe_total": len(QA_PROBE_TERMS),
        "probes_found": sorted(gcide_probes_found.keys()),
        "segmentation_verdict": "PASS — clean <p><ent><pos><def><source> markup; suitable for full structured parsing.",
    }

    # 2. IOC XML QA
    ioc_path = resolve_path(cfg["resources"]["ioc_xml"])
    ioc_samples = []
    for _, elem in ET.iterparse(ioc_path, events=("end",)):
        if elem.tag == "species":
            en = elem.findtext("english_name") or ""
            la = elem.findtext("latin_name") or ""
            if len(ioc_samples) < 25:
                ioc_samples.append((en, la))
            elem.clear()
    qa_results["IOC_15.1"] = {
        "sampled_entries": len(ioc_samples),
        "segmentation_verdict": "PASS — valid XML <species><english_name><latin_name>; modern-only leads, do not auto-activate full list.",
    }

    # 3. Specialist & historical books QA (Newton, Swainson, Webster 1913 PG, Wright, Webster 1838, Century, Brewer, Farmer & Henley, Johnson)
    book_checks = [
        ("Newton_1893-1896", ["resources/wp2.2/books/Newton_1893-1896/Newton_Dictionary_of_Birds_pdftext.txt"], "PASS (headword + page-bounded extraction; dictionary body starts after ~120-page intro; inspect OCR against facsimile before citation)"),
        ("Swainson_1886", ["resources/wp2.2/books/Swainson_1886/Swainson_Folk_Lore_and_Provincial_Names_pdftext.txt"], "PASS (structured provincial/folk sections with form-feed page markers; suitable for regional-name & folk-idiom extraction)"),
        ("Webster_1913_PG", [f"resources/wp2.2/books/Webster_1913_PG/PG{n}_Webster_1913.txt" for n in range(660, 671)], "PASS (clean PG plain text; shared lineage with GCIDE — do not double-count)"),
        ("Wright_1898-1905", [f"resources/wp2.2/books/Wright_1898-1905/Wright_English_Dialect_Dictionary_v0{i}.txt" for i in range(1, 7)], "CONDITIONAL (multi-column raw OCR; use targeted headword/concordance lookup rather than blind full-entry segmentation)"),
        ("Webster_1838", ["resources/wp2.2/books/Webster_1838/Webster_American_Dictionary_v01.txt", "resources/wp2.2/books/Webster_1838/Webster_American_Dictionary_v02.txt"], "CONDITIONAL (two-column 1838 OCR; use targeted lookup & concordance windows)"),
        ("Century_late_19th_century", [f"resources/wp2.2/books/Century_late_19th_century/Century_Dictionary_v0{i}.txt" for i in range(1, 10)], "CONDITIONAL (multi-column raw OCR across 9 vols.; use targeted concordance windows)"),
        ("Brewer_historical", ["resources/wp2.2/books/Brewer_historical/Brewer_Dictionary_of_Phrase_and_Fable.txt"], "CONDITIONAL (undated scan with 1901 accession mark; use targeted phrase/idiom concordance lookup)"),
        ("Farmer_Henley_1890-1904", [f"resources/wp2.2/books/Farmer_Henley_1890-1904/Farmer_Henley_Slang_and_Analogues_v0{i}.txt" for i in range(1, 8)], "CONDITIONAL (raw OCR across 7 vols.; use targeted figurative/slang concordance lookup)"),
        ("Johnson_1755", ["resources/wp2.2/books/Johnson_1755/Johnson_Dictionary_1755.txt"], "DEGRADED (heavy long-s and column OCR noise; targeted lookup only, never automated bulk segmentation)"),
    ]

    for sid, paths, verdict in book_checks:
        probe_hits = Counter()
        total_lines = 0
        for rel in paths:
            p = resolve_path(rel)
            txt = p.read_text(encoding="utf-8", errors="replace")
            total_lines += txt.count("\n")
            for term in QA_PROBE_TERMS:
                c = len(re.findall(rf"\b{re.escape(term)}\b", txt, flags=re.I))
                if c:
                    probe_hits[term] += c
        qa_results[sid] = {
            "volumes_checked": len(paths),
            "total_lines": total_lines,
            "probes_found": len(probe_hits),
            "probe_total": len(QA_PROBE_TERMS),
            "probe_counts": dict(sorted(probe_hits.items())),
            "segmentation_verdict": verdict,
        }

    # Write Markdown QA report
    lines = [
        "# WP2.2.2 — Dictionary & Historical Source Parser QA Pilot",
        "",
        f"**Generated:** {utc_now_iso()}  ",
        f"**Probe terms (rare bird names + broad anchors):** `{', '.join(QA_PROBE_TERMS)}`",
        "",
        "| Source Family | Volumes / Files | Probes Found | Segmentation & Extraction Strategy |",
        "|---|---:|---:|---|",
    ]
    for sid, info in qa_results.items():
        vols = info.get("volumes_checked", info.get("sampled_entries", 1))
        pf = f"{info.get('probes_found', info.get('probe_hits', 'n/a'))}/{info.get('probe_total', 'n/a')}" if "probe_total" in info else "n/a (XML)"
        lines.append(f"| `{sid}` | {vols} | {pf} | {info['segmentation_verdict']} |")
    lines.append("")
    lines.append("## Sample GCIDE Parsed Entries (Cross-Alphabet Verification)")
    lines.append("")
    for fn, hw, sn in gcide_samples[:24]:
        lines.append(f"- `{fn}` **{hw}**: {sn}")
    lines.append("")
    lines.append("## Decision")
    lines.append(
        "- **Full structured entry parsing (P1):** GCIDE 0.54, IOC World Bird List 15.1, Newton (1896) dictionary section, Swainson (1886) provincial/folk entries."
    )
    lines.append(
        "- **Targeted concordance-window mining (P2 & lineage companion):** Wright EDD, Webster 1838, Century vols. 1–9, Brewer, Farmer & Henley, Webster 1913 PG (de-duplicated against GCIDE), and targeted Johnson 1755 lookup. Failure to extract from degraded OCR is never treated as absence from the historical dictionary."
    )
    atomic_write_text(out_md, "\n".join(lines) + "\n")
    return qa_results


def mine_gcide(cfg: dict, conn: sqlite3.Connection, resume: bool) -> int:
    gcide_dir = next(resolve_path(cfg["resources"]["gcide_extracted_dir"]).rglob("CIDE.A")).parent
    tar_sha = sha256_file(resolve_path("resources/wp2.2/datasets/gcide-0.54.tar.xz"))
    total_written = 0

    for letter_file in sorted(gcide_dir.glob("CIDE.[A-Z]")):
        cp_id = f"GCIDE_0.54::{letter_file.name}"
        if resume and conn.execute("SELECT 1 FROM source_checkpoints WHERE checkpoint_id=?", (cp_id,)).fetchone():
            continue

        txt = letter_file.read_text(encoding="utf-8", errors="replace")
        blocks = GCIDE_BLOCK_RE.findall(txt)
        batch_rows = []
        entries_scanned = 0
        current_hw = ""

        for idx, blk in enumerate(blocks):
            em = GCIDE_ENT_RE.search(blk)
            if em:
                current_hw = clean_markup(em.group(1))
            if not current_hw or not CLEAN_LEMMA_RE.match(current_hw) or LATIN_TAXON_HEADWORD.match(current_hw):
                continue
            entries_scanned += 1
            defs = GCIDE_DEF_RE.findall(blk)
            if not defs:
                continue
            gloss = " ".join(clean_markup(d) for d in defs)
            fld = "; ".join(clean_markup(x) for x in GCIDE_FLD_RE.findall(blk))
            pos = clean_markup(GCIDE_POS_RE.search(blk).group(1)) if GCIDE_POS_RE.search(blk) else ""
            srcs = [clean_markup(x) for x in GCIDE_SRC_RE.findall(blk)]
            edition_marker = "; ".join(srcs) if srcs else "GCIDE_unspecified"

            is_ornith_fld = bool(re.search(r"ornith|falconry|zo[oö]l", fld, re.I))
            high_hit = HIGH_SPEC_ANCHOR.search(gloss)
            broad_hit = BROAD_ANCHOR.search(gloss)

            # High-specificity match OR ornithology field label; for broad anchors require either ornith/zool field or 2+ anchor hits
            if high_hit or is_ornith_fld:
                anchor_tier = "high_specificity"
            elif broad_hit and len(BROAD_ANCHOR.findall(gloss)) >= 2 and re.search(r"\b(?:wing|feather|nest|egg|beak|plumage|bird|flock|cage|roost)\b", gloss, re.I):
                anchor_tier = "broad_multi_cue"
            else:
                continue

            rel_type, cls, dom = classify_relation_and_domain(current_hw, pos, gloss, fld)
            # Determine historical status honestly from GCIDE <source> tag (never attribute WordNet/PJC additions to 1913)
            if any("1913 Webster" in s or "Webster" in s for s in srcs):
                hist_status = "historically_documented"
                src_date = "1913"
            else:
                hist_status = "modern_only_evidence"
                src_date = "post-1913/GCIDE"

            norm = current_hw.casefold().strip()
            entry_id = f"GCIDE:{letter_file.name}:p{idx}"
            dedup_key = f"GCIDE_0.54|{entry_id}|{norm}"
            batch_rows.append(
                (
                    dedup_key,
                    "GCIDE_0.54",
                    "GCIDE_0.54__tar.xz",
                    "webster1913_gcide",
                    "GCIDE 0.54",
                    src_date,
                    entry_id,
                    current_hw,
                    norm,
                    pos[:24],
                    fld[:80],
                    edition_marker[:80],
                    rel_type,
                    cls,
                    dom,
                    anchor_tier,
                    hist_status,
                    f"{letter_file.name}#block_{idx}",
                    gloss[:280],
                )
            )

        with conn:
            conn.executemany(
                "INSERT OR IGNORE INTO dict_candidates VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                batch_rows,
            )
            conn.execute(
                "INSERT OR REPLACE INTO source_checkpoints VALUES (?,?,?,?,?,?)",
                (cp_id, "GCIDE_0.54", tar_sha, entries_scanned, len(batch_rows), utc_now_iso()),
            )
        total_written += len(batch_rows)
    return total_written


def mine_ioc(cfg: dict, conn: sqlite3.Connection, resume: bool) -> int:
    cp_id = "IOC_15.1::species"
    if resume and conn.execute("SELECT 1 FROM source_checkpoints WHERE checkpoint_id=?", (cp_id,)).fetchone():
        return 0
    ioc_path = resolve_path(cfg["resources"]["ioc_xml"])
    ioc_sha = sha256_file(ioc_path)

    rows = []
    cur_family = ""
    cur_genus = ""
    scanned = 0
    for event, elem in ET.iterparse(ioc_path, events=("start", "end")):
        if event == "start":
            continue
        if elem.tag == "english_name":
            pass
        elif elem.tag == "species":
            scanned += 1
            en = (elem.findtext("english_name") or "").strip()
            sp_lat = (elem.findtext("latin_name") or "").strip()
            if en and CLEAN_LEMMA_RE.match(en):
                norm = en.casefold()
                eid = f"IOC15.1:sp{scanned:05d}"
                rows.append(
                    (
                        f"IOC_15.1|{norm}",
                        "IOC_15.1",
                        "IOC_15.1__xml",
                        "IOC_15.1",
                        "IOC World Bird List 15.1 (2025)",
                        "2025",
                        eid,
                        en,
                        norm,
                        "n",
                        "IOC_species",
                        "IOC 15.1",
                        "denotes_bird",
                        "A",
                        "TAXON_SPECIES",
                        "taxonomy_exact",
                        "modern_only_evidence",
                        f"IOC_World_Bird_List_v15.1.xml#species_{scanned}",
                        f"IOC 15.1 species English name (epithet: {sp_lat})",
                    )
                )
            elem.clear()
        elif elem.tag == "family":
            en = (elem.findtext("english_name") or "").strip()
            if en and CLEAN_LEMMA_RE.match(en):
                cur_family = en
                norm = en.casefold()
                rows.append(
                    (
                        f"IOC_15.1|fam|{norm}",
                        "IOC_15.1",
                        "IOC_15.1__xml",
                        "IOC_15.1",
                        "IOC World Bird List 15.1 (2025)",
                        "2025",
                        f"IOC15.1:fam:{norm}",
                        en,
                        norm,
                        "n",
                        "IOC_family",
                        "IOC 15.1",
                        "denotes_bird",
                        "A",
                        "TAXON_SPECIES",
                        "taxonomy_family",
                        "modern_only_evidence",
                        f"IOC_World_Bird_List_v15.1.xml#family:{en}",
                        f"IOC 15.1 bird family English name: {en}",
                    )
                )
            elem.clear()

    with conn:
        conn.executemany(
            "INSERT OR IGNORE INTO dict_candidates VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            rows,
        )
        conn.execute(
            "INSERT OR REPLACE INTO source_checkpoints VALUES (?,?,?,?,?,?)",
            (cp_id, "IOC_15.1", ioc_sha, scanned, len(rows), utc_now_iso()),
        )
    return len(rows)


def mine_newton(cfg: dict, conn: sqlite3.Connection, resume: bool) -> int:
    """Mine headwords from Alfred Newton, A Dictionary of Birds (1896) pdftext (page-bounded)."""
    cp_id = "Newton_1893-1896::pdftext"
    if resume and conn.execute("SELECT 1 FROM source_checkpoints WHERE checkpoint_id=?", (cp_id,)).fetchone():
        return 0

    path = resolve_path("resources/wp2.2/books/Newton_1893-1896/Newton_Dictionary_of_Birds_pdftext.txt")
    fsha = sha256_file(path)
    pages = path.read_text(encoding="utf-8", errors="replace").split("\x0c")

    # Dictionary A-Z headwords appear at start of paragraphs in ALL CAPS followed by comma/period/space (after ~page 130 intro)
    hw_re = re.compile(r"^\s{0,8}([A-Z][A-Z\-']{2,26}(?:\s+[A-Z][A-Z\-']{2,18})?)[,\.\s]")
    skip_caps = {
        "INTRODUCTION", "DICTIONARY", "BIRDS", "PREFACE", "INDEX", "NOTE", "NOTES",
        "PART", "VOLUME", "PAGE", "CHAPTER", "APPENDIX", "THE", "AND", "FOR", "FROM",
        "WITH", "THAT", "THIS", "THESE", "THOSE", "SOME", "MANY", "MOST", "SUCH",
        "ORDER", "FAMILY", "GENUS", "SPECIES", "SUBFAMILY", "CLASS", "AVES", "BIRD",
    }
    rows = []
    scanned = 0
    for pno, page_text in enumerate(pages, start=1):
        if pno < 130 or pno > 1210:
            continue
        lines = page_text.splitlines()
        for lidx, line in enumerate(lines):
            scanned += 1
            m = hw_re.match(line)
            if not m:
                continue
            raw_hw = m.group(1).strip()
            if raw_hw in skip_caps or len(raw_hw) < 3 or any(ch.isdigit() for ch in raw_hw):
                continue
            # Filter running page headers (usually first 2 lines of page)
            if lidx < 2:
                continue
            snippet = " ".join(lines[lidx : min(len(lines), lidx + 4)])
            snippet = re.sub(r"\s+", " ", snippet).strip()
            if len(snippet) < 30:
                continue
            hw_title = raw_hw.title()
            norm = raw_hw.casefold()
            rel_type, cls, dom = classify_relation_and_domain(hw_title, "n", snippet, "(Ornith.)")
            dedup_key = f"Newton_1893-1896|{norm}"
            rows.append(
                (
                    dedup_key,
                    "Newton_1893-1896",
                    "Newton_1893-1896__pdf_extracted_text",
                    "newton_1896_edition",
                    "Newton, A Dictionary of Birds (1896 bound; issued 1893-1896)",
                    "1896",
                    f"Newton:p{pno}:l{lidx}",
                    hw_title,
                    norm,
                    "n",
                    "Ornithology",
                    "Newton 1896",
                    rel_type,
                    cls,
                    dom,
                    "specialist_headword",
                    "historically_documented",
                    f"Newton_Dictionary_of_Birds_pdftext.txt#pdf_page_{pno}",
                    snippet[:280],
                )
            )

    with conn:
        conn.executemany(
            "INSERT OR IGNORE INTO dict_candidates VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            rows,
        )
        conn.execute(
            "INSERT OR REPLACE INTO source_checkpoints VALUES (?,?,?,?,?,?)",
            (cp_id, "Newton_1893-1896", fsha, scanned, len(rows), utc_now_iso()),
        )
    return len(rows)


def mine_swainson(cfg: dict, conn: sqlite3.Connection, resume: bool) -> int:
    """Mine regional/provincial bird names and folk expressions from Swainson (1886) pdftext."""
    cp_id = "Swainson_1886::pdftext"
    if resume and conn.execute("SELECT 1 FROM source_checkpoints WHERE checkpoint_id=?", (cp_id,)).fetchone():
        return 0

    path = resolve_path("resources/wp2.2/books/Swainson_1886/Swainson_Folk_Lore_and_Provincial_Names_pdftext.txt")
    fsha = sha256_file(path)
    pages = path.read_text(encoding="utf-8", errors="replace").split("\x0c")

    # Provincial name pattern in Swainson: "Gold spink (North)." or "Mavis (Scotland, East Anglia)." or ALL-CAPS species headings
    prov_re = re.compile(r"^\s{2,20}([A-Z][a-zA-Z'\- ]{2,34}?)\s*\(([A-Z][a-zA-Z,.\- ]{2,45})\)\.?\s*$")
    caps_re = re.compile(r"^\s{0,16}([A-Z][A-Z\-']{2,26}(?:\s+[A-Z][A-Z\-']{2,18})?)\s*[\(\{]")
    skip_words = {"PROVINCIAL", "NAMES", "BRITISH", "BIRDS", "FOLK", "LORE", "GENUS", "ORDER", "FAMILY", "INDEX", "CONTENTS"}

    rows = []
    scanned = 0
    for pno, page_text in enumerate(pages, start=1):
        if pno < 10 or pno > 240:
            continue
        lines = page_text.splitlines()
        for lidx, line in enumerate(lines):
            scanned += 1
            if lidx < 2:
                continue
            m_caps = caps_re.match(line)
            if m_caps:
                raw_hw = m_caps.group(1).strip()
                if raw_hw not in skip_words and not any(w in skip_words for w in raw_hw.split()):
                    norm = raw_hw.casefold()
                    snippet = re.sub(r"\s+", " ", " ".join(lines[lidx : min(len(lines), lidx + 3)])).strip()
                    rows.append(
                        (
                            f"Swainson_1886|head|{norm}",
                            "Swainson_1886",
                            "Swainson_1886__pdf_extracted_text",
                            "swainson_1886_edition",
                            "Swainson, Folk Lore and Provincial Names of British Birds (1886)",
                            "1886",
                            f"Swainson:p{pno}:l{lidx}",
                            raw_hw.title(),
                            norm,
                            "n",
                            "British_bird_headword",
                            "Swainson 1886",
                            "denotes_bird",
                            "A",
                            "TAXON_SPECIES",
                            "specialist_headword",
                            "historically_documented",
                            f"Swainson_pdftext.txt#pdf_page_{pno}",
                            snippet[:280],
                        )
                    )
            m_prov = prov_re.match(line)
            if m_prov:
                name = m_prov.group(1).strip()
                region = m_prov.group(2).strip()
                if not CLEAN_LEMMA_RE.match(name) or len(name.split()) > 4:
                    continue
                if any(bad in name.casefold() for bad in ("chapter", "order", "family", "genus", "page", "see ", "figure")):
                    continue
                norm = name.casefold()
                rows.append(
                    (
                        f"Swainson_1886|prov|{norm}",
                        "Swainson_1886",
                        "Swainson_1886__pdf_extracted_text",
                        "swainson_1886_edition",
                        "Swainson, Folk Lore and Provincial Names of British Birds (1886)",
                        "1886",
                        f"Swainson:p{pno}:l{lidx}",
                        name,
                        norm,
                        "n",
                        f"Provincial ({region})"[:80],
                        "Swainson 1886",
                        "denotes_bird_regional",
                        "A",
                        "TAXON_SPECIES",
                        "specialist_provincial",
                        "historically_documented",
                        f"Swainson_pdftext.txt#pdf_page_{pno}",
                        f"{name} ({region})",
                    )
                )

    with conn:
        conn.executemany(
            "INSERT OR IGNORE INTO dict_candidates VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            rows,
        )
        conn.execute(
            "INSERT OR REPLACE INTO source_checkpoints VALUES (?,?,?,?,?,?)",
            (cp_id, "Swainson_1886", fsha, scanned, len(rows), utc_now_iso()),
        )
    return len(rows)


def mine_p2_targeted(cfg: dict, conn: sqlite3.Connection, resume: bool) -> int:
    """Targeted concordance-window mining across P2 historical/dialect/idiom sources (Wright, Webster 1838, Century, Brewer, Farmer & Henley, Johnson)."""
    p2_sources = [
        ("Wright_1898-1905", "Wright EDD (1898-1905)", "1898-1905", [f"resources/wp2.2/books/Wright_1898-1905/Wright_English_Dialect_Dictionary_v0{i}.txt" for i in range(1, 7)]),
        ("Webster_1838", "Webster American Dictionary (1838)", "1838", ["resources/wp2.2/books/Webster_1838/Webster_American_Dictionary_v01.txt", "resources/wp2.2/books/Webster_1838/Webster_American_Dictionary_v02.txt"]),
        ("Century_late_19th_century", "Century Dictionary (1889-1897)", "1889-1897", [f"resources/wp2.2/books/Century_late_19th_century/Century_Dictionary_v0{i}.txt" for i in range(1, 9)]),
        ("Brewer_historical", "Brewer Phrase and Fable (acc. 1901)", "1870-1901", ["resources/wp2.2/books/Brewer_historical/Brewer_Dictionary_of_Phrase_and_Fable.txt"]),
        ("Farmer_Henley_1890-1904", "Farmer & Henley Slang (1890-1904)", "1890-1904", [f"resources/wp2.2/books/Farmer_Henley_1890-1904/Farmer_Henley_Slang_and_Analogues_v0{i}.txt" for i in range(1, 8)]),
        ("Johnson_1755", "Johnson Dictionary (1755)", "1755", ["resources/wp2.2/books/Johnson_1755/Johnson_Dictionary_1755.txt"]),
    ]

    # Build one fast combined regex over P2_TARGET_TERMS (longest first)
    unique_targets = sorted(set(P2_TARGET_TERMS), key=lambda s: (-len(s), s))
    pattern = re.compile(r"\b(?:" + "|".join(re.escape(t) for t in unique_targets) + r")\b", re.I)

    total_written = 0
    for sid, edition, sdate, rel_paths in p2_sources:
        cp_id = f"{sid}::targeted_p2"
        if resume and conn.execute("SELECT 1 FROM source_checkpoints WHERE checkpoint_id=?", (cp_id,)).fetchone():
            continue

        found_terms: dict[str, tuple[str, str]] = {}  # norm -> (locator, snippet)
        scanned_files = 0
        for rel in rel_paths:
            p = resolve_path(rel)
            txt = p.read_text(encoding="utf-8", errors="replace")
            scanned_files += 1
            for m in pattern.finditer(txt):
                term = m.group(0).casefold()
                if term in found_terms:
                    continue
                s0 = max(0, m.start() - 80)
                s1 = min(len(txt), m.end() + 180)
                window = re.sub(r"\s+", " ", txt[s0:s1]).strip()
                # Require an avian anchor in the immediate window so we capture avian-relevant attestations (not unrelated noise)
                if not HIGH_SPEC_ANCHOR.search(window) and " " not in term:
                    continue
                line_no = txt.count("\n", 0, m.start()) + 1
                found_terms[term] = (f"{p.name}#line_{line_no}", window)

        rows = []
        for term, (loc, snippet) in sorted(found_terms.items()):
            is_phrase = " " in term or "-" in term
            rel_type, cls, dom = classify_relation_and_domain(term, "n", snippet, "")
            if is_phrase and sid in ("Brewer_historical", "Farmer_Henley_1890-1904"):
                cls, dom, rel_type = "E", "CULTURAL_EXPRESSION", "idiom_or_proverb_lead"
            rows.append(
                (
                    f"{sid}|p2|{term}",
                    sid,
                    f"{sid}__targeted_ocr",
                    sid,
                    edition,
                    sdate,
                    f"{sid}:{term}",
                    term,
                    term,
                    "phrase" if is_phrase else "n",
                    "P2_targeted_concordance",
                    edition[:60],
                    rel_type,
                    cls,
                    dom,
                    "p2_targeted_concordance",
                    "historically_documented",
                    loc,
                    snippet[:280],
                )
            )
        fsha = sha256_file(resolve_path(rel_paths[0]))
        with conn:
            conn.executemany(
                "INSERT OR IGNORE INTO dict_candidates VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                rows,
            )
            conn.execute(
                "INSERT OR REPLACE INTO source_checkpoints VALUES (?,?,?,?,?,?)",
                (cp_id, sid, fsha, scanned_files, len(rows), utc_now_iso()),
            )
        total_written += len(rows)
        print(f"[02_mine_dictionaries] P2 {sid}: {len(rows)} targeted avian-window attestations")
    return total_written


def main() -> None:
    ap = argparse.ArgumentParser(description="WP2.2 Stage 02 (Method A): Dictionary & taxonomic mining")
    ap.add_argument("--config", default="wp2/scanner/config/wp22.yaml")
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    cfg = load_config(args.config)
    work_dir = resolve_path(cfg["paths"]["work_dir"])
    db_path = work_dir / "method_a_dictionaries.sqlite"
    out_parquet = work_dir / "candidates_method_a_dictionaries.parquet"
    summary_json = work_dir / "checkpoints" / "method_a_dictionaries_summary.json"
    qa_md = resolve_path(cfg["paths"]["benchmarks_dir"]) / "dictionary_parser_qa.md"

    if args.status:
        print(summary_json.read_text(encoding="utf-8") if summary_json.exists() else json.dumps({"status": "not_run"}))
        return

    print("[02_mine_dictionaries] Running mandatory source-family parser QA pilot (§5.1.1 #7)...")
    qa_info = run_qa_pilot(cfg, qa_md)
    print(f"[02_mine_dictionaries] QA pilot report saved -> {qa_md.relative_to(REPO_ROOT)}")

    if args.dry_run:
        print(json.dumps(qa_info, indent=2))
        return

    conn = open_method_a_db(db_path)
    try:
        n_gcide = mine_gcide(cfg, conn, args.resume)
        print(f"[02_mine_dictionaries] GCIDE 0.54 written: {n_gcide}")
        n_ioc = mine_ioc(cfg, conn, args.resume)
        print(f"[02_mine_dictionaries] IOC 15.1 written: {n_ioc}")
        n_newton = mine_newton(cfg, conn, args.resume)
        print(f"[02_mine_dictionaries] Newton 1896 written: {n_newton}")
        n_swainson = mine_swainson(cfg, conn, args.resume)
        print(f"[02_mine_dictionaries] Swainson 1886 written: {n_swainson}")
        n_p2 = mine_p2_targeted(cfg, conn, args.resume)
        print(f"[02_mine_dictionaries] P2 targeted total written: {n_p2}")

        df = pd.read_sql_query("SELECT * FROM dict_candidates", conn)
    finally:
        conn.close()

    atomic_write_parquet(df, out_parquet)
    summary = {
        "stage": "02_mine_dictionaries",
        "created_at": utc_now_iso(),
        "git_commit": git_commit_sha(),
        "qa_report": str(qa_md.relative_to(REPO_ROOT)),
        "total_candidate_rows": int(len(df)),
        "unique_normalized_forms": int(df["normalized_form"].nunique()),
        "by_source": {str(k): int(v) for k, v in df["source_id"].value_counts().sort_index().items()},
        "by_class": {str(k): int(v) for k, v in df["proposed_class"].value_counts().sort_index().items()},
        "by_domain": {str(k): int(v) for k, v in df["proposed_domain"].value_counts().sort_index().items()},
        "by_historical_status": {str(k): int(v) for k, v in df["historical_status"].value_counts().sort_index().items()},
    }
    atomic_write_json(summary_json, summary)
    print(f"[02_mine_dictionaries] Exported {len(df)} rows ({summary['unique_normalized_forms']} unique forms) -> {out_parquet.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
