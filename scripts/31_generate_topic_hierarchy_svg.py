#!/usr/bin/env python3
"""
Generate publication-quality interactive SVG visualization of the Two-Tier Topic Hierarchy.
Visualizes 13 Macro Thematic Pillars and 45 Detailed Facets.
Node circle area is mathematically proportional to Corpus Prior Probability Pr(Topic).
"""

import math
import html
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.metrics.pairwise import cosine_similarity

# Paths
ROOT = Path(__file__).resolve().parent.parent
MACRO_CSV = ROOT / "data/topics/two_tier_macro_catalog.csv"
FACET_CSV = ROOT / "data/topics/two_tier_detailed_catalog.csv"
ASSIGN_PARQUET = ROOT / "data/topics/two_tier_assignments_all.parquet"
EMB_NPY = ROOT / "data/cache/parsed_poems_embeddings.npy"
OUTPUT_SVG = ROOT / "outputs/topic_discovery/poetry_two_tier_topic_hierarchy.svg"
OUTPUT_SVG.parent.mkdir(parents=True, exist_ok=True)

# Load data
macro_df = pd.read_csv(MACRO_CSV)
facet_df = pd.read_csv(FACET_CSV)
assign_df = pd.read_parquet(ASSIGN_PARQUET)
embeddings = np.load(EMB_NPY)

# Compute macro centroids & pairwise cosine similarities
macro_ids = sorted(macro_df["macro_id"].unique().tolist())
macro_centroids = []
for m_id in macro_ids:
    idx = assign_df[assign_df["primary_macro_id"] == m_id].index
    cent = np.mean(embeddings[idx], axis=0) if len(idx) > 0 else np.zeros(embeddings.shape[1])
    cent = cent / (np.linalg.norm(cent) + 1e-9)
    macro_centroids.append(cent)
macro_centroids = np.array(macro_centroids)
macro_sim = cosine_similarity(macro_centroids)

# Clean, scholarly display names for the 13 Macro Pillars
MACRO_TITLES = {
    1: "Chivalric Romance, Epic Myth & Narrative Saga",
    2: "Dialect, Oral Ballad & Vernacular Monologue",
    3: "War, Liberty, Abolition & Pioneer Spirit",
    4: "Italian Renaissance Verse Tragedy & Mythic Drama",
    5: "Realist Epitaphs & Victorian Social Satire",
    6: "Seasonal Pastoral, Orchards & Arboreal Lyric",
    7: "Nocturne, Cosmos, Mountain Sublime & Waterways",
    8: "Oceanic Voyages & Pelagic Maritime",
    9: "Aesthetic Personas, Decadence & Theatrical Portraiture",
    10: "Romantic Passion, Roses & Aesthetic Lyricism",
    11: "Elegiac Mourning, Faith & Memento Mori",
    12: "Avian Lyric, Harmonious Music & Choral Hymns",
    13: "Sacred Devotion, Italianate Sonnets & Calvary Faith",
}
# Fallback or update from catalog if available
if "macro_short_title" in macro_df.columns:
    for _, r in macro_df.iterrows():
        if pd.notna(r["macro_short_title"]):
            MACRO_TITLES[int(r["macro_id"])] = str(r["macro_short_title"])
elif "macro_title" in macro_df.columns:
    for _, r in macro_df.iterrows():
        MACRO_TITLES[int(r["macro_id"])] = r["macro_title"]

# Clean, scholarly display names for Detailed Facets
FACET_TITLES = {
    1: "Victorian Colloquial & Dramatic",
    2: "Marmion & Summer Meadows",
    3: "Seasonal Cycle: Spring & Autumn",
    4: "Ocean Voyages & Sails",
    5: "African-American Dialect",
    6: "Starlight & Moonlit Night",
    7: "Spoon River Cemetery Epitaphs",
    8: "Lear Nonsense & Society Manners",
    9: "Norse Saga & Chivalric Sword",
    10: "Coastal Bay & Anchorage",
    11: "Abolition, Freedom & Pioneers",
    12: "Elegiac Grief & Mourning",
    13: "Battlefields & Soldier Lads",
    14: "Divine Grace & Sacred Hymn",
    15: "Classical Drama & Roman Tragedy",
    16: "National Banners & Marching Song",
    17: "Italianate Sonnets & Dante",
    18: "Romantic Passion & Kisses",
    19: "Calvary, Christ & Prayer",
    20: "Songs of Enduring Love",
    21: "Visions & Shadowy Dreams",
    22: "Roses, Petals & Gardens",
    23: "Endymion & Forest Epics",
    24: "Eternity & Immortality",
    25: "Skylarks & Nightingales",
    26: "Barrack-Room Ballads",
    27: "Shelleyan Spirit & Panthea",
    28: "Sacred Choirs & Jubilate",
    29: "Aurora Leigh & Victorian Marriage",
    30: "Caged Birds & Robin Song",
    31: "Eternity & Cosmic Solitude",
    32: "Whitmanesque Comradeship",
    33: "Sunlit Youth & Family",
    34: "Ideal Light & Sublime Spirit",
    35: "Orchard Trees & Woodlands",
    36: "Memento Mori & Reflection",
    37: "Decadent Doll & Eulalie",
    38: "Autumn Fruit & Hesperides",
    39: "Sensuous Love & Katie",
    40: "Rivers, Streams & Swans",
    41: "Mountain Heights & Trails",
    42: "Memory, Dawn & Wonder",
    43: "Aesthetic Pierrot & Youth",
    44: "Wilderness & Wonderland",
    45: "Choral Ballads & Song",
}
if "short_title" in facet_df.columns:
    for _, r in facet_df.iterrows():
        if pd.notna(r["short_title"]):
            FACET_TITLES[int(r["facet_id"])] = str(r["short_title"])

# Thematic Color Mapping (Macro -> Color Hex & Accent)
COLOR_PALETTE = {
    1: {"base": "#E11D48", "light": "#FDA4AF", "dark": "#9F1239", "family": "Heroic & Romance"},
    2: {"base": "#B45309", "light": "#FDE68A", "dark": "#78350F", "family": "Dialect & Ballad"},
    3: {"base": "#F97316", "light": "#FDBA74", "dark": "#C2410C", "family": "Martial & Liberty"},
    4: {"base": "#9333EA", "light": "#E9D5FF", "dark": "#6B21A8", "family": "Tragedy & Drama"},
    5: {"base": "#84CC16", "light": "#BEF264", "dark": "#4D7C0F", "family": "Realism & Satire"},
    6: {"base": "#10B981", "light": "#6EE7B7", "dark": "#047857", "family": "Nature & Pastoral"},
    7: {"base": "#0284C7", "light": "#7DD3FC", "dark": "#0369A1", "family": "Cosmos & Waterways"},
    8: {"base": "#0D9488", "light": "#5EEAD4", "dark": "#0F766E", "family": "Maritime Voyages"},
    9: {"base": "#D946EF", "light": "#F5D0FE", "dark": "#A21CAF", "family": "Aestheticism & Decadence"},
    10: {"base": "#EC4899", "light": "#FBCFE8", "dark": "#BE185D", "family": "Love & Lyric"},
    11: {"base": "#8B5CF6", "light": "#C4B5FD", "dark": "#5B21B6", "family": "Devotion & Elegy"},
    12: {"base": "#F59E0B", "light": "#FCD34D", "dark": "#B45309", "family": "Music & Birdsong"},
    13: {"base": "#4F46E5", "light": "#C7D2FE", "dark": "#3730A3", "family": "Sacred Devotion & Sonnets"},
}

# Probability to Radius Scaling: Area = pi * r^2 = C * Prior
RADIUS_K = 126.4
def calc_radius(prior):
    return max(13.0, RADIUS_K * math.sqrt(prior))

# Spatial Coordinates for Macro Centers (Width=2600, Height=1750)
macro_coords = {
    1: (640, 920),    # Macro 1: Chivalric Romance & Epic (8 facets)
    2: (280, 1420),   # Macro 2: Dialect & Oral Ballad (3 facets)
    3: (380, 420),    # Macro 3: War, Liberty & Pioneers (2 facets)
    4: (200, 850),    # Macro 4: Italian Verse Tragedy (1 facet - Cenci)
    5: (1120, 310),   # Macro 5: Realist Epitaphs & Victorian Satire (2 facets - Spoon River & Lear)
    6: (2180, 420),   # Macro 6: Seasonal Pastoral & Orchards (4 facets)
    7: (2220, 950),   # Macro 7: Nocturne, Cosmos & Waters (6 facets)
    8: (2260, 1450),  # Macro 8: Oceanic Maritime (1 facet - Whitman Sea-Drift)
    9: (1680, 320),   # Macro 9: Aestheticism & Decadence (3 facets)
    10: (1680, 720),  # Macro 10: Romantic Passion & Roses (3 facets)
    11: (1180, 1220), # Macro 11: Elegiac Mourning & Faith (5 facets)
    12: (1740, 1220), # Macro 12: Avian Lyric & Melody (4 facets)
    13: (1150, 720),  # Macro 13: Sacred Devotion & Italianate Sonnets (3 facets)
}

# Compute all Facet Coordinates
facet_coords = {}
facet_angles = {}
for m_id, (mx, my) in macro_coords.items():
    sub_df = facet_df[facet_df["parent_macro_id"] == m_id]
    n = len(sub_df)
    r_m = calc_radius(macro_df.loc[macro_df["macro_id"] == m_id, "corpus_prior_probability"].values[0])
    
    if n == 1:
        f_row = sub_df.iloc[0]
        f_id = int(f_row["facet_id"])
        # Orient outward from canvas center (1300, 875)
        ang = math.atan2(my - 875, mx - 1300)
        dist = r_m + calc_radius(f_row["corpus_prior_probability"]) + 65
        fx = mx + dist * math.cos(ang)
        fy = my + dist * math.sin(ang)
        facet_coords[f_id] = (fx, fy)
        facet_angles[f_id] = ang
    elif n == 2:
        dist = r_m + 85
        angles = [-math.pi * 0.35, math.pi * 0.35] if m_id in [2, 4] else [math.pi * 0.75, math.pi * 1.25]
        for i, (_, f_row) in enumerate(sub_df.iterrows()):
            f_id = int(f_row["facet_id"])
            ang = angles[i]
            fx = mx + dist * math.cos(ang)
            fy = my + dist * math.sin(ang)
            facet_coords[f_id] = (fx, fy)
            facet_angles[f_id] = ang
    else:
        # General orbital placement for n >= 3
        dist = r_m + max(95, 30 + 18 * n)
        start_ang = -math.pi * 0.2
        for i, (_, f_row) in enumerate(sub_df.iterrows()):
            f_id = int(f_row["facet_id"])
            ang = start_ang + i * (2 * math.pi / n)
            fx = mx + dist * math.cos(ang)
            fy = my + dist * math.sin(ang)
            facet_coords[f_id] = (fx, fy)
            facet_angles[f_id] = ang

print(f"Placed {len(macro_coords)} macros and {len(facet_coords)} facets successfully.")

# Start Building SVG
svg_lines = []
svg_lines.append('<?xml version="1.0" encoding="UTF-8"?>')
svg_lines.append('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2600 1750" width="100%" height="100%" style="background-color: #0A0E1A; font-family: -apple-system, BlinkMacSystemFont, \'Segoe UI\', Roboto, Helvetica, Arial, sans-serif;">')

# Definitions: Filters, Gradients
svg_lines.append('<defs>')

# Drop Shadow Filter
svg_lines.append('''  <filter id="shadow" x="-30%" y="-30%" width="160%" height="160%">
    <feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="#000000" flood-opacity="0.6"/>
  </filter>''')
svg_lines.append('''  <filter id="glow-bright" x="-50%" y="-50%" width="200%" height="200%">
    <feGaussianBlur stdDeviation="8" result="coloredBlur"/>
    <feMerge>
      <feMergeNode in="coloredBlur"/>
      <feMergeNode in="SourceGraphic"/>
    </feMerge>
  </filter>''')

# Macro Gradients
for m_id, col in COLOR_PALETTE.items():
    svg_lines.append(f'''  <radialGradient id="grad_macro_{m_id}" cx="35%" cy="35%" r="65%">
    <stop offset="0%" stop-color="{col['light']}"/>
    <stop offset="60%" stop-color="{col['base']}"/>
    <stop offset="100%" stop-color="{col['dark']}"/>
  </radialGradient>''')
    svg_lines.append(f'''  <radialGradient id="grad_facet_{m_id}" cx="30%" cy="30%" r="70%">
    <stop offset="0%" stop-color="{col['light']}"/>
    <stop offset="80%" stop-color="{col['base']}"/>
    <stop offset="100%" stop-color="{col['dark']}"/>
  </radialGradient>''')
    svg_lines.append(f'''  <radialGradient id="grad_halo_{m_id}" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="{col['base']}" stop-opacity="0.18"/>
    <stop offset="70%" stop-color="{col['base']}" stop-opacity="0.05"/>
    <stop offset="100%" stop-color="{col['base']}" stop-opacity="0.0"/>
  </radialGradient>''')

# Bridge gradient
svg_lines.append('''  <linearGradient id="bridge_grad" x1="0%" y1="0%" x2="100%" y2="100%">
    <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.7"/>
    <stop offset="100%" stop-color="#818CF8" stop-opacity="0.7"/>
  </linearGradient>''')

svg_lines.append('</defs>')

# 1. Background Grid & Ambient Halos
svg_lines.append('<g id="background_ambient">')
for x in range(0, 2601, 200):
    svg_lines.append(f'  <line x1="{x}" y1="0" x2="{x}" y2="1750" stroke="#1E293B" stroke-width="0.5" stroke-opacity="0.4"/>')
for y in range(0, 1751, 150):
    svg_lines.append(f'  <line x1="0" y1="{y}" x2="2600" y2="{y}" stroke="#1E293B" stroke-width="0.5" stroke-opacity="0.4"/>')

# Major Macro Cluster Ambient Glows
for m_id, (mx, my) in macro_coords.items():
    halo_r = 320 if m_id == 1 else (270 if m_id in [7, 11] else (220 if m_id in [2, 6, 9, 10, 12, 13] else 160))
    svg_lines.append(f'  <circle cx="{mx}" cy="{my}" r="{halo_r}" fill="url(#grad_halo_{m_id})" class="macro-halo" data-macro-id="{m_id}"/>')
svg_lines.append('</g>')

# 2. Header Section
svg_lines.append('<g id="header" transform="translate(60, 45)">')
svg_lines.append('  <text x="0" y="32" font-size="28" font-weight="800" fill="#F8FAFC" letter-spacing="0.5">Two-Tier Topic Discovery Network: Historical English Poetry (1798–1929)</text>')
svg_lines.append('  <text x="0" y="58" font-size="14" font-weight="400" fill="#94A3B8">Cleaned Historical Corpus • 13 Macro Thematic Pillars &amp; 50 Detailed Facets • Natural Distance Cut d_cut = 0.61</text>')

# Metric Pills
pills = [
    ("Corpus Scope", "8,955 Cleaned Poems"),
    ("Poets Sampled", "89 Authors"),
    ("Macro Pillars", "13 Natural Pillars"),
    ("Detailed Facets", "50 Sub-Motifs"),
    ("Distance Cut", "d_cut = 0.61"),
    ("Peak Silhouette", "s = 0.185"),
]
pill_x = 0
for label, val in pills:
    pill_w = len(label + val) * 7.2 + 28
    svg_lines.append(f'  <g transform="translate({pill_x}, 75)">')
    svg_lines.append(f'    <rect width="{pill_w}" height="26" rx="13" fill="#1E293B" stroke="#334155" stroke-width="1"/>')
    svg_lines.append(f'    <text x="12" y="17" font-size="11" font-weight="500" fill="#64748B">{label}: <tspan fill="#F1F5F9" font-weight="700">{val}</tspan></text>')
    svg_lines.append('  </g>')
    pill_x += pill_w + 14
svg_lines.append('</g>')

# 3. Inter-Macro Semantic Bridges (Top pairwise cosine similarities >= 0.855)
svg_lines.append('<g id="inter_macro_bridges">')
candidate_pairs = []
macro_list = sorted(macro_coords.keys())
for i, m1 in enumerate(macro_list):
    for j, m2 in enumerate(macro_list):
        if j > i and i < len(macro_sim) and j < len(macro_sim):
            s = float(macro_sim[i, j])
            if s >= 0.855:
                candidate_pairs.append((m1, m2, s))
candidate_pairs = sorted(candidate_pairs, key=lambda x: x[2], reverse=True)[:14]

for m1, m2, sim in candidate_pairs:
    x1, y1 = macro_coords[m1]
    x2, y2 = macro_coords[m2]
    mid_x = (x1 + x2) / 2
    mid_y = (y1 + y2) / 2
    dx = x2 - x1
    dy = y2 - y1
    norm = math.hypot(dx, dy)
    if norm < 1e-6:
        continue
    offset = 35 if (m1 + m2) % 2 == 0 else -35
    ctrl_x = mid_x - offset * (dy / norm)
    ctrl_y = mid_y + offset * (dx / norm)
    
    path_d = f"M {x1},{y1} Q {ctrl_x},{ctrl_y} {x2},{y2}"
    svg_lines.append(f'  <path d="{path_d}" fill="none" stroke="url(#bridge_grad)" stroke-width="1.8" stroke-dasharray="5,5" stroke-opacity="0.45"/>')
    t_x = 0.25 * x1 + 0.5 * ctrl_x + 0.25 * x2
    t_y = 0.25 * y1 + 0.5 * ctrl_y + 0.25 * y2
    svg_lines.append(f'  <g transform="translate({t_x-22:.1f}, {t_y-10:.1f})">')
    svg_lines.append('    <rect width="44" height="20" rx="10" fill="#0F172A" stroke="#38BDF8" stroke-width="1" stroke-opacity="0.6"/>')
    svg_lines.append(f'    <text x="22" y="14" font-size="10" font-weight="700" fill="#38BDF8" text-anchor="middle">s={sim:.2f}</text>')
    svg_lines.append('  </g>')
svg_lines.append('</g>')

# 4. Tier 1 -> Tier 2 Hierarchical Links
svg_lines.append('<g id="hierarchical_links">')
for f_id, (fx, fy) in facet_coords.items():
    f_sub = facet_df[facet_df["facet_id"] == f_id]
    if len(f_sub) == 0:
        continue
    f_row = f_sub.iloc[0]
    m_id = int(f_row["parent_macro_id"])
    if m_id not in macro_coords:
        continue
    mx, my = macro_coords[m_id]
    col = COLOR_PALETTE[m_id]["base"]
    cond_p = f_row["conditional_probability_in_macro"]
    stroke_w = max(1.2, min(4.5, 1.2 + 3.5 * math.sqrt(cond_p)))
    stroke_op = max(0.35, min(0.85, 0.35 + 0.5 * cond_p))
    
    svg_lines.append(f'  <line class="tree-edge" data-macro-id="{m_id}" data-facet-id="{f_id}" x1="{mx}" y1="{my}" x2="{fx:.1f}" y2="{fy:.1f}" stroke="{col}" stroke-width="{stroke_w:.2f}" stroke-opacity="{stroke_op:.2f}" stroke-linecap="round"/>')
svg_lines.append('</g>')

# 5. Facet Nodes & Labels
svg_lines.append('<g id="facet_nodes">')
for f_id, (fx, fy) in facet_coords.items():
    f_sub = facet_df[facet_df["facet_id"] == f_id]
    if len(f_sub) == 0:
        continue
    f_row = f_sub.iloc[0]
    m_id = int(f_row["parent_macro_id"])
    if m_id not in COLOR_PALETTE:
        continue
    col_dict = COLOR_PALETTE[m_id]
    col = col_dict["base"]
    col_light = col_dict["light"]
    prior_p = f_row["corpus_prior_probability"]
    cond_p = f_row["conditional_probability_in_macro"]
    r = calc_radius(prior_p)
    f_title = html.escape(FACET_TITLES.get(f_id, f_row["facet_label"]))
    m_parent_title = html.escape(MACRO_TITLES.get(m_id, f"Macro {m_id}"))
    top_kw = html.escape(str(f_row["top_keywords"]))
    
    svg_lines.append(f'  <!-- Facet {f_id} -->')
    svg_lines.append(f'  <g class="facet-node" data-macro-id="{m_id}" data-facet-id="{f_id}" transform="translate({fx:.1f}, {fy:.1f})">')
    # Tooltip
    svg_lines.append(f'    <title>Facet {f_id}: {f_title}&#10;Parent Macro {m_id}: {m_parent_title}&#10;Corpus Prior Pr: {prior_p*100:.2f}% ({f_row["poem_count"]} poems)&#10;Conditional in Macro: {cond_p*100:.1f}%&#10;Keywords: {top_kw}</title>')
    
    # Outer ring
    svg_lines.append(f'    <circle cx="0" cy="0" r="{r+2.5:.1f}" fill="none" stroke="{col}" stroke-width="1" stroke-opacity="0.3"/>')
    # Node circle
    svg_lines.append(f'    <circle cx="0" cy="0" r="{r:.1f}" fill="url(#grad_facet_{m_id})" stroke="#FFFFFF" stroke-width="1.6" stroke-opacity="0.9" filter="url(#shadow)"/>')
    # Inner ID
    svg_lines.append(f'    <text x="0" y="4" font-size="{max(9, int(r*0.55))}" font-weight="700" fill="#FFFFFF" text-anchor="middle">F{f_id}</text>')
    
    # Label positioning: oriented away from parent macro
    ang = facet_angles[f_id]
    cos_a = math.cos(ang)
    sin_a = math.sin(ang)
    text_anchor = "start" if cos_a >= 0 else "end"
    offset_dist = r + 8
    lx = offset_dist * cos_a
    ly = offset_dist * sin_a + 3
    
    svg_lines.append(f'    <text x="{lx:.1f}" y="{ly:.1f}" font-size="11" font-weight="600" fill="#E2E8F0" text-anchor="{text_anchor}">{f_title}</text>')
    svg_lines.append(f'    <text x="{lx:.1f}" y="{ly+12:.1f}" font-size="9" font-weight="500" fill="{col_light}" text-anchor="{text_anchor}">{prior_p*100:.2f}% <tspan fill="#94A3B8">({cond_p*100:.0f}% M{m_id})</tspan></text>')
    svg_lines.append('  </g>')
svg_lines.append('</g>')

# 6. Macro Nodes & Cards
svg_lines.append('<g id="macro_nodes">')
for _, m_row in macro_df.iterrows():
    m_id = int(m_row["macro_id"])
    if m_id not in macro_coords or m_id not in COLOR_PALETTE:
        continue
    mx, my = macro_coords[m_id]
    col_dict = COLOR_PALETTE[m_id]
    col = col_dict["base"]
    col_light = col_dict["light"]
    prior_p = m_row["corpus_prior_probability"]
    r = calc_radius(prior_p)
    m_title = html.escape(MACRO_TITLES.get(m_id, f"Macro {m_id}"))
    top_kw = html.escape(str(m_row["top_keywords"]))
    poems_cnt = m_row["poem_count"]
    facets_cnt = m_row["member_facet_count"]
    
    svg_lines.append(f'  <!-- Macro Pillar {m_id} -->')
    svg_lines.append(f'  <g class="macro-node" data-macro-id="{m_id}" transform="translate({mx}, {my})">')
    # Tooltip
    svg_lines.append(f'    <title>Macro Pillar {m_id}: {m_title}&#10;Corpus Prior Probability: {prior_p*100:.2f}% ({poems_cnt:,} poems)&#10;Facets: {facets_cnt}&#10;Intra-Pillar Cohesion: {m_row["cohesion_score"]:.4f}&#10;Nearest Competing Dist: {m_row["nearest_competing_distance"]:.4f}&#10;Keywords: {top_kw}</title>')
    
    # Outer orbiting dashed halo
    svg_lines.append(f'    <circle cx="0" cy="0" r="{r+7:.1f}" fill="none" stroke="{col}" stroke-width="1.8" stroke-dasharray="4,4" stroke-opacity="0.5"/>')
    # Core circle
    svg_lines.append(f'    <circle cx="0" cy="0" r="{r:.1f}" fill="url(#grad_macro_{m_id})" stroke="#FFFFFF" stroke-width="2.6" filter="url(#shadow)"/>')
    
    # Text inside
    svg_lines.append(f'    <text x="0" y="-3" font-size="{max(13, int(r*0.35))}" font-weight="800" fill="#FFFFFF" text-anchor="middle">M{m_id}</text>')
    svg_lines.append(f'    <text x="0" y="{max(12, int(r*0.28))}" font-size="{max(10, int(r*0.26))}" font-weight="700" fill="{col_light}" text-anchor="middle">{prior_p*100:.1f}%</text>')
    
    # Attached Label Card (Below or Above)
    card_y = -(r + 44) if m_id in [1, 2, 8, 11, 12] else (r + 14)
    kw_anchor = html.escape(str(m_row.get("macro_keywords_summary", "")))
    svg_lines.append(f'    <g transform="translate(0, {card_y:.1f})">')
    svg_lines.append(f'      <text x="0" y="0" font-size="13" font-weight="700" fill="#FFFFFF" text-anchor="middle" filter="url(#shadow)">{m_title}</text>')
    svg_lines.append(f'      <text x="0" y="14" font-size="10.5" font-weight="500" fill="#94A3B8" text-anchor="middle">{facets_cnt} Facet{"s" if facets_cnt > 1 else ""} • {poems_cnt:,} Poems ({prior_p*100:.1f}%)</text>')
    if kw_anchor and kw_anchor != "nan":
        svg_lines.append(f'      <text x="0" y="27" font-size="9" font-style="italic" fill="{col_light}" text-anchor="middle">[{kw_anchor}]</text>')
    svg_lines.append('    </g>')
    svg_lines.append('  </g>')
svg_lines.append('</g>')

# 7. Probability Scale Legend (Top Left Corner)
svg_lines.append('<g id="legend_probability" transform="translate(60, 195)">')
svg_lines.append('  <rect width="320" height="150" rx="10" fill="#0F172A" fill-opacity="0.9" stroke="#334155" stroke-width="1"/>')
svg_lines.append('  <text x="16" y="24" font-size="12" font-weight="700" fill="#F8FAFC" letter-spacing="0.5">NODE PROBABILITY SCALE</text>')
svg_lines.append('  <text x="16" y="39" font-size="9.5" font-weight="400" fill="#64748B">Area ∝ Corpus Prior Probability Pr(Topic)</text>')

# Reference circles
scale_points = [
    (0.20, "20% (Macro 1)", 38),
    (0.10, "10% (Macro 7/11)", 105),
    (0.05, "5% (Mid Macro)", 175),
    (0.02, "2% (Avg Facet)", 245),
    (0.01, "1% (Min Facet)", 295)
]
for p_val, p_lbl, cx in scale_points:
    r = calc_radius(p_val)
    svg_lines.append(f'  <circle cx="{cx}" cy="90" r="{r:.1f}" fill="none" stroke="#38BDF8" stroke-width="1.4" stroke-dasharray="2,2"/>')
    svg_lines.append(f'  <circle cx="{cx}" cy="90" r="2" fill="#38BDF8"/>')
    svg_lines.append(f'  <text x="{cx}" y="132" font-size="9" font-weight="600" fill="#94A3B8" text-anchor="middle">{int(p_val*100)}%</text>')
svg_lines.append('</g>')

# 8. Network Legend (Top Right Corner)
svg_lines.append('<g id="legend_network" transform="translate(2180, 45)">')
svg_lines.append('  <rect width="360" height="175" rx="10" fill="#0F172A" fill-opacity="0.9" stroke="#334155" stroke-width="1"/>')
svg_lines.append('  <text x="16" y="24" font-size="12" font-weight="700" fill="#F8FAFC" letter-spacing="0.5">RELATIONSHIP &amp; TIER LEGEND</text>')

# Row 1: Macro Hub
svg_lines.append('  <circle cx="30" cy="52" r="16" fill="#E11D48" stroke="#FFFFFF" stroke-width="2"/>')
svg_lines.append('  <text x="58" y="50" font-size="11" font-weight="600" fill="#F1F5F9">Tier 1 Macro Pillar (Center Hub)</text>')
svg_lines.append('  <text x="58" y="63" font-size="9.5" font-weight="400" fill="#64748B">Sized by Corpus Prior Pr(M) ∈ [1.7%, 23.3%]</text>')

# Row 2: Facet Node
svg_lines.append('  <circle cx="30" cy="88" r="9" fill="#FDA4AF" stroke="#E11D48" stroke-width="1.5"/>')
svg_lines.append('  <text x="58" y="86" font-size="11" font-weight="600" fill="#F1F5F9">Tier 2 Detailed Facet (Satellite)</text>')
svg_lines.append('  <text x="58" y="99" font-size="9.5" font-weight="400" fill="#64748B">Sized by Corpus Prior Pr(F) ∈ [1.0%, 3.7%]</text>')

# Row 3: Hierarchical link
svg_lines.append('  <line x1="16" y1="124" x2="44" y2="124" stroke="#E11D48" stroke-width="3" stroke-linecap="round"/>')
svg_lines.append('  <text x="58" y="122" font-size="11" font-weight="600" fill="#F1F5F9">Hierarchy Link (Macro → Facet)</text>')
svg_lines.append('  <text x="58" y="135" font-size="9.5" font-weight="400" fill="#64748B">Thickness ∝ Conditional Pr(F | M) ∈ [6.1%, 100%]</text>')

# Row 4: Semantic bridge
svg_lines.append('  <line x1="16" y1="156" x2="44" y2="156" stroke="#38BDF8" stroke-width="2" stroke-dasharray="4,4"/>')
svg_lines.append('  <text x="58" y="154" font-size="11" font-weight="600" fill="#F1F5F9">Inter-Macro Semantic Bridge</text>')
svg_lines.append('  <text x="58" y="167" font-size="9.5" font-weight="400" fill="#64748B">Pairwise Centroid Cosine Similarity s ≥ 0.855</text>')
svg_lines.append('</g>')

# 9. Bottom Thematic Family Bar
svg_lines.append('<g id="legend_thematic_families" transform="translate(160, 1690)">')
families = [
    ("Heroic & Romance", "#E11D48"),
    ("Dialect & Ballad", "#B45309"),
    ("Martial & Liberty", "#F97316"),
    ("Tragedy & Drama", "#9333EA"),
    ("Realism & Satire", "#84CC16"),
    ("Nature & Pastoral", "#10B981"),
    ("Cosmos & Waterways", "#0284C7"),
    ("Maritime Voyages", "#0D9488"),
    ("Aestheticism & Decadence", "#D946EF"),
    ("Love & Lyric", "#EC4899"),
    ("Devotion & Elegy", "#8B5CF6"),
    ("Music & Birdsong", "#F59E0B"),
    ("Sacred Devotion & Sonnets", "#4F46E5"),
]
fam_x = 0
for f_name, f_col in families:
    f_w = len(f_name) * 6.5 + 32
    svg_lines.append(f'  <g transform="translate({fam_x}, 0)">')
    svg_lines.append(f'    <circle cx="10" cy="10" r="6" fill="{f_col}"/>')
    fam_title = html.escape(f_name)
    svg_lines.append(f'    <text x="22" y="14" font-size="11" font-weight="600" fill="#CBD5E1">{fam_title}</text>')
    svg_lines.append('  </g>')
    fam_x += f_w + 12
svg_lines.append('</g>')

# 10. Embedded Interactive SVG Pan-Zoom Controller
svg_lines.append('''<script type="application/ecmascript"><![CDATA[
(function() {
  const svg = (document.currentScript && document.currentScript.closest('svg')) || (document.documentElement.tagName && document.documentElement.tagName.toLowerCase() === 'svg' ? document.documentElement : document.querySelector('svg'));
  if (!svg || !svg.viewBox || !svg.viewBox.baseVal) return;
  let vb = svg.viewBox.baseVal;
  let isDown = false, startX = 0, startY = 0;
  svg.style.cursor = 'grab';
  svg.addEventListener('wheel', function(e) {
    e.preventDefault();
    const factor = e.deltaY < 0 ? 0.88 : 1.14;
    const pt = svg.createSVGPoint();
    pt.x = e.clientX; pt.y = e.clientY;
    const ctm = svg.getScreenCTM();
    if (!ctm) return;
    const cursor = pt.matrixTransform(ctm.inverse());
    vb.x = cursor.x - (cursor.x - vb.x) * factor;
    vb.y = cursor.y - (cursor.y - vb.y) * factor;
    vb.width *= factor;
    vb.height *= factor;
  }, { passive: false });
  svg.addEventListener('mousedown', function(e) {
    if (e.button !== 0) return;
    isDown = true;
    svg.style.cursor = 'grabbing';
    startX = e.clientX; startY = e.clientY;
  });
  window.addEventListener('mousemove', function(e) {
    if (!isDown) return;
    const dx = (e.clientX - startX) * (vb.width / svg.clientWidth);
    const dy = (e.clientY - startY) * (vb.height / svg.clientHeight);
    vb.x -= dx;
    vb.y -= dy;
    startX = e.clientX; startY = e.clientY;
  });
  window.addEventListener('mouseup', function() {
    isDown = false;
    svg.style.cursor = 'grab';
  });
  svg.addEventListener('dblclick', function() {
    vb.x = 0; vb.y = 0; vb.width = 2600; vb.height = 1750;
  });
})();
]]></script>''')

svg_lines.append('</svg>')

# Write out SVG
OUTPUT_SVG.write_text("\n".join(svg_lines), encoding="utf-8")
print(f"Generated SVG successfully at: {OUTPUT_SVG} ({len(svg_lines)} lines, {OUTPUT_SVG.stat().st_size:,} bytes)")
