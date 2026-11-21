#!/usr/bin/env python3
"""
scripts/scratch/migrate_to_1based_indexing.py

Migrates all topic catalog data in data/topics/ from 0-based to 1-based indexing:
- Macro IDs: 0..12 -> 1..13
- Facet IDs: 0..49 -> 1..50
- Submacro IDs: M0.A -> M1.A, M12.B -> M13.B
- Updates all parent/child IDs, list references, and column names.
- Eliminates zero-padding everywhere (e.g. M1 not M01, F1 not F01).
- Creates backups in data/topics/backup_0based/.
"""

import json
import shutil
import re
from pathlib import Path
import pandas as pd
import numpy as np

DATA_DIR = Path("data/topics")
BACKUP_DIR = DATA_DIR / "backup_0based"
BACKUP_DIR.mkdir(parents=True, exist_ok=True)

def backup_file(filename: str):
    src = DATA_DIR / filename
    if src.exists():
        dst = BACKUP_DIR / filename
        shutil.copy2(src, dst)
        print(f"Backed up {src} -> {dst}")

def migrate_macro_catalog():
    fname = "two_tier_macro_catalog.csv"
    backup_file(fname)
    df = pd.read_csv(DATA_DIR / fname)
    df["macro_id"] = df["macro_id"] + 1
    
    # Update macro_title if it has "Macro Pillar X:"
    def update_macro_title(t):
        return re.sub(r"Macro Pillar (\d+):", lambda m: f"Macro Pillar {int(m.group(1)) + 1}:", str(t))
    df["macro_title"] = df["macro_title"].apply(update_macro_title)
    
    # Update member_facet_ids: "8, 43, 48" -> "9, 44, 49"
    def shift_fids(ids_str):
        if pd.isna(ids_str):
            return ids_str
        parts = [p.strip() for p in str(ids_str).split(",")]
        new_parts = [str(int(p) + 1) for p in parts if p.isdigit()]
        return ", ".join(new_parts)
    df["member_facet_ids"] = df["member_facet_ids"].apply(shift_fids)
    
    df.to_csv(DATA_DIR / fname, index=False)
    print(f"Updated {fname}: macro_id range {df['macro_id'].min()}..{df['macro_id'].max()}")

def migrate_detailed_catalog():
    fname = "two_tier_detailed_catalog.csv"
    backup_file(fname)
    df = pd.read_csv(DATA_DIR / fname)
    df["facet_id"] = df["facet_id"] + 1
    df["parent_macro_id"] = df["parent_macro_id"] + 1
    
    def update_macro_title(t):
        return re.sub(r"Macro Pillar (\d+):", lambda m: f"Macro Pillar {int(m.group(1)) + 1}:", str(t))
    df["parent_macro_title"] = df["parent_macro_title"].apply(update_macro_title)
    
    df.to_csv(DATA_DIR / fname, index=False)
    print(f"Updated {fname}: facet_id range {df['facet_id'].min()}..{df['facet_id'].max()}, parent_macro_id range {df['parent_macro_id'].min()}..{df['parent_macro_id'].max()}")

def migrate_submacro_catalog():
    fname = "two_tier_submacro_catalog.csv"
    backup_file(fname)
    df = pd.read_csv(DATA_DIR / fname)
    
    def shift_submacro_id(sm_id):
        m = re.match(r"^M(\d+)\.([A-Z])$", str(sm_id).strip())
        if m:
            return f"M{int(m.group(1)) + 1}.{m.group(2)}"
        return sm_id
    
    df["submacro_id"] = df["submacro_id"].apply(shift_submacro_id)
    df["parent_macro_id"] = df["parent_macro_id"] + 1
    
    def update_macro_title(t):
        return re.sub(r"Macro Pillar (\d+):", lambda m: f"Macro Pillar {int(m.group(1)) + 1}:", str(t))
    df["parent_macro_title"] = df["parent_macro_title"].apply(update_macro_title)
    
    def shift_fids(ids_str):
        if pd.isna(ids_str):
            return ids_str
        parts = [p.strip() for p in str(ids_str).split(",")]
        new_parts = [str(int(p) + 1) for p in parts if p.isdigit()]
        return ", ".join(new_parts)
    df["facet_ids"] = df["facet_ids"].apply(shift_fids)
    
    df.to_csv(DATA_DIR / fname, index=False)
    print(f"Updated {fname}: submacro_id sample {df['submacro_id'].head(3).tolist()}, parent_macro_id range {df['parent_macro_id'].min()}..{df['parent_macro_id'].max()}")

def migrate_crosswalk():
    fname = "two_tier_hierarchy_crosswalk.csv"
    backup_file(fname)
    df = pd.read_csv(DATA_DIR / fname)
    df["facet_id"] = df["facet_id"] + 1
    df["parent_macro_id"] = df["parent_macro_id"] + 1
    def update_macro_title(t):
        return re.sub(r"Macro Pillar (\d+):", lambda m: f"Macro Pillar {int(m.group(1)) + 1}:", str(t))
    df["parent_macro_title"] = df["parent_macro_title"].apply(update_macro_title)
    df.to_csv(DATA_DIR / fname, index=False)
    print(f"Updated {fname}")

def migrate_decadal_trends():
    fname = "two_tier_decadal_trends.csv"
    backup_file(fname)
    df = pd.read_csv(DATA_DIR / fname)
    df["pillar_id"] = df["pillar_id"] + 1
    def update_title(t):
        return re.sub(r"Macro Pillar (\d+):", lambda m: f"Macro Pillar {int(m.group(1)) + 1}:", str(t))
    df["title"] = df["title"].apply(update_title)
    df.to_csv(DATA_DIR / fname, index=False)
    print(f"Updated {fname}: pillar_id range {df['pillar_id'].min()}..{df['pillar_id'].max()}")

def migrate_assignments():
    for ext in ["parquet", "csv"]:
        fname = f"two_tier_assignments_all.{ext}"
        src = DATA_DIR / fname
        if not src.exists():
            continue
        backup_file(fname)
        df = pd.read_parquet(src) if ext == "parquet" else pd.read_csv(src)
        
        df["primary_macro_id"] = df["primary_macro_id"] + 1
        if "secondary_macro_id" in df.columns:
            df["secondary_macro_id"] = df["secondary_macro_id"].apply(lambda x: x + 1 if pd.notna(x) and x >= 0 else x)
        df["primary_facet_id"] = df["primary_facet_id"] + 1
        if "secondary_facet_id" in df.columns:
            df["secondary_facet_id"] = df["secondary_facet_id"].apply(lambda x: x + 1 if pd.notna(x) and x >= 0 else x)
        
        def update_title(t):
            if pd.isna(t):
                return t
            return re.sub(r"Macro Pillar (\d+):", lambda m: f"Macro Pillar {int(m.group(1)) + 1}:", str(t))
        if "primary_macro_title" in df.columns:
            df["primary_macro_title"] = df["primary_macro_title"].apply(update_title)
        if "secondary_macro_title" in df.columns:
            df["secondary_macro_title"] = df["secondary_macro_title"].apply(update_title)
            
        if ext == "parquet":
            df.to_parquet(src, index=False)
        else:
            df.to_csv(src, index=False)
        print(f"Updated {fname}: primary_macro_id {df['primary_macro_id'].min()}..{df['primary_macro_id'].max()}, primary_facet_id {df['primary_facet_id'].min()}..{df['primary_facet_id'].max()}")

def migrate_author_thematic_profiles():
    fname = "author_thematic_profiles.csv"
    if not (DATA_DIR / fname).exists():
        return
    backup_file(fname)
    df = pd.read_csv(DATA_DIR / fname)
    if "dominant_macro_id" in df.columns:
        df["dominant_macro_id"] = df["dominant_macro_id"] + 1
    if "secondary_macro_id" in df.columns:
        df["secondary_macro_id"] = df["secondary_macro_id"].apply(lambda x: x + 1 if pd.notna(x) and x >= 0 else x)
    
    # Rename M0_prob -> M1_prob, M1_prob -> M2_prob etc.
    rename_cols = {}
    for mid in range(12, -1, -1):
        old_prob = f"M{mid}_prob"
        new_prob = f"M{mid+1}_prob"
        old_title = f"M{mid}_title"
        new_title = f"M{mid+1}_title"
        if old_prob in df.columns:
            rename_cols[old_prob] = new_prob
        if old_title in df.columns:
            rename_cols[old_title] = new_title
    df = df.rename(columns=rename_cols)
    df.to_csv(DATA_DIR / fname, index=False)
    print(f"Updated {fname}")

def migrate_synthesized_titles():
    # JSON
    jname = "synthesized_scholarly_titles.json"
    if (DATA_DIR / jname).exists():
        backup_file(jname)
        with open(DATA_DIR / jname) as f:
            data = json.load(f)
        
        new_data = {}
        if "macros" in data:
            new_data["macros"] = {str(int(k) + 1): v for k, v in data["macros"].items()}
        if "facets" in data:
            new_data["facets"] = {str(int(k) + 1): v for k, v in data["facets"].items()}
        if "submacros" in data:
            new_sub = {}
            for k, v in data["submacros"].items():
                m = re.match(r"^M(\d+)\.([A-Z])$", k)
                if m:
                    new_k = f"M{int(m.group(1)) + 1}.{m.group(2)}"
                else:
                    new_k = k
                new_sub[new_k] = v
            new_data["submacros"] = new_sub
        
        with open(DATA_DIR / jname, "w") as f:
            json.dump(new_data, f, indent=2)
        print(f"Updated {jname}")
        
    # CSV
    cname = "synthesized_scholarly_titles.csv"
    if (DATA_DIR / cname).exists():
        backup_file(cname)
        df = pd.read_csv(DATA_DIR / cname)
        def shift_id(row):
            t = row.get("tier", "")
            orig_id = row.get("item_id", "")
            if str(orig_id).isdigit():
                return int(orig_id) + 1
            m = re.match(r"^M(\d+)\.([A-Z])$", str(orig_id))
            if m:
                return f"M{int(m.group(1)) + 1}.{m.group(2)}"
            return orig_id
        df["item_id"] = df.apply(shift_id, axis=1)
        df.to_csv(DATA_DIR / cname, index=False)
        print(f"Updated {cname}")

def main():
    print("Starting 1-based indexing migration...")
    migrate_macro_catalog()
    migrate_detailed_catalog()
    migrate_submacro_catalog()
    migrate_crosswalk()
    migrate_decadal_trends()
    migrate_assignments()
    migrate_author_thematic_profiles()
    migrate_synthesized_titles()
    print("1-based indexing migration complete!")

if __name__ == "__main__":
    main()
