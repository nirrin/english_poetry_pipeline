#!/usr/bin/env python3
"""WP1.5 — Event-separated date evidence register, provenance, and 7 chronology scenarios."""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "wp1/config/wp1_config.yaml"

BINS = [
    ("P1", 1798, 1839),
    ("P2", 1840, 1869),
    ("P3", 1870, 1899),
    ("P4", 1900, 1929),
]

# Explicit exhaustive mapping for every observed need_verification_revised date_basis
NV_BASIS_MAP: dict[str, tuple[str, str, str]] = {
    # date_basis -> (event_type, precision, evidence_scope)
    "composition": ("composition", "exact", "individual_poem"),
    "composition_estimated": ("composition", "approximate_year", "individual_poem"),
    "first_publication": ("first_publication", "exact", "individual_poem"),
    "earliest_publication_located": ("first_publication", "upper_bound", "individual_poem"),
    "first_book_located": ("documented_collection_appearance", "exact", "containing_collection_match"),
    "lifetime_publication_attestation": ("documented_collection_appearance", "upper_bound", "containing_collection_match"),
    "lifetime_collection_proxy": ("documented_collection_appearance", "approximate_year", "containing_collection_match"),
    "author_work_publication_proxy": ("earlier_work_proxy", "approximate_year", "author_work_proxy"),
    "related_work_publication_proxy": ("earlier_work_proxy", "approximate_year", "author_work_proxy"),
    "work_period_proxy": ("earlier_work_proxy", "approximate_year", "author_work_proxy"),
    "editorial_date_unspecified": ("earlier_work_proxy", "approximate_year", "version"),
    "death_year_proxy": ("earlier_work_proxy", "upper_bound", "author"),
}

CONF_NORM = {
    "high": "high",
    "medium": "medium",
    "low": "low",
    "very low": "very_low",
    "very_low": "very_low",
    "": "unknown",
}


def parse_year(val) -> int | None:
    if val is None or pd.isna(val):
        return None
    s = str(val).strip()
    if not s or s.lower() in {"nan", "none", "unknown", ""}:
        return None
    m = re.search(r"\b(1[5-9]\d{2}|20[0-2]\d)\b", s)
    if m:
        return int(m.group(1))
    try:
        y = int(float(s))
        if 1400 <= y <= 2030:
            return y
    except ValueError:
        pass
    return None


def period_of(y: int | None) -> str | None:
    if y is None or pd.isna(y):
        return None
    yi = int(y)
    for pid, lo, hi in BINS:
        if lo <= yi <= hi:
            return pid
    return None


def decade_of(y: int | None) -> str | None:
    if y is None or pd.isna(y):
        return None
    yi = int(y)
    return f"{(yi // 10) * 10}s"


def classify_point(y: int | None) -> tuple[str | None, str]:
    if y is None or pd.isna(y):
        return None, "undated_or_one_sided_bound"
    yi = int(y)
    if yi < 1798 or yi > 1929:
        return None, "out_of_window"
    return period_of(yi), "in_window"


def classify_interval(lo: int | None, hi: int | None) -> tuple[str | None, str]:
    if lo is None or hi is None or pd.isna(lo) or pd.isna(hi):
        return None, "undated_or_one_sided_bound"
    lo_i, hi_i = int(lo), int(hi)
    if lo_i > hi_i:
        raise ValueError(f"Reversed interval: {lo_i} > {hi_i}")
    if hi_i < 1798 or lo_i > 1929:
        return None, "out_of_window"
    p_lo, p_hi = period_of(lo_i), period_of(hi_i)
    if p_lo is not None and p_lo == p_hi:
        return p_lo, "in_window"
    return None, "ambiguous_boundary"


def main() -> None:
    cfg = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8"))
    work_dir = ROOT / cfg["paths"]["work_dir"]
    out_dir = ROOT / cfg["paths"]["output_dir"]

    canon = pd.read_parquet(work_dir / "canonical_works_wp1.parquet")
    act = pd.read_parquet(work_dir / "source_records_active.parquet")
    dec28 = pd.read_parquet(work_dir / "source_records_dec28.parquet")
    crosswalk = pd.read_csv(out_dir / "poem_record_crosswalk.csv", dtype="string").fillna("")
    authors = pd.read_csv(out_dir / "author_metadata.csv")
    nv = pd.read_csv(ROOT / cfg["paths"]["need_verification_revised"], dtype="string", keep_default_na=False)
    dick = pd.read_csv(ROOT / cfg["paths"]["dickinson_audit"], dtype="string", keep_default_na=False)
    res_log = pd.read_csv(ROOT / cfg["paths"]["pub_year_resolution_log"], dtype="string", keep_default_na=False)
    yca = pd.read_csv(ROOT / cfg["paths"]["year_column_audit"], dtype="string", keep_default_na=False)
    exp_man = pd.read_csv(ROOT / cfg["paths"]["corpus_b_expansion_manifest"], dtype="string", keep_default_na=False)
    b_audit = pd.read_csv(ROOT / cfg["paths"]["dec28_book_audit"], dtype="string", keep_default_na=False)

    # Validate need_verification_revised keys & distinct date_basis values (WP1.5 §8.2)
    assert not nv.duplicated(["corpus", "poem_id"]).any(), "Duplicate keys in need_verification_revised"
    assert nv[["corpus", "poem_id"]].ne("").all().all(), "Blank keys in need_verification_revised"
    unrecognized = set(nv["date_basis"].unique()) - set(NV_BASIS_MAP.keys())
    assert not unrecognized, f"Unrecognized need_verification_revised date_basis values: {unrecognized}"

    # Check linkage of need_verification_revised to immutable Dec 28 + active crosswalk
    cw_keys = set(zip(crosswalk["corpus"], crosswalk["poem_id"]))
    dec_keys = set(zip(dec28["corpus"], dec28["poem_id"]))
    nv["in_dec28"] = [k in dec_keys for k in zip(nv["corpus"], nv["poem_id"])]
    nv["in_crosswalk"] = [k in cw_keys for k in zip(nv["corpus"], nv["poem_id"])]
    nv_unmatched = nv[~nv["in_crosswalk"]].copy()
    nv_unmatched.to_csv(work_dir / "date_review_unmatched.csv", index=False)

    # Map (corpus, poem_id) -> (canonical_poem_id, text_version_id) for all active records
    key_to_canon = dict(
        zip(
            zip(canon["representative_corpus"], canon["representative_poem_id"]),
            zip(canon["canonical_poem_id"], canon["text_version_id"]),
        )
    )
    # Also map non-representative active records to their canonical_poem_id
    act_cw = crosswalk[crosswalk["text_version_id"] != ""]
    for r in act_cw.itertuples(index=False):
        key_to_canon.setdefault((r.corpus, r.poem_id), (r.canonical_poem_id, r.text_version_id))

    # Fast lookups indexed by (corpus, poem_id)
    dec28_by_key = {
        (str(r.corpus), str(r.poem_id)): r
        for r in dec28[
            [
                "corpus", "poem_id", "gutenberg_id", "first_publication_year",
                "poem_first_publication_year", "pre_audit_book_year", "pre_audit_poem_year",
                "book_year_verification_status", "book_year_source",
                "poem_year_verification_status", "poem_year_source",
                "documented_collection_year", "documented_collection_source",
            ]
        ].itertuples(index=False)
    }
    nv_by_key = {(str(r.corpus), str(r.poem_id)): r for r in nv.itertuples(index=False)}
    dick_by_pid = {str(r.poem_id): r for r in dick.itertuples(index=False)}
    res_by_key = {(str(r.corpus), str(r.poem_id)): r for r in res_log.itertuples(index=False)}
    yca_by_key = {(str(r.corpus), str(r.poem_id)): r for r in yca.itertuples(index=False)}
    act_year_by_key = dict(zip(zip(act["corpus"].astype(str), act["poem_id"].astype(str)), act["year"].astype(str)))
    exp_by_gid = {str(r.pg_id): r for r in exp_man.itertuples(index=False)}
    baudit_by_gid = {str(r.id): r for r in b_audit.itertuples(index=False)}
    author_death_map = dict(zip(authors["author_id"], authors["death_year"]))
    author_birth_map = dict(zip(authors["author_id"], authors["birth_year"]))
    author_bio_src = dict(zip(authors["author_id"], authors["biography_source"]))

    evidence_rows: list[dict] = []
    ev_counter = 0

    def add_ev(
        corpus: str,
        poem_id: str,
        cid: str,
        tvid: str,
        event_type: str,
        year_exact: int | None,
        year_min: int | None,
        year_max: int | None,
        precision: str,
        scope: str,
        source_type: str,
        source_locator: str,
        confidence: str,
        match_basis: str,
        review_status: str = "accepted",
        notes: str = "",
    ) -> str:
        nonlocal ev_counter
        ev_counter += 1
        eid = f"ev_{ev_counter:06d}"
        evidence_rows.append(
            {
                "evidence_id": eid,
                "corpus": corpus,
                "poem_id": poem_id,
                "canonical_poem_id": cid,
                "text_version_id": tvid,
                "event_type": event_type,
                "year_exact": year_exact if year_exact is not None else pd.NA,
                "year_min": year_min if year_min is not None else pd.NA,
                "year_max": year_max if year_max is not None else pd.NA,
                "precision": precision,
                "evidence_scope": scope,
                "source_type": source_type,
                "source_locator": source_locator,
                "confidence": confidence,
                "match_basis": match_basis,
                "review_status": review_status,
                "notes": notes,
            }
        )
        return eid

    prov_rows: list[dict] = []
    assign_rows: list[dict] = []

    for row in canon.itertuples(index=False):
        cid = row.canonical_poem_id
        corpus = row.representative_corpus
        pid = row.representative_poem_id
        tvid = row.text_version_id
        gid = str(row.source_book_id)
        aid = row.author_id
        key = (corpus, pid)

        death_y = parse_year(author_death_map.get(aid))
        birth_y = parse_year(author_birth_map.get(aid))
        d28 = dec28_by_key.get(key)
        nvr = nv_by_key.get(key)
        dkr = dick_by_pid.get(pid) if corpus == "A" else None
        rlr = res_by_key.get(key)
        ycr = yca_by_key.get(key)
        exr = exp_by_gid.get(gid) if corpus == "B" else None
        bar = baudit_by_gid.get(gid)
        act_y = parse_year(act_year_by_key.get(key))

        # --- Emit independent historical event rows into date_evidence ---
        comp_y: int | None = None
        comp_min: int | None = None
        comp_max: int | None = None
        comp_prec = ""
        comp_eid = ""
        comp_conf = ""

        fpub_y: int | None = None
        fpub_eid = ""
        fpub_conf = ""
        fpub_exact = True

        app_y: int | None = None
        app_eid = ""
        app_conf = ""
        app_is_lifetime = False

        ed_y: int | None = None
        ed_eid = ""
        ed_status = ""
        ed_conf = ""

        ewp_y: int | None = None
        ewp_eid = ""
        ewp_basis = ""
        ewp_conf = ""

        l0_y: int | None = None
        l0_eid = ""
        l1_y: int | None = None
        l1_eid = ""
        l1_basis = ""

        # A) Author death bound
        if death_y is not None:
            add_ev(
                corpus, pid, cid, tvid,
                event_type="author_death_bound",
                year_exact=None, year_min=birth_y, year_max=death_y,
                precision="upper_bound", scope="author",
                source_type="author_registry", source_locator=str(author_bio_src.get(aid, "author_metadata.csv")),
                confidence="high", match_basis="author_id",
                notes="Author death year supplies latest possible composition bound, not a writing/publication date.",
            )

        # B) Dec 28 baseline legacy + individual + collection + edition evidence
        if d28 is not None:
            l0_y = parse_year(d28.pre_audit_poem_year)
            if l0_y is not None:
                l0_eid = add_ev(
                    corpus, pid, cid, tvid,
                    event_type="legacy_unknown",
                    year_exact=l0_y, year_min=l0_y, year_max=l0_y,
                    precision="approximate_year", scope="version",
                    source_type="dec28_pre_audit", source_locator=f"dec28_corpus_{corpus.lower()}:pre_audit_poem_year",
                    confidence="unknown", match_basis="poem_id",
                    notes="Original pre-audit poem year (L0 legacy baseline)",
                )
            l1_y = parse_year(d28.poem_first_publication_year)
            l1_basis = str(d28.poem_year_verification_status)
            if l1_y is not None:
                l1_eid = add_ev(
                    corpus, pid, cid, tvid,
                    event_type="legacy_unknown",
                    year_exact=l1_y, year_min=l1_y, year_max=l1_y,
                    precision="approximate_year", scope="version",
                    source_type="dec28_audited_working", source_locator=f"dec28_corpus_{corpus.lower()}:poem_first_publication_year",
                    confidence="medium" if l1_basis != "unverified_retained" else "low",
                    match_basis="poem_id",
                    notes=f"Dec 28 audited working year (L1 baseline); status={l1_basis}",
                )

            # Dec 28 source_edition year
            bk_y = parse_year(d28.first_publication_year)
            bk_st = str(d28.book_year_verification_status)
            if bk_y is not None:
                ed_conf_c = "high" if bk_st in {"verified_book_date", "supported_existing"} else ("low" if bk_st == "edition_or_composition_ambiguous" else "very_low")
                ed_eid = add_ev(
                    corpus, pid, cid, tvid,
                    event_type="source_edition",
                    year_exact=bk_y, year_min=bk_y, year_max=bk_y,
                    precision="exact" if bk_st in {"verified_book_date", "supported_existing"} else "approximate_year",
                    scope="containing_collection_match",
                    source_type="dec28_book_audit", source_locator=str(d28.book_year_source or "book_publication_year_audit.csv"),
                    confidence=ed_conf_c, match_basis="source_book_id",
                    notes=f"book_year_verification_status={bk_st}",
                )
                ed_y = bk_y
                ed_status = bk_st
                ed_conf = ed_conf_c

            # Dec 28 verified_individual_publication
            if d28.poem_year_verification_status == "verified_individual_publication" and l1_y is not None:
                fpub_eid = add_ev(
                    corpus, pid, cid, tvid,
                    event_type="first_publication",
                    year_exact=l1_y, year_min=l1_y, year_max=l1_y,
                    precision="exact", scope="individual_poem",
                    source_type="dec28_poem_audit", source_locator=str(d28.poem_year_source or "dec28_audit"),
                    confidence="high", match_basis="poem_id",
                    notes="Dec 28 verified_individual_publication",
                )
                fpub_y = l1_y
                fpub_conf = "high"

            # Dec 28 documented_collection_year
            dcol_y = parse_year(d28.documented_collection_year)
            if dcol_y is not None:
                app_eid = add_ev(
                    corpus, pid, cid, tvid,
                    event_type="documented_collection_appearance",
                    year_exact=dcol_y, year_min=dcol_y, year_max=dcol_y,
                    precision="exact", scope="containing_collection_match",
                    source_type="dec28_collection_audit", source_locator=str(d28.documented_collection_source or "dec28_audit"),
                    confidence="high", match_basis="poem_id",
                    notes="Dec 28 documented_collection_year",
                )
                app_y = dcol_y
                app_conf = "high"
                app_is_lifetime = (death_y is None) or (dcol_y <= death_y)

            # Dec 28 composition_date_suspected_retained / composition_proxy_retained
            if d28.poem_year_verification_status in {"composition_date_suspected_retained", "composition_proxy_retained"} and l1_y is not None:
                c_prec = "approximate_year"
                c_conf = "medium" if d28.poem_year_verification_status == "composition_date_suspected_retained" else "low"
                comp_eid = add_ev(
                    corpus, pid, cid, tvid,
                    event_type="composition",
                    year_exact=l1_y, year_min=l1_y, year_max=l1_y,
                    precision=c_prec, scope="individual_poem",
                    source_type="dec28_composition_note", source_locator=str(d28.poem_year_source or "dec28_audit"),
                    confidence=c_conf, match_basis="poem_id",
                    notes=f"Dec 28 {d28.poem_year_verification_status}",
                )
                comp_y, comp_min, comp_max, comp_prec, comp_conf = l1_y, l1_y, l1_y, c_prec, c_conf

        # C) 111-book expansion verified book first publication year (Corpus B additions)
        if exr is not None:
            ex_y = parse_year(exr.first_year_listed)
            if ex_y is not None:
                ed_eid = add_ev(
                    corpus, pid, cid, tvid,
                    event_type="source_edition",
                    year_exact=ex_y, year_min=ex_y, year_max=ex_y,
                    precision="exact", scope="containing_collection_match",
                    source_type="expansion_111_book_manifest", source_locator=str(exr.verification_source or exr.gutenberg_url),
                    confidence="high", match_basis="source_book_id",
                    notes="Verified first book publication year (Corpus B 111-book expansion)",
                )
                ed_y = ex_y
                ed_status = "verified_book_date"
                ed_conf = "high"

        # Fallback source_edition for re-extracted Dec 30 records in Dec 28 books (e.g., Clare pg52601, Robinson pg77682, consolidated poems)
        if ed_y is None and bar is not None:
            by = parse_year(bar.verified_year) or parse_year(bar.years)
            if by is not None:
                bst = str(bar.status)
                ec = "high" if bst in {"verified_book_date", "supported_existing"} else "low"
                ed_eid = add_ev(
                    corpus, pid, cid, tvid,
                    event_type="source_edition",
                    year_exact=by, year_min=by, year_max=by,
                    precision="exact" if ec == "high" else "approximate_year",
                    scope="containing_collection_match",
                    source_type="dec28_book_audit_gid_lookup", source_locator=str(bar.source or "book_publication_year_audit.csv"),
                    confidence=ec, match_basis="source_book_id",
                    notes=f"Book-level audit via gid={gid} (status={bst})",
                )
                ed_y, ed_status, ed_conf = by, bst, ec

        # D) Dickinson composition + posthumous first publication audit (1,775 poems)
        if dkr is not None:
            dk_comp = parse_year(dkr.composition_year_retained)
            if dk_comp is not None:
                comp_eid = add_ev(
                    corpus, pid, cid, tvid,
                    event_type="composition",
                    year_exact=dk_comp, year_min=dk_comp, year_max=dk_comp,
                    precision="approximate_year", scope="individual_poem",
                    source_type="scholarly_chronology",
                    source_locator="Johnson (1955/1976) Complete Poems of Emily Dickinson via data/corpus/dickinson_first_publication_audit.csv",
                    confidence="high", match_basis="poem_id",
                    notes="Scholarly manuscript/fascicle composition dating",
                )
                comp_y, comp_min, comp_max, comp_prec, comp_conf = dk_comp, dk_comp, dk_comp, "approximate_year", "high"
            dk_pub = parse_year(dkr.posthumous_first_publication_year)
            if dk_pub is not None and fpub_y is None:
                fpub_eid = add_ev(
                    corpus, pid, cid, tvid,
                    event_type="first_publication",
                    year_exact=dk_pub, year_min=dk_pub, year_max=dk_pub,
                    precision="exact", scope="individual_poem",
                    source_type="dickinson_publication_audit",
                    source_locator=str(dkr.publication_source or "data/corpus/dickinson_first_publication_audit.csv"),
                    confidence="high", match_basis="poem_id",
                    notes="Verified Dickinson publication year (typically posthumous)",
                )
                fpub_y, fpub_conf = dk_pub, "high"

        # E) Publication year resolution log (3,996 web/editorial/section verified dates)
        if rlr is not None:
            ry = parse_year(rlr.new_year)
            rmeth = str(rlr.method)
            rsrc = str(rlr.source)
            if ry is not None:
                if rmeth in {"verified_individual_web", "verified_individual_bibliographical_note", "verified_individual_editorial_note"}:
                    eid_tmp = add_ev(
                        corpus, pid, cid, tvid,
                        event_type="first_publication",
                        year_exact=ry, year_min=ry, year_max=ry,
                        precision="exact", scope="individual_poem",
                        source_type="pub_year_resolution_log", source_locator=rsrc,
                        confidence="high", match_basis="poem_id",
                        notes=f"method={rmeth}",
                    )
                    if fpub_y is None:
                        fpub_y, fpub_eid, fpub_conf = ry, eid_tmp, "high"
                elif rmeth in {"verified_original_section_edition", "verified_book_first_edition"}:
                    eid_tmp = add_ev(
                        corpus, pid, cid, tvid,
                        event_type="documented_collection_appearance",
                        year_exact=ry, year_min=ry, year_max=ry,
                        precision="exact", scope="containing_collection_match",
                        source_type="pub_year_resolution_log", source_locator=rsrc,
                        confidence="high", match_basis="poem_id",
                        notes=f"method={rmeth}",
                    )
                    if app_y is None or ry < app_y:
                        app_y, app_eid, app_conf = ry, eid_tmp, "high"
                        app_is_lifetime = (death_y is None) or (ry <= death_y)

        # F) need_verification_revised.csv (2,592 targeted follow-up rows)
        nv_posthumous_y: int | None = None
        nv_death_capped_y: int | None = None
        if nvr is not None:
            nb = str(nvr.date_basis)
            nconf = CONF_NORM.get(str(nvr.confidence).strip().lower(), "unknown")
            ev_type, ev_prec, ev_scope = NV_BASIS_MAP[nb]
            ny = parse_year(nvr.year)
            n_post = parse_year(nvr.posthumous_publication_year)
            n_dcap = parse_year(nvr.death_capped_year)
            n_ewy = parse_year(nvr.earlier_work_year)
            nv_posthumous_y = n_post
            nv_death_capped_y = n_dcap

            if ny is not None:
                eid_nv = add_ev(
                    corpus, pid, cid, tvid,
                    event_type=ev_type,
                    year_exact=ny if ev_prec != "upper_bound" else None,
                    year_min=ny if ev_prec != "upper_bound" else None,
                    year_max=ny,
                    precision=ev_prec, scope=ev_scope,
                    source_type="need_verification_revised",
                    source_locator=str(nvr.source or "instructions/need_verification_revised.csv"),
                    confidence=nconf, match_basis="poem_id",
                    notes=f"followup_date_basis={nb}; review_action={nvr.review_action}",
                )
                if ev_type == "composition" and (comp_y is None or nconf == "high"):
                    comp_y, comp_min, comp_max, comp_prec, comp_eid, comp_conf = ny, ny, ny, ev_prec, eid_nv, nconf
                elif ev_type == "first_publication":
                    if fpub_y is None or (nb == "first_publication" and nconf in {"high", "medium"}):
                        fpub_y, fpub_eid, fpub_conf = ny, eid_nv, nconf
                        fpub_exact = (nb == "first_publication")
                elif ev_type == "documented_collection_appearance":
                    if app_y is None or (nconf in {"high", "medium"} and nb == "first_book_located"):
                        app_y, app_eid, app_conf = ny, eid_nv, nconf
                        app_is_lifetime = (death_y is None) or (ny <= death_y)
                elif ev_type == "earlier_work_proxy":
                    ewp_y, ewp_eid, ewp_basis, ewp_conf = ny, eid_nv, nb, nconf

            if n_post is not None:
                eid_post = add_ev(
                    corpus, pid, cid, tvid,
                    event_type="first_publication" if nb in {"first_publication", "first_book_located"} else "documented_collection_appearance",
                    year_exact=n_post, year_min=n_post, year_max=n_post,
                    precision="exact", scope="individual_poem" if nb == "first_publication" else "containing_collection_match",
                    source_type="need_verification_revised_posthumous",
                    source_locator=str(nvr.source or "instructions/need_verification_revised.csv"),
                    confidence=nconf, match_basis="poem_id",
                    notes=f"Retained posthumous publication year ({n_post}) separate from death-capped proxy ({n_dcap})",
                )
                if nb == "first_publication" and fpub_y is None:
                    fpub_y, fpub_eid, fpub_conf = n_post, eid_post, nconf
                elif app_y is None:
                    app_y, app_eid, app_conf = n_post, eid_post, nconf
                    app_is_lifetime = False

            if n_ewy is not None and ewp_y is None:
                ewp_eid = add_ev(
                    corpus, pid, cid, tvid,
                    event_type="earlier_work_proxy",
                    year_exact=None, year_min=n_ewy, year_max=n_ewy,
                    precision="approximate_year", scope="author_work_proxy",
                    source_type="need_verification_revised_earlier_work",
                    source_locator=str(nvr.earlier_work_source or "need_verification_revised.csv"),
                    confidence="very_low", match_basis="author_level_earlier_work",
                    notes=f"Unmatched earlier work of author: {nvr.earlier_work_title} ({n_ewy})",
                )
                ewp_y, ewp_basis, ewp_conf = n_ewy, "earlier_work_proxy", "very_low"

        # G) Year column audit capture for writing dates not yet in Dickinson/NV (e.g., Hopkins, Shelley, Wordsworth writing dates)
        if ycr is not None:
            y_rel = str(ycr.year_relates_to)
            y_val = parse_year(ycr.year)
            y_prob = float(ycr.probability_pct) if ycr.probability_pct not in {"", "nan"} else 0.0
            y_conf = "high" if y_prob >= 85 else ("medium" if y_prob >= 60 else ("low" if y_prob >= 30 else "very_low"))
            if y_val is not None:
                if y_rel == "writing" and comp_y is None:
                    comp_eid = add_ev(
                        corpus, pid, cid, tvid,
                        event_type="composition",
                        year_exact=y_val, year_min=y_val, year_max=y_val,
                        precision="approximate_year" if y_prob < 90 else "exact",
                        scope="individual_poem",
                        source_type="year_column_audit",
                        source_locator=str(ycr.source or "data/corpus/year_column_audit.csv"),
                        confidence=y_conf, match_basis="poem_id",
                        notes=str(ycr.audit_note),
                    )
                    comp_y, comp_min, comp_max, comp_prec, comp_conf = y_val, y_val, y_val, ("approximate_year" if y_prob < 90 else "exact"), y_conf
                elif y_rel == "publication" and fpub_y is None:
                    fpub_eid = add_ev(
                        corpus, pid, cid, tvid,
                        event_type="first_publication",
                        year_exact=y_val, year_min=y_val, year_max=y_val,
                        precision="exact", scope="individual_poem",
                        source_type="year_column_audit",
                        source_locator=str(ycr.source or "data/corpus/year_column_audit.csv"),
                        confidence=y_conf, match_basis="poem_id",
                        notes=str(ycr.audit_note),
                    )
                    fpub_y, fpub_conf = y_val, y_conf
                elif y_rel == "book" and app_y is None and ed_y is None:
                    ed_eid = add_ev(
                        corpus, pid, cid, tvid,
                        event_type="source_edition",
                        year_exact=y_val, year_min=y_val, year_max=y_val,
                        precision="exact" if y_prob >= 85 else "approximate_year",
                        scope="containing_collection_match",
                        source_type="year_column_audit",
                        source_locator=str(ycr.source or "data/corpus/year_column_audit.csv"),
                        confidence=y_conf, match_basis="source_book_id",
                        notes=str(ycr.audit_note),
                    )
                    ed_y, ed_status, ed_conf = y_val, "verified_book_date", y_conf

        # --- Derive posthumous flag, death_capped_year, conflict_flag ---
        # Best attested publication-side event (individual first pub > documented appearance > posthumous follow-up > source edition)
        best_pub_y = fpub_y if fpub_y is not None else (app_y if app_y is not None else (nv_posthumous_y if nv_posthumous_y is not None else ed_y))
        if best_pub_y is not None and death_y is not None:
            posthumous_flag: bool | object = bool(best_pub_y > death_y)
        else:
            posthumous_flag = pd.NA

        if nv_death_capped_y is not None:
            death_capped_y: int | None = nv_death_capped_y
        elif best_pub_y is not None and death_y is not None and best_pub_y > death_y:
            death_capped_y = min(best_pub_y, death_y)
        else:
            death_capped_y = None

        # Conflict check: composition after death (allow +1 yr margin for dating rounding? Flag strictly > death_y)
        # or verified individual first publication strictly before exact composition year
        conflicts = []
        if comp_y is not None and death_y is not None and comp_y > death_y:
            conflicts.append(f"comp({comp_y})>death({death_y})")
        if comp_y is not None and fpub_y is not None and fpub_y < comp_y and comp_prec == "exact":
            conflicts.append(f"first_pub({fpub_y})<comp({comp_y})")
        conflict_flag = len(conflicts) > 0

        date_rev_status = "conflict_flagged" if conflict_flag else (
            "verified" if (comp_y is not None or fpub_y is not None or app_y is not None or ed_status in {"verified_book_date", "supported_existing"}) else "provisional_or_proxy"
        )

        prov_rows.append(
            {
                "canonical_poem_id": cid,
                "text_version_id": tvid,
                "composition_year": comp_y if comp_y is not None else pd.NA,
                "composition_year_min": comp_min if comp_min is not None else pd.NA,
                "composition_year_max": comp_max if comp_max is not None else pd.NA,
                "composition_precision": comp_prec,
                "composition_evidence_id": comp_eid,
                "first_publication_year_individual": fpub_y if fpub_y is not None else pd.NA,
                "first_publication_evidence_id": fpub_eid,
                "documented_appearance_year": app_y if app_y is not None else pd.NA,
                "appearance_evidence_id": app_eid,
                "source_edition_year": ed_y if ed_y is not None else pd.NA,
                "edition_evidence_id": ed_eid,
                "author_death_year": death_y if death_y is not None else pd.NA,
                "death_capped_year": death_capped_y if death_capped_y is not None else pd.NA,
                "earlier_work_proxy_year": ewp_y if ewp_y is not None else pd.NA,
                "legacy_working_year": l1_y if l1_y is not None else pd.NA,
                "legacy_date_basis": l1_basis,
                "posthumous_publication": posthumous_flag,
                "conflict_flag": conflict_flag,
                "date_review_status": date_rev_status,
            }
        )

        # --- Helper to emit scenario assignment ---
        def emit(
            scenario_id: str,
            ay: int | None,
            amin: int | None,
            amax: int | None,
            basis: str,
            conf: str,
            eid: str,
            notes: str = "",
        ) -> None:
            if ay is not None:
                p, scope = classify_point(ay)
                dec = decade_of(ay)
                lo, hi = (amin if amin is not None else ay), (amax if amax is not None else ay)
            elif amin is not None and amax is not None:
                p, scope = classify_interval(amin, amax)
                dec = decade_of(amin) if decade_of(amin) == decade_of(amax) else None
                lo, hi = amin, amax
            else:
                p, scope, dec, lo, hi = None, "undated_or_one_sided_bound", None, amin, amax
            assign_rows.append(
                {
                    "canonical_poem_id": cid,
                    "scenario_id": scenario_id,
                    "analysis_year": ay if ay is not None else pd.NA,
                    "analysis_year_min": lo if lo is not None else pd.NA,
                    "analysis_year_max": hi if hi is not None else pd.NA,
                    "analysis_decade": dec if dec is not None else "",
                    "analysis_period": p if p is not None else "",
                    "date_basis": basis,
                    "date_confidence": conf,
                    "evidence_id": eid,
                    "scope_status": scope,
                    "period_eligible": bool(scope == "in_window" and p is not None),
                    "notes": notes,
                }
            )

        # 1) C1_creation_working (strict: excludes death-only proxies & weak author-work proxies)
        c1_done = False
        if comp_y is not None and not (death_y is not None and comp_y > death_y):
            emit("C1_creation_working", comp_y, comp_min, comp_max, "composition", comp_conf, comp_eid)
            c1_done = True
        elif fpub_y is not None and (death_y is None or fpub_y <= death_y):
            emit("C1_creation_working", fpub_y, fpub_y, fpub_y, "lifetime_first_publication", fpub_conf, fpub_eid)
            c1_done = True
        elif app_y is not None and (death_y is None or app_y <= death_y):
            emit("C1_creation_working", app_y, app_y, app_y, "lifetime_collection_appearance", app_conf, app_eid)
            c1_done = True
        elif ed_y is not None and ed_status in {"verified_book_date", "supported_existing"} and (death_y is None or ed_y <= death_y):
            emit("C1_creation_working", ed_y, ed_y, ed_y, "lifetime_source_edition", ed_conf, ed_eid)
            c1_done = True
        else:
            emit(
                "C1_creation_working", None, None, death_y,
                "unassigned_proxy_or_posthumous_only", "none", "",
                notes="Excluded from strict C1 (only posthumous/death-capped/ambiguous/author-work proxy available)",
            )

        # 2) C2_creation_extended (PRIMARY per user protocol decision: C1 + flagged death-capped & weak proxies)
        if c1_done:
            # Copy exact C1 assignment into C2
            last = assign_rows[-1].copy()
            last["scenario_id"] = "C2_creation_extended"
            assign_rows.append(last)
        elif death_capped_y is not None:
            emit(
                "C2_creation_extended", death_capped_y, death_capped_y, death_capped_y,
                "death_capped_proxy", "low", ewp_eid or fpub_eid or app_eid or ed_eid,
                notes=f"Provisional upper-bound creation proxy capped at author death ({death_y}); actual pub={best_pub_y}",
            )
        elif ewp_y is not None and (death_y is None or ewp_y <= death_y):
            emit(
                "C2_creation_extended", ewp_y, ewp_y, ewp_y,
                f"proxy:{ewp_basis}", ewp_conf, ewp_eid,
                notes="Extended working proxy from need_verification_revised (not verified writing/first-pub)",
            )
        elif ed_y is not None:
            cy = min(ed_y, death_y) if death_y is not None else ed_y
            b_lbl = "death_capped_proxy" if (death_y is not None and ed_y > death_y) else "ambiguous_source_edition_proxy"
            emit(
                "C2_creation_extended", cy, cy, cy,
                b_lbl, "low", ed_eid,
                notes=f"Fallback ambiguous source edition proxy (ed_status={ed_status})",
            )
        elif act_y is not None:
            cy = min(act_y, death_y) if death_y is not None else act_y
            b_lbl = "death_capped_proxy" if (death_y is not None and act_y > death_y) else "legacy_working_proxy"
            emit(
                "C2_creation_extended", cy, cy, cy,
                b_lbl, "low", l1_eid,
                notes="Fallback audited working year capped at death if posthumous",
            )
        else:
            emit("C2_creation_extended", None, None, death_y, "undated", "none", "")

        # 3) C3_composition_only (diagnostic: documented composition only)
        if comp_y is not None:
            emit("C3_composition_only", comp_y, comp_min, comp_max, "composition", comp_conf, comp_eid)
        else:
            emit("C3_composition_only", None, None, None, "no_composition_evidence", "none", "")

        # 4) P1_pub_working (publication-oriented: never composition or death caps; preserves posthumous pub year!)
        if fpub_y is not None:
            emit("P1_pub_working", fpub_y, fpub_y, fpub_y, "verified_individual_first_publication", fpub_conf, fpub_eid)
        elif app_y is not None:
            emit("P1_pub_working", app_y, app_y, app_y, "documented_collection_appearance", app_conf, app_eid)
        elif nv_posthumous_y is not None:
            emit("P1_pub_working", nv_posthumous_y, nv_posthumous_y, nv_posthumous_y, "posthumous_publication_attested", "medium", "")
        elif ed_y is not None and ed_status in {"verified_book_date", "supported_existing"}:
            emit("P1_pub_working", ed_y, ed_y, ed_y, "source_edition_verified", ed_conf, ed_eid)
        elif ed_y is not None:
            emit("P1_pub_working", ed_y, ed_y, ed_y, "source_edition_proxy", ed_conf, ed_eid)
        else:
            emit("P1_pub_working", None, None, None, "no_publication_evidence", "none", "")

        # 5) P2_pub_verified (individually verified first publication only; NEVER composition/death_cap/author_work_proxy)
        if fpub_y is not None and fpub_exact:
            emit("P2_pub_verified", fpub_y, fpub_y, fpub_y, "verified_individual_first_publication", fpub_conf, fpub_eid)
        else:
            emit("P2_pub_verified", None, None, None, "no_verified_individual_first_pub", "none", "")

        # 6) L0_legacy_baseline (pre-audit Dec 28 poem year)
        if l0_y is not None:
            emit("L0_legacy_baseline", l0_y, l0_y, l0_y, "legacy_pre_audit_poem_year", "unknown", l0_eid)
        else:
            emit("L0_legacy_baseline", None, None, None, "not_in_dec28_baseline", "none", "")

        # 7) L1_audited_baseline (Dec 28 audited working year)
        if l1_y is not None:
            emit("L1_audited_baseline", l1_y, l1_y, l1_y, f"dec28:{l1_basis}", "medium" if l1_basis != "unverified_retained" else "low", l1_eid)
        else:
            emit("L1_audited_baseline", None, None, None, "not_in_dec28_baseline", "none", "")

    ev_df = pd.DataFrame(evidence_rows)
    for col in ["year_exact", "year_min", "year_max"]:
        ev_df[col] = ev_df[col].astype("Int64")

    prov_df = pd.DataFrame(prov_rows)
    for col in [
        "composition_year", "composition_year_min", "composition_year_max",
        "first_publication_year_individual", "documented_appearance_year",
        "source_edition_year", "author_death_year", "death_capped_year",
        "earlier_work_proxy_year", "legacy_working_year",
    ]:
        prov_df[col] = prov_df[col].astype("Int64")

    assign_df = pd.DataFrame(assign_rows)
    for col in ["analysis_year", "analysis_year_min", "analysis_year_max"]:
        assign_df[col] = assign_df[col].astype("Int64")

    # Core Gate G1 dating assertions
    assert prov_df["canonical_poem_id"].is_unique
    assert not assign_df.duplicated(["canonical_poem_id", "scenario_id"]).any()
    pub_v = assign_df[assign_df["scenario_id"] == "P2_pub_verified"]
    assert not pub_v["date_basis"].isin(["death_year_proxy", "death_capped_proxy", "composition", "earlier_work_proxy"]).any()
    pub_w = assign_df[assign_df["scenario_id"] == "P1_pub_working"]
    assert not pub_w["date_basis"].isin(["death_year_proxy", "death_capped_proxy", "composition"]).any()

    # Write deliverables
    ev_df.to_csv(out_dir / "date_evidence.csv", index=False)
    prov_df.to_csv(out_dir / "date_provenance.csv", index=False)
    assign_df.to_parquet(out_dir / "date_assignments.parquet", index=False)

    # --- Build date_sensitivity_report.md ---
    meta_join = canon[["canonical_poem_id", "representative_corpus", "author_id", "canonical_author_name"]].merge(
        authors[["author_id", "gender_group"]], on="author_id", how="left"
    )
    a_full = assign_df.merge(meta_join, on="canonical_poem_id", how="left")

    lines = [
        "# WP1.5 — Chronology & Date Sensitivity Report (`wp1_v1`)",
        "",
        f"**Primary analysis chronology (per explicit user protocol decision, 2026-12-30):** `{cfg['primary_scenario_id']}` (extended creation-oriented chronology, retaining clearly flagged death-capped and provisional working proxies).",
        "Both `C1_creation_working` (strict, excluding death-only/weak proxies) and `C2_creation_extended` (primary), together with all five diagnostic/baseline scenarios, are preserved in `date_assignments.parquet`.",
        "",
        f"- **Canonical works:** {len(canon):,}",
        f"- **Historical event evidence rows (`date_evidence.csv`):** {len(ev_df):,}",
        f"- **Unmatched `need_verification_revised.csv` keys:** {len(nv_unmatched)} (saved to `wp1/work/date_review_unmatched.csv`)",
        f"- **Known posthumous publications:** {int((prov_df['posthumous_publication'] == True).sum()):,}",
        f"- **Records with `death_capped_year` populated:** {int(prov_df['death_capped_year'].notna().sum()):,}",
        f"- **Date conflicts flagged (`conflict_flag=True`):** {int(prov_df['conflict_flag'].sum()):,}",
        "",
        "## 1. Scenario Coverage & Period Distribution (All Canonical Works)",
        "",
        "| Scenario | Eligible (In-Window) | % of Corpus | P1 (1798–1839) | P2 (1840–1869) | P3 (1870–1899) | P4 (1900–1929) | Out of Window | Undated / Unassigned |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    scen_order = [
        "C2_creation_extended",
        "C1_creation_working",
        "C3_composition_only",
        "P1_pub_working",
        "P2_pub_verified",
        "L1_audited_baseline",
        "L0_legacy_baseline",
    ]
    for sc in scen_order:
        sub = a_full[a_full["scenario_id"] == sc]
        elig = int(sub["period_eligible"].sum())
        pct = 100.0 * elig / len(canon)
        p1 = int((sub["analysis_period"] == "P1").sum())
        p2 = int((sub["analysis_period"] == "P2").sum())
        p3 = int((sub["analysis_period"] == "P3").sum())
        p4 = int((sub["analysis_period"] == "P4").sum())
        oow = int((sub["scope_status"] == "out_of_window").sum())
        und = int((sub["scope_status"] == "undated_or_one_sided_bound").sum())
        lines.append(f"| `{sc}` | {elig:,} | {pct:.1f}% | {p1:,} | {p2:,} | {p3:,} | {p4:,} | {oow:,} | {und:,} |")

    # C2 date basis breakdown
    lines += [
        "",
        "## 2. Primary (`C2_creation_extended`) vs. Strict (`C1_creation_working`) Basis Breakdown",
        "",
        "| Date Basis | C2 Count | C2 % | C1 Count | C1 % |",
        "|---|---:|---:|---:|---:|",
    ]
    c2_b = a_full[a_full["scenario_id"] == "C2_creation_extended"]["date_basis"].value_counts()
    c1_b = a_full[a_full["scenario_id"] == "C1_creation_working"]["date_basis"].value_counts()
    for b in sorted(set(c2_b.index) | set(c1_b.index), key=lambda x: -int(c2_b.get(x, 0))):
        n2, n1 = int(c2_b.get(b, 0)), int(c1_b.get(b, 0))
        lines.append(f"| `{b}` | {n2:,} | {100*n2/len(canon):.2f}% | {n1:,} | {100*n1/len(canon):.2f}% |")

    # Transition matrix: C2_creation_extended -> P1_pub_working
    piv = assign_df.pivot(index="canonical_poem_id", columns="scenario_id", values="analysis_period").fillna("")
    scope_piv = assign_df.pivot(index="canonical_poem_id", columns="scenario_id", values="scope_status").fillna("")

    def label_cell(p_val: str, s_val: str) -> str:
        return p_val if p_val else s_val

    c2_lbl = [label_cell(p, s) for p, s in zip(piv["C2_creation_extended"], scope_piv["C2_creation_extended"])]
    p1_lbl = [label_cell(p, s) for p, s in zip(piv["P1_pub_working"], scope_piv["P1_pub_working"])]
    l1_lbl = [label_cell(p, s) for p, s in zip(piv["L1_audited_baseline"], scope_piv["L1_audited_baseline"])]

    trans_c2_p1 = pd.crosstab(pd.Series(c2_lbl, name="C2_creation_extended"), pd.Series(p1_lbl, name="P1_pub_working"))
    lines += [
        "",
        "## 3. Period Transition Matrix: `C2_creation_extended` (rows) → `P1_pub_working` (columns)",
        "",
        trans_c2_p1.to_markdown(),
        "",
    ]

    trans_l1_c2 = pd.crosstab(pd.Series(l1_lbl, name="L1_audited_baseline"), pd.Series(c2_lbl, name="C2_creation_extended"))
    lines += [
        "## 4. Period Transition Matrix: `L1_audited_baseline` (rows) → `C2_creation_extended` (columns)",
        "",
        trans_l1_c2.to_markdown(),
        "",
    ]

    # Key author spotlight
    spotlight = [
        "Emily Dickinson",
        "Gerard Manley Hopkins",
        "Walt Whitman",
        "Felicia Hemans",
        "Thomas Moore",
        "Robert Louis Stevenson",
        "Edward Lear",
        "Thomas Hood",
    ]
    lines += [
        "## 5. Key Author Chronology Spotlight",
        "",
        "| Author | N Works | C2 Eligible (P1/P2/P3/P4) | C1 Eligible | P1 Pub Eligible (Out-of-Window) | Posthumous | Death-Capped in C2 |",
        "|---|---:|---|---:|---|---:|---:|",
    ]
    prov_meta = prov_df.merge(meta_join, on="canonical_poem_id", how="left")
    for aname in spotlight:
        sub_c2 = a_full[(a_full["canonical_author_name"] == aname) & (a_full["scenario_id"] == "C2_creation_extended")]
        sub_c1 = a_full[(a_full["canonical_author_name"] == aname) & (a_full["scenario_id"] == "C1_creation_working")]
        sub_p1 = a_full[(a_full["canonical_author_name"] == aname) & (a_full["scenario_id"] == "P1_pub_working")]
        sub_pr = prov_meta[prov_meta["canonical_author_name"] == aname]
        if not len(sub_c2):
            continue
        p_counts = "/".join(str(int((sub_c2["analysis_period"] == p).sum())) for p in ["P1", "P2", "P3", "P4"])
        p1_elig = int(sub_p1["period_eligible"].sum())
        p1_oow = int((sub_p1["scope_status"] == "out_of_window").sum())
        post_n = int((sub_pr["posthumous_publication"] == True).sum())
        dcap_n = int((sub_c2["date_basis"] == "death_capped_proxy").sum())
        lines.append(
            f"| {aname} | {len(sub_c2):,} | {int(sub_c2['period_eligible'].sum()):,} ({p_counts}) | {int(sub_c1['period_eligible'].sum()):,} | {p1_elig:,} ({p1_oow:,} OOW) | {post_n:,} | {dcap_n:,} |"
        )

    (out_dir / "date_sensitivity_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("=== WP1.5 Date Evidence & 7 Chronology Scenarios Complete ===")
    print(f"date_evidence.csv: {len(ev_df):,} rows")
    print(f"date_provenance.csv: {len(prov_df):,} rows (conflicts={int(prov_df['conflict_flag'].sum())}, posthumous={int((prov_df['posthumous_publication']==True).sum())}, death_capped={int(prov_df['death_capped_year'].notna().sum())})")
    print(f"date_assignments.parquet: {len(assign_df):,} rows ({assign_df['scenario_id'].nunique()} scenarios)")
    for sc in scen_order:
        sub = assign_df[assign_df["scenario_id"] == sc]
        print(f"  {sc:22s}: eligible={int(sub['period_eligible'].sum()):5d} | OOW={int((sub['scope_status']=='out_of_window').sum()):4d} | undated={int((sub['scope_status']=='undated_or_one_sided_bound').sum()):5d}")


if __name__ == "__main__":
    main()
