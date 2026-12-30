#!/usr/bin/env python3
"""WP1.3 — Normalize author identities and compile sourced biographical metadata."""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "wp1/config/wp1_config.yaml"

# Explicit joint-author definitions (9 entities verified across Corpus A & B)
JOINT_AUTHORS: dict[str, dict] = {
    "Bliss Carman & Richard Hovey": {
        "component_authors": ["Bliss Carman", "Richard Hovey"],
        "gender_group": "man",
        "notes": "Joint Canadian/US co-authored volumes (Songs from Vagabondia series); both authors men.",
    },
    "Charlotte, Emily & Anne Brontë": {
        "component_authors": ["Charlotte Brontë", "Emily Brontë", "Anne Brontë"],
        "gender_group": "woman",
        "notes": "Joint volume Poems by Currer, Ellis, and Acton Bell (1846); all three authors women. Vital dates on source record reflect Charlotte (1816-1855); Emily (1818-1848), Anne (1820-1849).",
    },
    "William Wordsworth & Samuel Taylor Coleridge": {
        "component_authors": ["William Wordsworth", "Samuel Taylor Coleridge"],
        "gender_group": "man",
        "notes": "Joint volume Lyrical Ballads (1798); both authors men. Exposes both Wordsworth and Coleridge in Corpus A.",
    },
    "Ann Taylor and Jane Taylor": {
        "component_authors": ["Ann Taylor", "Jane Taylor"],
        "gender_group": "woman",
        "notes": "Jointly authored volumes (Original Poems for Infant Minds, etc.); both authors women.",
    },
    "Charles Dickens and William Makepeace Thackeray": {
        "component_authors": ["Charles Dickens", "William Makepeace Thackeray"],
        "gender_group": "man",
        "notes": "Jointly attributed verse entry in Corpus B; both authors men.",
    },
    "Charles Lamb and Mary Lamb": {
        "component_authors": ["Charles Lamb", "Mary Lamb"],
        "gender_group": "mixed_joint",
        "notes": "Joint volume Poetry for Children (1809); mixed-sex co-authorship (man and woman); excluded from binary woman/man contrast and reported separately as mixed_joint.",
    },
    "Frank E. Smedley and Edmund Yates": {
        "component_authors": ["Frank E. Smedley", "Edmund Yates"],
        "gender_group": "man",
        "notes": "Joint volume Mirth and Metre (1855); both authors men.",
    },
    "Hannah Townsend and Mary Townsend": {
        "component_authors": ["Hannah Townsend", "Mary Townsend"],
        "gender_group": "woman",
        "notes": "Jointly authored verse volume in Corpus B; both authors women.",
    },
    "James Smith and Horace Smith": {
        "component_authors": ["James Smith", "Horace Smith"],
        "gender_group": "man",
        "notes": "Joint volume Rejected Addresses (1812); both authors men.",
    },
}

# Verified partial-vital-date biographical notes (never invent undocumented exact years)
PARTIAL_VITAL_NOTES: dict[str, tuple[str, str]] = {
    "Perry Honce McGee": (
        "Project Gutenberg #64030 / My Valued Ruby (Washington, PA, 1920); web biographical audit 2026-12-30",
        "Early 20th-c. African American poet (fl. 1920); exact birth and death years undocumented in standard references.",
    ),
    "T. F. Young": (
        "Wikisource / Hunter, Rose & Co. Canada and Other Poems (Toronto, 1887); web biographical audit 2026-12-30",
        "Thomas Frederick Young (d. 1940); exact birth year undocumented in standard references.",
    ),
    "James Parkerson": (
        "Project Gutenberg #32276 / Norwich poetical works (fl. 1806-1820); web biographical audit 2026-12-30",
        "Norwich poet active early 1800s; exact birth and death years undocumented in standard references.",
    ),
    "Elizabeth Dimond": (
        "Project Gutenberg #64093 / A Christmas Offering (1847); web biographical audit 2026-12-30",
        "PG #64093 notes writing in her 84th year in Dec 1847 (born ca. 1763-1764); exact birth and death years undocumented.",
    ),
}

# Known author name aliases across corpora, Dec 28 CSVs, and Norton 5th ed.
EXPLICIT_ALIASES: dict[str, str] = {
    "Alfred Tennyson": "Alfred, Lord Tennyson",
    "Alfred, Lord Tennyson": "Alfred, Lord Tennyson",
    "H. D.": "H. D. (Hilda Doolittle)",
    "H.D. (Hilda Doolittle)": "H. D. (Hilda Doolittle)",
    "H.D.": "H. D. (Hilda Doolittle)",
    "Hilda Doolittle": "H. D. (Hilda Doolittle)",
    "W. B. Yeats": "William Butler Yeats",
    "W.B. Yeats": "William Butler Yeats",
    "William Butler Yeats": "William Butler Yeats",
    "T.S. Eliot": "T. S. Eliot",
    "Thomas Stearns Eliot": "T. S. Eliot",
    "e. e. cummings": "E. E. Cummings",
    "E.E. Cummings": "E. E. Cummings",
    "A.E. Housman": "A. E. Housman",
    "D.H. Lawrence": "D. H. Lawrence",
    "A.A. Milne": "A. A. Milne",
    "George Gordon, Lord Byron": "Lord Byron",
    "George Gordon Byron": "Lord Byron",
    "Lord Byron (George Gordon)": "Lord Byron",
    "Byron": "Lord Byron",
    "Lady Wilde": "Lady Wilde (Jane Francesca Wilde)",
    "Jane Francesca Wilde": "Lady Wilde (Jane Francesca Wilde)",
    "Speranza": "Lady Wilde (Jane Francesca Wilde)",
    "Thomas Frederick Young": "T. F. Young",
    "A. Mary F. Robinson": "A. Mary F. Robinson",
    "Agnes Mary Frances Robinson": "A. Mary F. Robinson",
    "Mary Robinson": "Mary Robinson",
    "Mary Darby Robinson": "Mary Robinson",
    "Letitia Elizabeth Landon": "Letitia Elizabeth Landon",
    "L. E. L.": "Letitia Elizabeth Landon",
    "L.E.L.": "Letitia Elizabeth Landon",
    "Felicia Dorothea Hemans": "Felicia Hemans",
    "Elizabeth Barrett Browning": "Elizabeth Barrett Browning",
    "Paul Laurence Dunbar": "Paul Laurence Dunbar",
    "James Weldon Johnson": "James Weldon Johnson",
    "Countess of Blessington": "Marguerite, Countess of Blessington",
    "Marguerite Gardiner, Countess of Blessington": "Marguerite, Countess of Blessington",
    "E. Nesbit": "Edith Nesbit",
    "Laurence Hope": "Laurence Hope (Adela Florence Nicolson)",
}


def norm_key(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s))
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def map_literary_tradition(geo: str) -> str:
    g = str(geo).strip()
    if not g or g.lower() in {"unknown", "nan", "none"}:
        return "Unknown"
    if "/" in g:
        return "Multiple"
    mapping = {
        "England": "British",
        "Scotland": "British",
        "Wales": "British",
        "United Kingdom": "British",
        "Great Britain": "British",
        "Ireland": "Irish",
        "United States": "US",
        "Canada": "Canadian",
        "Australia": "Australian",
        "India": "Other Anglophone",
        "New Zealand": "Other Anglophone",
        "Jamaica": "Other Anglophone",
    }
    return mapping.get(g, "Other Anglophone")


def map_gender(sex_val: str, canonical_name: str) -> str:
    if canonical_name in JOINT_AUTHORS:
        return JOINT_AUTHORS[canonical_name]["gender_group"]
    s = str(sex_val).strip().lower()
    if s in {"female", "woman", "f"}:
        return "woman"
    if s in {"male", "man", "m"}:
        return "man"
    if "male" in s and "female" in s:
        return "mixed_joint"
    return "unknown"


def main() -> None:
    cfg = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8"))
    work_dir = ROOT / cfg["paths"]["work_dir"]
    out_dir = ROOT / cfg["paths"]["output_dir"]

    act = pd.read_parquet(work_dir / "source_records_active.parquet")
    dec28 = pd.read_parquet(work_dir / "source_records_dec28.parquet")
    exp_df = pd.read_csv(ROOT / cfg["paths"]["corpus_b_expansion_manifest"], dtype="string")
    exp_authors = set(exp_df["author"].dropna().astype(str))
    exp_ver_map = dict(zip(exp_df["author"].astype(str), exp_df["verification_source"].astype(str)))

    # Check if any Dec 28 author disappeared completely after cleaning (for full exposure accounting)
    active_authors = sorted(act["author"].astype(str).unique())
    dec28_a_authors = set(dec28.loc[dec28["corpus"] == "A", "author"].astype(str).unique())
    dec28_b_authors = set(dec28.loc[dec28["corpus"] == "B", "author"].astype(str).unique())
    dec28_only_authors = sorted((dec28_a_authors | dec28_b_authors) - set(active_authors))

    # Build exposed-in-A set: every Dec 28 A author + active A author + component authors of A joint entries
    active_a_authors = set(act.loc[act["corpus"] == "A", "author"].astype(str).unique())
    active_b_authors = set(act.loc[act["corpus"] == "B", "author"].astype(str).unique())
    exposed_in_a_names = set(dec28_a_authors) | set(active_a_authors)
    for jname, jinfo in JOINT_AUTHORS.items():
        if jname in exposed_in_a_names:
            for comp in jinfo["component_authors"]:
                exposed_in_a_names.add(comp)

    all_canonical_names = sorted(set(active_authors) | set(dec28_only_authors))

    # Assign deterministic stable author_id sorted alphabetically by normalized canonical name
    author_rows = []
    alias_rows = []
    name_to_id: dict[str, str] = {}

    for idx, cname in enumerate(all_canonical_names, start=1):
        aid = f"auth_{idx:04d}"
        name_to_id[cname] = aid

        sub_act = act[act["author"] == cname]
        sub_dec = dec28[dec28["author"] == cname]
        in_act_a = cname in active_a_authors
        in_act_b = cname in active_b_authors
        in_dec_a = cname in dec28_a_authors
        exposed_a = (cname in exposed_in_a_names) or any(
            comp in exposed_in_a_names for comp in JOINT_AUTHORS.get(cname, {}).get("component_authors", [])
        )

        # Vital dates, nationality, country, sex from active records (or Dec 28 fallback if excluded-only)
        if len(sub_act):
            births = sub_act["birth"].dropna().unique()
            deaths = sub_act["death"].dropna().unique()
            birth_val = int(births[0]) if len(births) else pd.NA
            death_val = int(deaths[0]) if len(deaths) else pd.NA
            nat_vals = sorted(sub_act["nationality"].dropna().astype(str).unique())
            cty_vals = sorted(sub_act["country"].dropna().astype(str).unique())
            sex_vals = sorted(sub_act["sex"].dropna().astype(str).unique())
            geo = " / ".join(nat_vals) if len(nat_vals) == 1 else "; ".join(nat_vals)
            cty_orig = "; ".join(cty_vals)
            sex_raw = sex_vals[0] if sex_vals else ""
        else:
            birth_val = pd.NA
            death_val = pd.NA
            cty_vals = sorted(sub_dec["country"].dropna().astype(str).unique()) if len(sub_dec) else []
            geo = "; ".join(cty_vals)
            cty_orig = geo
            sex_raw = ""

        # If H. D. has country='United States / England' and nationality='United States', preserve multi-association
        if cty_orig and "/" in cty_orig and "/" not in geo:
            geo = cty_orig

        is_joint = cname in JOINT_AUTHORS
        authorship_status = "joint" if is_joint else "single"
        comp_authors = "; ".join(JOINT_AUTHORS[cname]["component_authors"]) if is_joint else ""
        gender_group = map_gender(sex_raw, cname)
        tradition = map_literary_tradition(geo)

        # Provenance sources
        if cname in PARTIAL_VITAL_NOTES:
            bio_src, note_extra = PARTIAL_VITAL_NOTES[cname]
            meta_status = "partial_vital_dates"
        elif cname in exp_authors:
            bio_src = f"corpus_b_expansion_111_manifest ({exp_ver_map.get(cname, 'bibliographic_audit_2026-12-30')})"
            note_extra = ""
            meta_status = "verified" if (pd.notna(birth_val) and pd.notna(death_val)) else "partial_vital_dates"
        elif in_act_a:
            bio_src = "src/author_audit.py AUTHOR_VITAL_DATES (bibliographic registry, accessed 2026-12-21)"
            note_extra = ""
            meta_status = "verified" if (pd.notna(birth_val) and pd.notna(death_val)) else "partial_vital_dates"
        else:
            bio_src = "Corpus B curated author metadata (data/corpus_b_separate/corpus_b_poems.parquet, audited 2026-12-30)"
            note_extra = ""
            meta_status = "verified" if (pd.notna(birth_val) and pd.notna(death_val)) else "partial_vital_dates"

        if is_joint:
            note_extra = (JOINT_AUTHORS[cname]["notes"] + (" " + note_extra if note_extra else "")).strip()
            if meta_status == "verified":
                meta_status = "verified_joint_entity"

        gender_src = (
            "Joint authorship biographical documentation (2026-12-30)"
            if is_joint
            else ("src/author_audit.py AUTHOR_VITAL_DATES (biographical reference)" if in_act_a else "Corpus B biographical registry (audited 2026-12-30)")
        )
        geo_src = (
            f"Retained corpus country/nationality ({cty_orig}); mapped to operational literary_tradition={tradition}"
            if cty_orig
            else "Unknown"
        )

        # Collect aliases pointing to this canonical author
        my_aliases = sorted(
            {cname} | {alias for alias, target in EXPLICIT_ALIASES.items() if target == cname}
        )

        author_rows.append(
            {
                "author_id": aid,
                "canonical_author_name": cname,
                "author_aliases": " | ".join(my_aliases),
                "birth_year": birth_val,
                "death_year": death_val,
                "biography_source": bio_src,
                "gender_group": gender_group,
                "gender_source": gender_src,
                "country_original": cty_orig,
                "geographic_association": geo,
                "literary_tradition": tradition,
                "geography_source": geo_src,
                "authorship_status": authorship_status,
                "component_authors": comp_authors,
                "in_active_a": in_act_a,
                "in_active_b": in_act_b,
                "in_dec28_a": in_dec_a,
                "author_exposed_in_a": exposed_a,
                "metadata_status": meta_status,
                "notes": note_extra,
            }
        )

        for al in my_aliases:
            alias_rows.append(
                {
                    "raw_author_name": al,
                    "normalized_key": norm_key(al),
                    "author_id": aid,
                    "canonical_author_name": cname,
                    "alias_source": "canonical_exact" if al == cname else "curated_alias_map",
                }
            )

    author_df = pd.DataFrame(author_rows)
    author_df["birth_year"] = author_df["birth_year"].astype("Int64")
    author_df["death_year"] = author_df["death_year"].astype("Int64")
    alias_df = pd.DataFrame(alias_rows).drop_duplicates(["raw_author_name", "author_id"]).reset_index(drop=True)

    # Validate many-to-one mapping: every active record resolves to exactly one author_id
    act_mapped = act["author"].map(name_to_id)
    assert act_mapped.notna().all(), "Unmatched active author strings!"
    assert not alias_df["raw_author_name"].duplicated().any(), "Conflicting alias mapped to multiple author_ids!"

    # Validate vital dates sanity where both present
    both_vital = author_df["birth_year"].notna() & author_df["death_year"].notna()
    bad_vital = author_df[both_vital & (author_df["death_year"] <= author_df["birth_year"])]
    assert len(bad_vital) == 0, f"Invalid birth/death order: {bad_vital[['canonical_author_name','birth_year','death_year']]}"

    # Write outputs
    author_df.to_csv(out_dir / "author_metadata.csv", index=False)
    alias_df.to_csv(out_dir / "author_alias_map.csv", index=False)

    # Also write author_id onto accepted_records for downstream stages
    act_with_auth = act.copy()
    act_with_auth["author_id"] = act_with_auth["author"].map(name_to_id)
    act_with_auth.to_parquet(work_dir / "accepted_records.parquet", index=False)

    print("=== WP1.3 Author Registry Complete ===")
    print(f"Total author entities: {len(author_df)} (active: {len(active_authors)}, dec28-only excluded: {len(dec28_only_authors)})")
    print("Gender groups:", author_df["gender_group"].value_counts().to_dict())
    print("Authorship status:", author_df["authorship_status"].value_counts().to_dict())
    print("Literary tradition:", author_df["literary_tradition"].value_counts().to_dict())
    print("Metadata status:", author_df["metadata_status"].value_counts().to_dict())
    print("Authors exposed in A (incl. joint components):", int(author_df["author_exposed_in_a"].sum()))
    print(
        "Active B authors exposed in A (B1 candidates):",
        author_df.loc[author_df["in_active_b"] & author_df["author_exposed_in_a"], "canonical_author_name"].tolist(),
    )


if __name__ == "__main__":
    main()
