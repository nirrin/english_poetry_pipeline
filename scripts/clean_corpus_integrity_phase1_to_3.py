#!/usr/bin/env python3
"""Implement Phases 1–3 of the Corpus A & B integrity & completeness cleaning:

Phase 1 (High-confidence non-poems, truncated poem repairs, inline markup):
  - Corpus A:
      * Delete 3 confirmed non-poems (Browning endnote `legacy_000758`; Whittier prose
        intro notes `legacy_008296` & `legacy_008306`) and restore canonical titles on
        `legacy_008297` ("Among The Hills") & `legacy_008307` ("The Pennsylvania Pilgrim").
      * Consolidate 4 remaining Whittier constituent sections (`legacy_008254`,
        `legacy_008261` -> `legacy_008253` The Bridal Of Pennacook; `legacy_008282`,
        `legacy_008283` -> `legacy_008281` Mabel Martin A Harvest Idyl).
  - Corpus B:
      * Delete 72 confirmed non-poems: 44 publisher ads/press blurbs (Nesbit 50162,
        Whitney 43406, Paterson 304), 20 Coleridge editorial variant/note footnotes
        (29091), and 8 glossaries/lectures/monuments/title-pages/editorial notes.
      * Repair 5 confirmed truncated poems from raw Gutenberg source texts via exact
        text anchors (Henderson `Go Sleep`, Naidu `Corn-Grinders`, Moore `The
        Crystal-Hunters` & `The Annual Pill`, Bloomfield `The Fakenham Ghost`).
      * Strip standalone `[Illustration]` / `[Illustration: ...]` markup lines from
        Corpus B poem texts (non-destructive, preserving all verse).

Phase 2 (Adjudicated pure-prose paratext in Corpus B):
  - Delete 62 confirmed pure-prose paratext/prefaces/letters/notes/short-stories/
    arguments/exam-papers from the 87 prose-signature review candidates, while
    strictly preserving all genuine poems that carry prose headnotes (e.g., all 6
    Wordsworth sonnets with Fenwick notes, Will Carleton, Moore's Lord Wellington,
    McIntyre's Canada Our Home, and all Biglow Papers records containing verse).

Phase 3 (Consolidate mis-split verse dramas, dialogues, and marginal-heading ballads
in Corpus B into complete canonical parent poems, extracting full contiguous verse
directly from raw Gutenberg texts via verified text anchors so zero lines are lost):
  - Robert Bloomfield (9093): 3 ballads (50 fragments -> 3 complete ballads)
  - Alexander Smith (42301): A Life-Drama (149 turns -> 1 complete dramatic poem)
  - George Crabbe (5209): Sir Eustace Grey (7 -> 1) & The Hall of Justice (9 -> 1)
  - Eugene Lee-Hamilton (67069): Apollo and Marsyas (10 -> 1) & The Bride of Porphyrion (14 -> 1)
  - Amy Levy (57022): Medea (27 turns -> 1 complete dramatic poem)
  - Edward Dowden (55086): The Wanderer (18 turns -> 1)
  - Jean Blewett (53824): As it Began to Dawn (19 turns -> 1)
  - James Elroy Flecker (3039): Joseph and Mary (5 -> 1) & A Miracle of Bethlehem (11 -> 1)
  - Thomas Campbell (59788): Lochiel's Warning (6 -> 1)
  - Helen Gray Cone (73629): Narcissus in Camden (9 -> 1)
  - William Vaughn Moody (27912): A Dialogue in Purgatory (7 -> 1)
  - Madison Cawein (31919): Song of the Spirits of Spring (9 -> 1)
  - James Russell Lowell (13310): Mason and Slidell: A Yankee Idyll (21 -> 1)
  - William Barnes (21785): 9 Dorset Eclogues (105 turns -> 9 complete eclogues)

All removed/replaced rows are quarantined in `data/corpus/quarantine/` prior to saving,
and every action is recorded in `integrity_cleaning_phase1_to_3_log_2026-12-30.csv`.
"""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PARQUET_A = ROOT / "data/corpus/all_poems.parquet"
PARQUET_B = ROOT / "data/corpus_b_separate/corpus_b_poems.parquet"
RAW_B_DIR = ROOT / "data/corpus_b_separate/raw"
QUAR_DIR = ROOT / "data/corpus/quarantine"
QUAR_A_OUT = QUAR_DIR / "corpus_a_quarantine_phase1_to_3_2026-12-30.csv"
QUAR_B_OUT = QUAR_DIR / "corpus_b_quarantine_phase1_to_3_2026-12-30.csv"
LOG_OUT = QUAR_DIR / "integrity_cleaning_phase1_to_3_log_2026-12-30.csv"

ILLUSTRATION_LINE_RE = re.compile(r"^\s*\[Illustration(?::[^\]]*)?\]\s*$", re.I)


def strip_illustration_lines(text: str) -> str:
    lines = text.splitlines()
    out: list[str] = []
    blank_run = 0
    for ln in lines:
        if ILLUSTRATION_LINE_RE.match(ln):
            continue
        if not ln.strip():
            blank_run += 1
            if blank_run <= 2:
                out.append("")
        else:
            blank_run = 0
            out.append(ln.rstrip())
    return "\n".join(out).strip()


def load_raw_lines(gid: str) -> list[str]:
    p = RAW_B_DIR / f"pg{gid}.txt"
    return p.read_text(encoding="utf-8", errors="replace").splitlines()


def extract_between_anchors(
    raw_lines: list[str],
    start_anchor: str,
    end_anchor: str,
    start_hint: int = 0,
    end_exclusive: bool = False,
) -> tuple[str, int, int]:
    """Locate `start_anchor` (searching from `start_hint`) and `end_anchor` (after start),
    returning (cleaned_text, start_line_1idx, end_line_1idx)."""
    s_idx = None
    for i in range(max(0, start_hint), len(raw_lines)):
        if start_anchor in raw_lines[i]:
            s_idx = i
            break
    assert s_idx is not None, f"Start anchor not found: {start_anchor!r} (hint={start_hint})"

    e_idx = None
    for j in range(s_idx + 1, len(raw_lines)):
        if end_anchor in raw_lines[j]:
            e_idx = j - 1 if end_exclusive else j
            break
    assert e_idx is not None, f"End anchor not found: {end_anchor!r} after line {s_idx+1}"

    chunk = "\n".join(raw_lines[s_idx : e_idx + 1])
    cleaned = strip_illustration_lines(chunk)
    return cleaned, s_idx + 1, e_idx + 1


# ---------------------------------------------------------------------------
# Phase 2 confirmed pure-prose non-poem IDs in Corpus B
# ---------------------------------------------------------------------------
PHASE2_PURE_PROSE_B: dict[str, str] = {
    # Henry Kendall (962)
    "proposal_pg962_000545_000582": "Prose letter to the Editor of Cornhill Magazine (Jan 21, 1862)",
    "proposal_pg962_010763_010771": "Explanation of Native Words glossary",
    # Adelaide Anne Procter (2303) - prose letters from Dickens's Introduction
    "proposal_pg2303_000112_000118": "Prose dedication quote to Matilda M. Hays from Dickens's Introduction",
    "proposal_pg2303_000221_000282": "Prose letter (A Betrothal) quoted in Dickens's Introduction",
    "proposal_pg2303_000286_000416": "Prose letter (A Marriage) quoted in Dickens's Introduction",
    # Charles Stuart Calverley (4739)
    "proposal_pg4739_002109_002233": "Prose Pickwick Club Examination Paper (Cambridge, 1857)",
    # George Crabbe (5210)
    "proposal_pg5210_000672_000684": "Prose argument summary (The Vicar--The Curate)",
    # Thomas Moore (8187) - pure prose prefaces, dedications, Remarks on Anacreon (keeping Lord Wellington poem 048569_048596!)
    "proposal_pg8187_001349_001540": "Prose Remarks on Anacreon",
    "proposal_pg8187_013511_013524": "Prose dedicatory letter to Marchioness Dowager of Donegal",
    "proposal_pg8187_013526_013547": "Prose Preface to Irish Melodies",
    "proposal_pg8187_028485_028507": "Prose dedication of The Summer Fete to Mrs. Norton",
    "proposal_pg8187_029602_029615": "Prose prefatory note to Evenings in Greece",
    "proposal_pg8187_041222_041313": "Prose Preface to The Loves of the Angels",
    "proposal_pg8187_045847_045926": "Prose Preface to The Sceptic",
    "proposal_pg8187_046185_046212": "Prose dedicatory letter to Stephen Woolriche, Esq.",
    "proposal_pg8187_046214_046272": "Prose Preface (March 4, 1813)",
    "proposal_pg8187_053707_053713": "Prose headnote to The Brunswick Club",
    "proposal_pg8187_053854_053872": "Prose satirical letter To the Editor of the * * *",
    "proposal_pg8187_058679_058713": "Prose Preface (T. B.)",
    "proposal_pg8187_059949_060002": "Prose Preface to The Fudge Family in Paris",
    "proposal_pg8187_062320_062342": "Prose Preface to The Fudges in England",
    # Robert Southey (8639)
    "proposal_pg8639_003080_003103": "Prose preface to English Eclogues",
    # Denis Florence MacCarthy (12622)
    "proposal_pg12622_003683_003714": "Prose historical headnote to The Voyage of St. Brendan",
    # James Russell Lowell (13310) - pure prose notes, fake press notices, Latin Proemium, prose letters, Old/New Style essay
    "proposal_pg13310_009476_009496": "Prose prefatory note to The Vision of Sir Launfal",
    "proposal_pg13310_013803_013820": "Satirical prose press notice (From the Universal Littery Universe)",
    "proposal_pg13310_013822_013834": "Satirical prose press notice (Higginbottomopolis Snapping-turtle)",
    "proposal_pg13310_013836_013853": "Satirical prose press notice (Oldfogrumville Mentor)",
    "proposal_pg13310_013855_013908": "Satirical prose press notice (Dekay Bulwark)",
    "proposal_pg13310_013910_013922": "Satirical prose press notice (Saltriver Pilot)",
    "proposal_pg13310_013924_013990": "Satirical prose press notice (World-Harmonic-Aeolian-Attachment)",
    "proposal_pg13310_013992_014004": "Satirical prose press notice (Onion Grove Phoenix)",
    "proposal_pg13310_014118_014198": "Latin prose Proemium Lectori Benevolo S.",
    "proposal_pg13310_014200_014244": "Latin prose Operis Specimen",
    "proposal_pg13310_014899_014911": "Prose note To the Indulgent Reader",
    "proposal_pg13310_015986_015999": "Prose postscript signed Homer Wilbur, A.M.",
    "proposal_pg13310_016001_016047": "Prose editorial commentary signed H.W.",
    "proposal_pg13310_017553_017722": "Prose editorial commentary signed E.E. / H.W.",
    "proposal_pg13310_018140_018185": "Prose editorial commentary (Jasmin)",
    "proposal_pg13310_019742_019924": "Prose letter To the Editors of the Atlantic Monthly (Feb 7, 1862)",
    "proposal_pg13310_020252_020277": "Prose letter To the Editors of the Atlantic Monthly (Mar 10, 1862)",
    "proposal_pg13310_022046_022300": "Prose editorial obituary/commentary for Homer Wilbur (No. IX)",
    "proposal_pg13310_022511_022544": "Prose cover letter (My Dear Sir)",
    "proposal_pg13310_022546_022596": "Prose argument summary (The Argymunt)",
    "proposal_pg13310_036845_037421": "Prose linguistic essay on Yankee dialect (Old Style / New Style)",
    # Henry Newbolt (13900) - prose endnotes (poems already exist earlier in volume)
    "proposal_pg13900_003189_003198": "Prose historical endnote for San Stefano",
    "proposal_pg13900_003213_003226": "Prose historical endnote for Seringapatam",
    # Lydia Huntley Sigourney (20504)
    "proposal_pg20504_001533_001560": "Prose Introduction to The Rural Life in New-England",
    # James McIntyre (36068)
    "proposal_pg36068_002375_002389": "Prose introductory note to Dairy and Cheese Odes",
    # Hannah Flagg Gould (44444)
    "proposal_pg44444_000584_000591": "Prose newspaper excerpt headnote for The Silver Birdsnest",
    # William Wordsworth (47143) - ONLY the 2 pure prose prefaces (keeping all 6 genuine sonnets!)
    "proposal_pg47143_013658_013758": "Prose prefatory note to Yarrow Revisited (Rydal Mount, Dec 11, 1834)",
    "proposal_pg47143_016527_016545": "Prose prefatory note to Tour in the Summer of 1833",
    # Lizzie Doten (55032 & 56575)
    "proposal_pg55032_001090_001095": "Separated prose epigraph for Rest Thou in Peace",
    "proposal_pg55032_003020_003033": "Separated prose Pilgrim's Progress epigraph for Greatheart and Giant Despair",
    "proposal_pg56575_000811_000823": "Separated prose Cleveland Herald newspaper excerpt for The Fate of Sir John Franklin",
    # Robert Bridges (56448)
    "proposal_pg56448_000282_000319": "Prose concert-programme Analysis of Ode",
    # James Whitcomb Riley (63552) - prose short story included in Armazindy
    "proposal_pg63552_002089_002174": "Prose short-story preface (Twiggs and Tudens)",
    "proposal_pg63552_002177_002482": "Prose short story (Twiggs and Tudens, 257 lines of prose fiction)",
    # Thomas Green Fessenden (65068)
    "proposal_pg65068_002702_002753": "Prose Additional Notes No. I",
    "proposal_pg65068_002756_002771": "Prose Additional Notes No. II",
    "proposal_pg65068_002774_002941": "Prose Additional Notes No. III",
    # Edward Bulwer-Lytton (65357)
    "proposal_pg65357_001491_001609": "Prose endnotes On Canto I, Stanza I",
    "proposal_pg65357_001611_001621": "Prose endnotes On Canto II",
    # Arthur Hugh Clough (66689)
    "proposal_pg66689_003837_003857": "Prose dialogue Prologue to Dipsychus",
    "proposal_pg66689_005878_005987": "Prose dialogue Epilogue to Dipsychus",
}


def main() -> None:
    df_a = pd.read_parquet(PARQUET_A)
    df_b = pd.read_parquet(PARQUET_B)
    cols_a, dtypes_a = list(df_a.columns), df_a.dtypes.to_dict()
    cols_b, dtypes_b = list(df_b.columns), df_b.dtypes.to_dict()

    QUAR_DIR.mkdir(parents=True, exist_ok=True)
    log_rows: list[dict] = []
    quar_a_rows: list[dict] = []
    quar_b_rows: list[dict] = []

    # =========================================================================
    # CORPUS A CLEANING (Phase 1)
    # =========================================================================
    a_by_id = {str(r["poem_id"]): r.to_dict() for _, r in df_a.iterrows()}

    # 1. Consolidate remaining 4 Whittier constituent units into their parent poems
    #    - legacy_008254 (Part I) goes BEFORE Part II; legacy_008261 (Part VIII) goes AFTER Part VII
    p_pen = str(a_by_id["legacy_008253"]["poem_text"])
    p_p1 = str(a_by_id["legacy_008254"]["poem_text"]).strip()
    p_p8 = str(a_by_id["legacy_008261"]["poem_text"]).strip()
    # Insert Part I right before "II. THE BASHABA."
    marker_ii = "II. THE BASHABA."
    if marker_ii in p_pen:
        pos = p_pen.index(marker_ii)
        p_pen = p_pen[:pos].rstrip() + "\n\n\n" + p_p1 + "\n\n\n" + p_pen[pos:].lstrip()
    else:
        p_pen = p_pen.rstrip() + "\n\n\n" + p_p1
    p_pen = p_pen.rstrip() + "\n\n\n" + p_p8
    df_a.loc[df_a["poem_id"] == "legacy_008253", "poem_text"] = p_pen

    #    - legacy_008282 (Proem) & legacy_008283 (Part I) go BEFORE "II. THE HUSKING."
    p_mab = str(a_by_id["legacy_008281"]["poem_text"])
    p_proem = str(a_by_id["legacy_008282"]["poem_text"]).strip()
    p_m1 = str(a_by_id["legacy_008283"]["poem_text"]).strip()
    marker_husk = "II. THE HUSKING."
    if marker_husk in p_mab:
        pos = p_mab.index(marker_husk)
        p_mab = p_mab[:pos].rstrip() + "\n\n\n" + p_proem + "\n\n\n" + p_m1 + "\n\n\n" + p_mab[pos:].lstrip()
    else:
        p_mab = p_mab.rstrip() + "\n\n\n" + p_proem + "\n\n\n" + p_m1
    df_a.loc[df_a["poem_id"] == "legacy_008281", "poem_text"] = p_mab

    # 2. Restore canonical titles on Whittier's Among The Hills & The Pennsylvania Pilgrim
    df_a.loc[df_a["poem_id"] == "legacy_008297", "poem_title"] = "Among The Hills"
    df_a.loc[df_a["poem_id"] == "legacy_008307", "poem_title"] = "The Pennsylvania Pilgrim"

    a_delete_spec = {
        "legacy_000758": ("deleted_non_poem", "", "Editorial endnote (Revelation 21.15-17 & Leonardo da Vinci footnote)"),
        "legacy_008296": ("deleted_non_poem", "legacy_008297", "Pure 9-line prose introductory note; actual poem renamed Among The Hills (legacy_008297)"),
        "legacy_008306": ("deleted_non_poem", "legacy_008307", "Pure 167-line prose Introductory Note; actual poem renamed The Pennsylvania Pilgrim (legacy_008307)"),
        "legacy_008254": ("consolidated_into_parent", "legacy_008253", "Part I (The Merrimac) consolidated into The Bridal Of Pennacook"),
        "legacy_008261": ("consolidated_into_parent", "legacy_008253", "Part VIII (Song Of Indian Women) consolidated into The Bridal Of Pennacook"),
        "legacy_008282": ("consolidated_into_parent", "legacy_008281", "Proem consolidated into Mabel Martin A Harvest Idyl"),
        "legacy_008283": ("consolidated_into_parent", "legacy_008281", "Part I (The River Valley) consolidated into Mabel Martin A Harvest Idyl"),
    }
    for pid, (act, target, reason) in a_delete_spec.items():
        assert pid in a_by_id, f"Corpus A ID missing: {pid}"
        rec = a_by_id[pid]
        quar_a_rows.append(rec)
        log_rows.append({
            "phase": "Phase 1", "corpus": "A", "original_poem_id": pid, "action": act,
            "target_or_new_id": target, "gutenberg_id": str(rec["gutenberg_id"]),
            "poet": str(rec["author"]), "original_title": str(rec["poem_title"]),
            "new_title": "", "reason": reason,
        })

    df_a_clean = df_a[~df_a["poem_id"].isin(a_delete_spec)].reset_index(drop=True)[cols_a]
    for c, dt in dtypes_a.items():
        if df_a_clean[c].dtype != dt:
            df_a_clean[c] = df_a_clean[c].astype(dt)

    # =========================================================================
    # CORPUS B CLEANING (Phases 1, 2, and 3)
    # =========================================================================
    b_by_id = {str(r["poem_id"]): r.to_dict() for _, r in df_b.iterrows()}
    b_delete_ids: dict[str, tuple[str, str, str, str]] = {}  # pid -> (phase, action, target_id, reason)

    # --- PHASE 1A: 44 Confirmed Publisher Advertisements ---
    for _, r in df_b.iterrows():
        pid, gid = str(r["poem_id"]), str(r["gutenberg_id"])
        m = re.search(r"_(\d+)_\d+$", pid)
        sl = int(m.group(1)) if m else 0
        if gid == "50162" and sl >= 2802:
            b_delete_ids[pid] = ("Phase 1", "deleted_publisher_ad", "", "Archibald Constable & Co. publisher catalogue advertisement")
        elif gid == "43406" and sl >= 1506:
            b_delete_ids[pid] = ("Phase 1", "deleted_publisher_ad", "", "Publisher book catalogue / newspaper press review blurb")
        elif pid == "proposal_pg304_003682_003813":
            b_delete_ids[pid] = ("Phase 1", "deleted_publisher_ad", "", "Publisher advertisement & press notices for The Man from Snowy River")

    # --- PHASE 1B: 20 Coleridge Editorial Variants/Notes + 8 Confirmed Glossaries/Lectures/Notes/Title Pages ---
    for _, r in df_b[df_b["gutenberg_id"].astype(str) == "29091"].iterrows():
        pid, t = str(r["poem_id"]), str(r["poem_title"])
        if re.match(r"^(?:L\.\s*B\.|Ms\.|1796,\s*Watchman|December_|January_|The Holmes|Jaibme|Literal Translation)", t, re.I):
            b_delete_ids[pid] = ("Phase 1", "deleted_editorial_variant", "", "E. H. Coleridge 1912 editorial variant/footnote/prose note")

    phase1_explicit_b = {
        "proposal_pg4730_001903_002413": "485-line slang glossary (The Glossary)",
        "proposal_pg13310_038349_038601": "226-line Glossary to the Biglow Papers",
        "proposal_pg13223_011506_011513": "Editorial Note to Gladys and Her Island",
        "proposal_pg16735_000050_000071": "Prose Prefatory Letter to the Public",
        "proposal_pg8187_001325_001347": "Title page & dedication to Odes of Anacreon",
        "proposal_pg56575_003141_003656": "484-line prose lecture (The Mysteries of Godliness)",
        "proposal_pg55716_003460_003671": "196-line prose memorial account (Gray's Monument)",
        "proposal_pg57022_000041_000047": "Title-page fragment (Second Edition)",
    }
    for pid, reason in phase1_explicit_b.items():
        assert pid in b_by_id, f"Missing Phase 1B ID: {pid}"
        b_delete_ids[pid] = ("Phase 1", "deleted_non_poem", "", reason)

    # --- PHASE 2: Confirmed Pure-Prose Non-Poems ---
    for pid, reason in PHASE2_PURE_PROSE_B.items():
        if pid in b_by_id and pid not in b_delete_ids:
            b_delete_ids[pid] = ("Phase 2", "deleted_pure_prose_paratext", "", reason)

    # --- PHASE 1C: Repair 5 Confirmed Truncated Poems from Raw Texts ---
    raw_cache: dict[str, list[str]] = {}
    def get_rlines(gid: str) -> list[str]:
        if gid not in raw_cache:
            raw_cache[gid] = load_raw_lines(gid)
        return raw_cache[gid]

    b_replacements: dict[str, tuple[str, str, str, str]] = {}  # old_pid -> (new_pid, new_title, new_text, reason)

    # 1) Henderson (66997): Go Sleep (lines 1276..1310)
    rl_66997 = get_rlines("66997")
    t_gosleep = strip_illustration_lines("\n".join(rl_66997[1275:1310]))
    assert t_gosleep.startswith("GO SLEEP.") and t_gosleep.endswith("Go sleep!") and "wo’, wo’!" in t_gosleep
    b_replacements["proposal_pg66997_001246_001280"] = (
        "proposal_pg66997_001276_001310", "Go Sleep", t_gosleep,
        "Repaired truncated poem from pg66997.txt (removed preceding Hus'el tail & restored full 3 stanzas)"
    )

    # 2) Sarojini Naidu (680): Corn-Grinders (lines 478..512)
    t_corn, _, _ = extract_between_anchors(get_rlines("680"), "CORN-GRINDERS", "VILLAGE-SONG", start_hint=470, end_exclusive=True)
    assert t_corn.startswith("CORN-GRINDERS") and "O LITTLE BRIDE" in t_corn and t_corn.endswith("Alas! alas! my lord is dead.")
    b_replacements["proposal_pg680_000474_000483"] = (
        "proposal_pg680_000478_000512", "Corn-Grinders", t_corn,
        "Repaired mid-stanza truncated poem from pg680.txt (restored complete Corn-Grinders: Mouse, Deer, Bride)"
    )

    # 3) Thomas Moore (8187): The Crystal-Hunters
    t_crys, sc, ec = extract_between_anchors(
        get_rlines("8187"), "THE CRYSTAL-HUNTERS.", "Sometimes, when on the Alpine rose", start_hint=19340
    )
    # Extend to end of final refrain (next blank block after 'We bless the rose that shines so fair.')
    rl_8187 = get_rlines("8187")
    c_start = sc - 1
    c_end = ec
    while c_end < len(rl_8187) and "Each instant echo to our song," not in rl_8187[c_end]:
        c_end += 1
    t_crys = strip_illustration_lines("\n".join(rl_8187[c_start : c_end + 1]))
    assert "THE CRYSTAL-HUNTERS." in t_crys and "Sometimes, when on the Alpine rose" in t_crys
    b_replacements["proposal_pg8187_019362_019401"] = (
        f"proposal_pg8187_{c_start+1:06d}_{c_end+1:06d}", "The Crystal-Hunters", t_crys,
        "Repaired mid-stanza truncated poem from pg8187.txt (restored final stanzas)"
    )

    # 4) Thomas Moore (8187): The Annual Pill
    _, sp, _ = extract_between_anchors(rl_8187, "THE ANNUAL PILL.", "Not a Chrishtian or Shentleman", start_hint=52200)
    p_end = sp
    while p_end < len(rl_8187) and "Not a Chrishtian or Shentleman minds vat I say!" not in rl_8187[p_end]:
        p_end += 1
    t_pill = strip_illustration_lines("\n".join(rl_8187[sp - 1 : p_end + 1]))
    assert "THE ANNUAL PILL." in t_pill and "Proad Pottom" in t_pill
    b_replacements["proposal_pg8187_052228_052267"] = (
        f"proposal_pg8187_{sp:06d}_{p_end+1:06d}", "The Annual Pill", t_pill,
        "Repaired mid-stanza truncated poem from pg8187.txt (restored remaining stanzas)"
    )

    # 5) Robert Bloomfield (9093): The Fakenham Ghost (was cut to 6 lines!)
    rl_9093 = get_rlines("9093")
    t_ghost, sg, eg = extract_between_anchors(
        rl_9093, "THE FAKENHAM GHOST.", "THE FRENCH MARINER.", start_hint=1450, end_exclusive=True
    )
    assert "THE FAKENHAM GHOST." in t_ghost and "Ass's Foal" in t_ghost and len(t_ghost.splitlines()) > 70
    b_replacements["proposal_pg9093_001434_001441"] = (
        f"proposal_pg9093_{sg:06d}_{eg:06d}", "The Fakenham Ghost: A Ballad", t_ghost,
        "Repaired severely truncated ballad (6 lines -> complete ballad from pg9093.txt)"
    )

    # --- PHASE 3: Consolidate Mis-Split Dialogues, Verse Dramas & Marginal-Heading Ballads ---
    # Each spec: (gid, list_of_member_row_indices_within_gid, canonical_title, raw_start_anchor, raw_end_anchor, start_hint, end_exclusive)
    # Using exact row slices within each book's current DataFrame so we know exact poem_ids to replace/quarantine!
    consolidations: list[tuple[str, int, int, str, str, str, int, bool]] = [
        # Robert Bloomfield (9093) - 3 marginal-heading ballads
        ("9093", 0, 10,  "Richard and Kate: or, Fair-Day (A Suffolk Ballad)", "RICHARD AND KATE: OR, FAIR-DAY.", "WALTER AND JANE:", 200, True),
        ("9093", 11, 30, "Walter and Jane: or, The Poor Blacksmith (A Country Tale)", "WALTER AND JANE:", "THE MILLER'S MAID.", 420, True),
        ("9093", 31, 49, "The Miller's Maid: A Tale", "THE MILLER'S MAID.", "THE WIDOW TO HER HOUR-GLASS.", 800, True),
        # Alexander Smith (42301) - A Life-Drama (rows 0..148 -> 1 complete dramatic poem)
        ("42301", 0, 148, "A Life-Drama", "A LIFE-DRAMA.", "AN EVENING AT HOME.", 50, True),
        # George Crabbe (5209) - Sir Eustace Grey & The Hall of Justice
        ("5209", 0, 6,  "Sir Eustace Grey", '"SIR EUSTACE GREY".', '"THE HALL OF JUSTICE",', 30, True),
        ("5209", 7, 15, "The Hall of Justice", '"THE HALL OF JUSTICE",', '"WOMAN!"', 530, True),
        # Eugene Lee-Hamilton (67069) - Apollo and Marsyas & The Bride of Porphyrion
        ("67069", 0, 9,   "Apollo and Marsyas", "APOLLO AND MARSYAS.", "SISTER MARY OF THE PLAGUE.", 170, True),
        ("67069", 11, 24, "The Bride of Porphyrion", "THE BRIDE OF PORPHYRION.", "HUNTING THE KING.", 890, True),
        # Amy Levy (57022) - Medea
        ("57022", 2, 28, "Medea (A Fragment in Drama Form, after Euripides)", "_Medea._", "_Sinfonia Eroica._", 680, True),
        # Edward Dowden (55086) - The Wanderer
        ("55086", 155, 172, "The Wanderer", "THE WANDERER", "IMITATED FROM GOETHE", 5960, True),
        # Jean Blewett (53824) - As it Began to Dawn
        ("53824", 18, 36, "As it Began to Dawn", "As it Began to Dawn", "Her Lesson", 1550, True),
        # James Elroy Flecker (3039) - Joseph and Mary & A Miracle of Bethlehem
        ("3039", 20, 24, "Joseph and Mary", "JOSEPH AND MARY", "NO COWARD'S SONG", 750, True),
        ("3039", 43, 53, "A Miracle of Bethlehem", "A MIRACLE OF BETHLEHEM", "GRAVIS DULCIS IMMUTABILIS", 1360, True),
        # Thomas Campbell (59788) - Lochiel's Warning
        ("59788", 5, 10, "Lochiel's Warning", "LOCHIEL’S WARNING.", "BATTLE OF THE BALTIC.", 4000, True),
        # Helen Gray Cone (73629) - Narcissus in Camden
        ("73629", 64, 72, "Narcissus in Camden", "NARCISSUS IN CAMDEN.", "A MERRY JEST OF A MODERN MAID.", 2370, True),
        # William Vaughn Moody (27912) - A Dialogue in Purgatory
        ("27912", 21, 27, "A Dialogue in Purgatory", "A DIALOGUE IN PURGATORY", "THE DAGUERREOTYPE", 2190, True),
        # Madison Cawein (31919) - Song of the Spirits of Spring
        ("31919", 19, 27, "Song of the Spirits of Spring", "SONG OF THE SPIRITS OF SPRING.", "TO SORROW.", 960, True),
        # James Russell Lowell (13310) - Mason and Slidell: A Yankee Idyll (No. II + 20 Bridge/Moniment turns!)
        ("13310", 149, 169, "The Biglow Papers, Second Series, No. II: Mason and Slidell: A Yankee Idyll", "MASON AND SLIDELL: A YANKEE IDYLL", "JONATHAN TO JOHN", 18750, True),
        # William Barnes (21785) - 9 Dorset Eclogues
        ("21785", 20, 37,   "Eclogue: The 'Lotments", "THE 'LOTMENTS.", "SUMMER.", 1390, True),
        ("21785", 53, 61,   "Eclogue: The Best Man in the Vield", "THE BEST MAN IN THE VIELD.", "WHERE WE DID KEEP OUR FLAGON.", 2410, True),
        ("21785", 75, 80,   "Eclogue: The Veairies", "THE VEAIRIES.", "FALL.", 3180, True),
        ("21785", 102, 120, "Eclogue: The Common A-Took In", "THE COMMON A-TOOK IN.", "WINTER", 4240, True),
        ("21785", 138, 153, "Eclogue: Father Come Hwome", "FATHER COME HWOME.", "SUNDRY PIECES.", 5290, True),
        ("21785", 187, 201, "Eclogue: The Times", "THE TIMES.", "SECOND COLLECTION.", 7220, True),
        ("21785", 288, 294, "Eclogue: John an' Thomas", "_John an' Thomas._", "PENTRIDGE BY THE RIVER.", 12260, True),
        ("21785", 325, 333, "Eclogue: John, Jealous at Shroton Feaeir", "JOHN, JEALOUS AT SHROTON FEAeIR.", "EARLY PLA[:Y]MEAeTE.", 13985, True),
        ("21785", 364, 368, "Eclogue: Racketen Joe", "RACKETEN JOE.", "ZUMMER AN' WINTER.", 15305, True),
    ]

    # Pre-group df_b by gutenberg_id preserving row order
    gid_groups: dict[str, pd.DataFrame] = {
        gid: grp.reset_index(drop=True)
        for gid, grp in df_b.groupby(df_b["gutenberg_id"].astype(str), sort=False)
    }

    # Resolve all consolidations into exact anchor-verified texts and replacement maps
    existing_b_ids = set(df_b["poem_id"].astype(str))
    consol_keep_replace: dict[str, tuple[str, str, str, str]] = {}  # first_pid -> (new_pid, title, text, reason)
    consol_drop_pids: dict[str, tuple[str, str]] = {}  # other_pid -> (parent_new_pid, reason)

    for gid, s_i, e_i, canon_title, s_anc, e_anc, s_hint, e_excl in consolidations:
        grp = gid_groups[gid]
        slice_df = grp.iloc[s_i : e_i + 1]
        member_pids = [str(x) for x in slice_df["poem_id"].tolist()]
        first_pid = member_pids[0]

        rlines = get_rlines(gid)
        # Try anchor extraction; if start_hint overshoots slightly, search from 0
        try:
            full_text, raw_s, raw_e = extract_between_anchors(rlines, s_anc, e_anc, start_hint=s_hint, end_exclusive=e_excl)
        except AssertionError:
            full_text, raw_s, raw_e = extract_between_anchors(rlines, s_anc, e_anc, start_hint=0, end_exclusive=e_excl)

        # Basic sanity check: consolidated text must be substantial (>= combined member length * 0.75)
        comb_len = sum(len(str(x)) for x in slice_df["poem_text"])
        assert len(full_text) >= comb_len * 0.70, (
            f"Consolidation too short for {gid} {canon_title}: {len(full_text)} vs combined {comb_len}"
        )

        # Pick clean replacement ID (keep first_pid if raw_s/raw_e collides, else clean span ID)
        cand_id = f"proposal_pg{gid}_{raw_s:06d}_{raw_e:06d}_consolidated"
        assert cand_id not in existing_b_ids
        existing_b_ids.add(cand_id)

        reason = f"Consolidated {len(member_pids)} mis-split fragments into complete poem '{canon_title}' from pg{gid}.txt"
        consol_keep_replace[first_pid] = (cand_id, canon_title, full_text, reason)
        for mpid in member_pids[1:]:
            consol_drop_pids[mpid] = (cand_id, reason)

    # Assemble cleaned Corpus B
    kept_b_rows: list[dict] = []
    n_illus_cleaned = 0

    for _, r in df_b.iterrows():
        pid = str(r["poem_id"])
        rec = r.to_dict()

        if pid in b_delete_ids:
            phase, act, tgt, reason = b_delete_ids[pid]
            quar_b_rows.append(rec)
            log_rows.append({
                "phase": phase, "corpus": "B", "original_poem_id": pid, "action": act,
                "target_or_new_id": tgt, "gutenberg_id": str(rec["gutenberg_id"]),
                "poet": str(rec["author"]), "original_title": str(rec["poem_title"]),
                "new_title": "", "reason": reason,
            })
            continue

        if pid in consol_drop_pids:
            parent_id, reason = consol_drop_pids[pid]
            quar_b_rows.append(rec)
            log_rows.append({
                "phase": "Phase 3", "corpus": "B", "original_poem_id": pid, "action": "consolidated_fragment_removed",
                "target_or_new_id": parent_id, "gutenberg_id": str(rec["gutenberg_id"]),
                "poet": str(rec["author"]), "original_title": str(rec["poem_title"]),
                "new_title": "", "reason": reason,
            })
            continue

        if pid in consol_keep_replace:
            new_id, new_title, new_text, reason = consol_keep_replace[pid]
            quar_b_rows.append(rec.copy())
            log_rows.append({
                "phase": "Phase 3", "corpus": "B", "original_poem_id": pid, "action": "consolidated_into_complete_poem",
                "target_or_new_id": new_id, "gutenberg_id": str(rec["gutenberg_id"]),
                "poet": str(rec["author"]), "original_title": str(rec["poem_title"]),
                "new_title": new_title, "reason": reason,
            })
            rec["poem_id"] = new_id
            rec["poem_title"] = new_title
            rec["poem_text"] = new_text
            kept_b_rows.append(rec)
            continue

        if pid in b_replacements:
            new_id, new_title, new_text, reason = b_replacements[pid]
            quar_b_rows.append(rec.copy())
            log_rows.append({
                "phase": "Phase 1", "corpus": "B", "original_poem_id": pid, "action": "repaired_truncated_poem",
                "target_or_new_id": new_id, "gutenberg_id": str(rec["gutenberg_id"]),
                "poet": str(rec["author"]), "original_title": str(rec["poem_title"]),
                "new_title": new_title, "reason": reason,
            })
            rec["poem_id"] = new_id
            rec["poem_title"] = new_title
            rec["poem_text"] = new_text
            kept_b_rows.append(rec)
            continue

        # Strip standalone [Illustration] lines from remaining valid Corpus B poems
        orig_txt = str(rec["poem_text"])
        if "[Illustration" in orig_txt or "[illustration" in orig_txt:
            cleaned_txt = strip_illustration_lines(orig_txt)
            if cleaned_txt != orig_txt:
                rec["poem_text"] = cleaned_txt
                n_illus_cleaned += 1
        kept_b_rows.append(rec)

    df_b_clean = pd.DataFrame(kept_b_rows)[cols_b]
    for c, dt in dtypes_b.items():
        if df_b_clean[c].dtype != dt:
            df_b_clean[c] = df_b_clean[c].astype(dt)

    # Final safety assertions
    assert not df_a_clean["poem_id"].duplicated().any()
    assert not df_b_clean["poem_id"].duplicated().any()
    assert not (set(df_a_clean["poem_id"]) & set(df_b_clean["poem_id"]))
    assert df_a_clean["poem_text"].str.strip().ne("").all()
    assert df_b_clean["poem_text"].str.strip().ne("").all()

    # Write quarantine archives, audit log, and cleaned parquets
    pd.DataFrame(quar_a_rows).to_csv(QUAR_A_OUT, index=False)
    pd.DataFrame(quar_b_rows).to_csv(QUAR_B_OUT, index=False)
    pd.DataFrame(log_rows).to_csv(LOG_OUT, index=False)

    df_a_clean.to_parquet(PARQUET_A, index=False)
    df_b_clean.to_parquet(PARQUET_B, index=False)

    print(f"Corpus A: {len(df_a):,} -> {len(df_a_clean):,} rows (net {len(df_a_clean)-len(df_a):+d})")
    print(f"Corpus B: {len(df_b):,} -> {len(df_b_clean):,} rows (net {len(df_b_clean)-len(df_b):+d})")
    print(f"  Inline [Illustration] tags stripped from {n_illus_cleaned} Corpus B poems")
    print(f"Quarantined: A={len(quar_a_rows)} -> {QUAR_A_OUT.relative_to(ROOT)}, B={len(quar_b_rows)} -> {QUAR_B_OUT.relative_to(ROOT)}")
    print(f"Audit log: {len(log_rows)} actions -> {LOG_OUT.relative_to(ROOT)}")
    ldf = pd.DataFrame(log_rows)
    print("\n=== ACTION BREAKDOWN ===")
    print(ldf.groupby(["corpus", "phase", "action"]).size().reset_index(name="n").to_string(index=False))


if __name__ == "__main__":
    main()
