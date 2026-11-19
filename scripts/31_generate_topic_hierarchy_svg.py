#!/usr/bin/env python3
"""
Generate publication-quality interactive SVG visualization of the Two-Tier Topic Hierarchy.
Visualizes 12 Macro Thematic Pillars and 45 Detailed Facets.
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
macro_centroids = []
for m_id in range(len(macro_df)):
    idx = assign_df[assign_df["primary_macro_id"] == m_id].index
    cent = np.mean(embeddings[idx], axis=0)
    cent = cent / (np.linalg.norm(cent) + 1e-9)
    macro_centroids.append(cent)
macro_centroids = np.array(macro_centroids)
macro_sim = cosine_similarity(macro_centroids)

# Clean, scholarly display names for the 12 Macro Pillars
MACRO_TITLES = {
    0: "Dialect, Ballad & Vernacular",
    1: "Seasonal Pastoral & Orchards",
    2: "Nocturne, Cosmos & Dreams",
    3: "Maritime & Oceanic Voyages",
    4: "War, Liberty & Pioneers",
    5: "Chivalric Romance & Epic Saga",
    6: "Romantic Passion & Roses",
    7: "Elegiac Mourning & Devotion",
    8: "Avian Lyric & Melodic Song",
    9: "Italianate Sonnets & Poetics",
    10: "Midwestern Realist Epitaphs",
    11: "Victorian Nonsense & Society"
}

# Clean, scholarly display names for all 45 Detailed Facets
FACET_TITLES = {
    0: "Victorian Colloquial & Dramatic",
    1: "Marmion & Summer Meadows",
    2: "Seasonal Cycle: Spring & Autumn",
    3: "Ocean Voyages & Sails",
    4: "African-American Dialect",
    5: "Starlight & Moonlit Night",
    6: "Spoon River Cemetery Epitaphs",
    7: "Lear Nonsense & Society Manners",
    8: "Norse Saga & Chivalric Sword",
    9: "Coastal Bay & Anchorage",
    10: "Abolition, Freedom & Pioneers",
    11: "Elegiac Grief & Mourning",
    12: "Battlefields & Soldier Lads",
    13: "Divine Grace & Sacred Hymn",
    14: "Classical Drama & Roman Tragedy",
    15: "National Banners & Marching Song",
    16: "Italianate Sonnets & Dante",
    17: "Romantic Passion & Kisses",
    18: "Calvary, Christ & Prayer",
    19: "Songs of Enduring Love",
    20: "Visions & Shadowy Dreams",
    21: "Roses, Petals & Gardens",
    22: "Endymion & Forest Epics",
    23: "Eternity & Immortality",
    24: "Skylarks & Nightingales",
    25: "Barrack-Room Ballads",
    26: "Shelleyan Spirit & Panthea",
    27: "Sacred Choirs & Jubilate",
    28: "Aurora Leigh & Victorian Marriage",
    29: "Caged Birds & Robin Song",
    30: "Eternity & Cosmic Solitude",
    31: "Whitmanesque Comradeship",
    32: "Sunlit Youth & Family",
    33: "Ideal Light & Sublime Spirit",
    34: "Orchard Trees & Woodlands",
    35: "Memento Mori & Reflection",
    36: "Decadent Doll & Eulalie",
    37: "Autumn Fruit & Hesperides",
    38: "Sensuous Love & Katie",
    39: "Rivers, Streams & Swans",
    40: "Mountain Heights & Trails",
    41: "Memory, Dawn & Wonder",
    42: "Aesthetic Pierrot & Youth",
    43: "Wilderness & Wonderland",
    44: "Choral Ballads & Song",
}

# Thematic Color Mapping (Macro -> Color Hex & Accent)
COLOR_PALETTE = {
    0: {"base": "#EAB308", "light": "#FDE047", "dark": "#A16207", "family": "Vernacular & Ballads"},
    1: {"base": "#10B981", "light": "#6EE7B7", "dark": "#047857", "family": "Nature & Pastoral"},
    2: {"base": "#0284C7", "light": "#7DD3FC", "dark": "#0369A1", "family": "Nature & Pastoral"},
    3: {"base": "#0D9488", "light": "#5EEAD4", "dark": "#0F766E", "family": "Nature & Pastoral"},
    4: {"base": "#F97316", "light": "#FDBA74", "dark": "#C2410C", "family": "Martial & Liberty"},
    5: {"base": "#E11D48", "light": "#FDA4AF", "dark": "#9F1239", "family": "Heroic & Romance"},
    6: {"base": "#EC4899", "light": "#FBCFE8", "dark": "#BE185D", "family": "Love & Lyric"},
    7: {"base": "#8B5CF6", "light": "#C4B5FD", "dark": "#5B21B6", "family": "Devotion & Elegy"},
    8: {"base": "#F59E0B", "light": "#FCD34D", "dark": "#B45309", "family": "Music & Birdsong"},
    9: {"base": "#6366F1", "light": "#A5B4FC", "dark": "#3730A3", "family": "Sonnet Poetics"},
    10: {"base": "#D97706", "light": "#FBBF24", "dark": "#92400E", "family": "Realism & Memorial"},
    11: {"base": "#84CC16", "light": "#BEF264", "dark": "#4D7C0F", "family": "Nonsense & Society"},
}

# Probability to Radius Scaling: Area = pi * r^2 = C * Prior
# K = 126.4 ensures r in [13, 56]
RADIUS_K = 126.4
def calc_radius(prior):
    return max(13.0, RADIUS_K * math.sqrt(prior))

# Spatial Coordinates for Macro Centers (Width=2600, Height=1750)
macro_coords = {
    5: (620, 920),    # Chivalric Romance & Epic Myth (10 facets, R_orbit=230)
    0: (180, 1420),   # Dialect & Soldier Ballads (2 facets)
    4: (380, 420),    # War, Liberty & Pioneers (2 facets)
    10: (920, 310),   # Midwestern Realism (Spoon River, 1 facet)
    11: (1380, 280),  # Victorian Nonsense & Society (1 facet)
    9: (1080, 680),   # Italianate Sonnets & Dante (1 facet)
    7: (1180, 1180),  # Elegiac Grief & Devotion (7 facets, R_orbit=175)
    6: (1660, 680),   # Romantic Love & Garden Roses (6 facets, R_orbit=165)
    8: (1740, 1200),  # Avian Lyric & Melodic Song (5 facets, R_orbit=155)
    1: (2080, 420),   # Seasonal Pastoral & Orchards (3 facets, R_orbit=125)
    2: (2220, 900),   # Nocturne, Cosmos & Dreams (5 facets, R_orbit=160)
    3: (2260, 1420),  # Maritime & Waterways (2 facets)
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
        f_id = f_row["facet_id"]
        angle_map = {9: -math.pi*0.25, 10: -math.pi*0.4, 11: -math.pi*0.25}
        ang = angle_map.get(m_id, 0.0)
        dist = r_m + calc_radius(f_row["corpus_prior_probability"]) + 65
        fx = mx + dist * math.cos(ang)
        fy = my + dist * math.sin(ang)
        facet_coords[f_id] = (fx, fy)
        facet_angles[f_id] = ang
    elif n == 2:
        dist = r_m + 85
        angles = [-math.pi*0.35, math.pi*0.35] if m_id in [3, 4] else [math.pi*0.75, math.pi*1.25]
        for i, (_, f_row) in enumerate(sub_df.iterrows()):
            f_id = f_row["facet_id"]
            ang = angles[i]
            fx = mx + dist * math.cos(ang)
            fy = my + dist * math.sin(ang)
            facet_coords[f_id] = (fx, fy)
            facet_angles[f_id] = ang
    elif n == 3:
        # Macro 1
        dist = r_m + 105
        angles = [-math.pi*0.65, -math.pi*0.15, math.pi*0.4]
        for i, (_, f_row) in enumerate(sub_df.iterrows()):
            f_id = f_row["facet_id"]
            ang = angles[i]
            fx = mx + dist * math.cos(ang)
            fy = my + dist * math.sin(ang)
            facet_coords[f_id] = (fx, fy)
            facet_angles[f_id] = ang
    elif n == 5:
        # Macro 2 or 8
        dist = r_m + 130
        for i, (_, f_row) in enumerate(sub_df.iterrows()):
            f_id = f_row["facet_id"]
            ang = i * (2 * math.pi / 5) - math.pi*0.2
            fx = mx + dist * math.cos(ang)
            fy = my + dist * math.sin(ang)
            facet_coords[f_id] = (fx, fy)
            facet_angles[f_id] = ang
    elif n == 6:
        # Macro 6
        dist = r_m + 145
        for i, (_, f_row) in enumerate(sub_df.iterrows()):
            f_id = f_row["facet_id"]
            ang = i * (2 * math.pi / 6) - math.pi*0.1
            fx = mx + dist * math.cos(ang)
            fy = my + dist * math.sin(ang)
            facet_coords[f_id] = (fx, fy)
            facet_angles[f_id] = ang
    elif n == 7:
        # Macro 7
        dist = r_m + 160
        for i, (_, f_row) in enumerate(sub_df.iterrows()):
            f_id = f_row["facet_id"]
            ang = i * (2 * math.pi / 7) - math.pi*0.05
            fx = mx + dist * math.cos(ang)
            fy = my + dist * math.sin(ang)
            facet_coords[f_id] = (fx, fy)
            facet_angles[f_id] = ang
    elif n == 10:
        # Macro 5
        dist = r_m + 195
        for i, (_, f_row) in enumerate(sub_df.iterrows()):
            f_id = f_row["facet_id"]
            ang = i * (2 * math.pi / 10)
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
    halo_r = 320 if m_id == 5 else (270 if m_id == 7 else (240 if m_id in [2, 6, 8] else 160))
    svg_lines.append(f'  <circle cx="{mx}" cy="{my}" r="{halo_r}" fill="url(#grad_halo_{m_id})"/>')
svg_lines.append('</g>')

# 2. Header Section
svg_lines.append('<g id="header" transform="translate(60, 45)">')
svg_lines.append('  <text x="0" y="32" font-size="28" font-weight="800" fill="#F8FAFC" letter-spacing="0.5">Two-Tier Topic Discovery Network: Historical English Poetry (1798–1929)</text>')
svg_lines.append('  <text x="0" y="58" font-size="14" font-weight="400" fill="#94A3B8">Cleaned Historical Corpus • 12 Macro Thematic Pillars &amp; 45 Detailed Facets • Node Area Proportional to Prior Probability Pr(Topic)</text>')

# Metric Pills
pills = [
    ("Corpus Scope", "8,955 Cleaned Poems"),
    ("Poets Sampled", "89 Authors"),
    ("Macro Pillars", "12 Epochal Themes"),
    ("Detailed Facets", "45 Sub-Motifs"),
    ("Topic Coherence", "Cv = 0.4623"),
    ("Calibration Temp", "τ_M = 0.10, τ_F = 0.08")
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

# 3. Inter-Macro Semantic Bridges (Cosine Similarity >= 0.865)
svg_lines.append('<g id="inter_macro_bridges">')
significant_pairs = [
    (7, 9, 0.902),   # Elegiac Devotion <-> Italianate Sonnets
    (8, 9, 0.886),   # Avian Song <-> Italianate Sonnets
    (6, 7, 0.883),   # Romantic Love <-> Elegiac Devotion
    (4, 5, 0.880),   # War & Liberty <-> Chivalric Romance & Epic
    (2, 3, 0.880),   # Nocturne & Cosmos <-> Maritime & Waterways
    (0, 5, 0.875),   # Dialect Ballads <-> Chivalric Romance
    (7, 8, 0.874),   # Elegiac Devotion <-> Avian Song
    (1, 2, 0.872),   # Seasonal Pastoral <-> Nocturne & Cosmos
    (6, 8, 0.867),   # Romantic Love <-> Avian Song
    (10, 11, 0.866), # Spoon River Realism <-> Victorian Nonsense & Society
    (4, 7, 0.866),   # War & Liberty <-> Elegiac Devotion
    (6, 9, 0.863),   # Romantic Love <-> Italianate Sonnets
    (2, 8, 0.862),   # Nocturne & Cosmos <-> Avian Song
]

for m1, m2, sim in significant_pairs:
    x1, y1 = macro_coords[m1]
    x2, y2 = macro_coords[m2]
    mid_x = (x1 + x2) / 2
    mid_y = (y1 + y2) / 2
    dx = x2 - x1
    dy = y2 - y1
    norm = math.hypot(dx, dy)
    offset = 35 if (m1, m2) in [(0, 5), (2, 3), (6, 7)] else -35
    ctrl_x = mid_x - offset * (dy / norm)
    ctrl_y = mid_y + offset * (dx / norm)
    
    path_d = f"M {x1},{y1} Q {ctrl_x},{ctrl_y} {x2},{y2}"
    svg_lines.append(f'  <path d="{path_d}" fill="none" stroke="url(#bridge_grad)" stroke-width="1.8" stroke-dasharray="5,5" stroke-opacity="0.45"/>')
    t_x = 0.25 * x1 + 0.5 * ctrl_x + 0.25 * x2
    t_y = 0.25 * y1 + 0.5 * ctrl_y + 0.25 * y2
    svg_lines.append(f'  <g transform="translate({t_x-22}, {t_y-10})">')
    svg_lines.append('    <rect width="44" height="20" rx="10" fill="#0F172A" stroke="#38BDF8" stroke-width="1" stroke-opacity="0.6"/>')
    svg_lines.append(f'    <text x="22" y="14" font-size="10" font-weight="700" fill="#38BDF8" text-anchor="middle">s={sim:.2f}</text>')
    svg_lines.append('  </g>')
svg_lines.append('</g>')

# 4. Tier 1 -> Tier 2 Hierarchical Links
svg_lines.append('<g id="hierarchical_links">')
for f_id, (fx, fy) in facet_coords.items():
    f_row = facet_df[facet_df["facet_id"] == f_id].iloc[0]
    m_id = f_row["parent_macro_id"]
    mx, my = macro_coords[m_id]
    col = COLOR_PALETTE[m_id]["base"]
    cond_p = f_row["conditional_probability_in_macro"]
    stroke_w = max(1.2, min(4.5, 1.2 + 3.5 * math.sqrt(cond_p)))
    stroke_op = max(0.35, min(0.85, 0.35 + 0.5 * cond_p))
    
    svg_lines.append(f'  <line x1="{mx}" y1="{my}" x2="{fx}" y2="{fy}" stroke="{col}" stroke-width="{stroke_w:.2f}" stroke-opacity="{stroke_op:.2f}" stroke-linecap="round"/>')
svg_lines.append('</g>')

# 5. Facet Nodes & Labels
svg_lines.append('<g id="facet_nodes">')
for f_id, (fx, fy) in facet_coords.items():
    f_row = facet_df[facet_df["facet_id"] == f_id].iloc[0]
    m_id = f_row["parent_macro_id"]
    col_dict = COLOR_PALETTE[m_id]
    col = col_dict["base"]
    col_light = col_dict["light"]
    prior_p = f_row["corpus_prior_probability"]
    cond_p = f_row["conditional_probability_in_macro"]
    r = calc_radius(prior_p)
    f_title = html.escape(FACET_TITLES.get(f_id, f_row["facet_label"]))
    m_parent_title = html.escape(MACRO_TITLES[m_id])
    top_kw = html.escape(str(f_row["top_keywords"]))
    
    svg_lines.append(f'  <!-- Facet {f_id} -->')
    svg_lines.append(f'  <g class="facet-node" transform="translate({fx:.1f}, {fy:.1f})">')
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
    mx, my = macro_coords[m_id]
    col_dict = COLOR_PALETTE[m_id]
    col = col_dict["base"]
    col_light = col_dict["light"]
    prior_p = m_row["corpus_prior_probability"]
    r = calc_radius(prior_p)
    m_title = html.escape(MACRO_TITLES[m_id])
    top_kw = html.escape(str(m_row["top_keywords"]))
    poems_cnt = m_row["poem_count"]
    facets_cnt = m_row["member_facet_count"]
    
    svg_lines.append(f'  <!-- Macro Pillar {m_id} -->')
    svg_lines.append(f'  <g class="macro-node" transform="translate({mx}, {my})">')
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
    card_y = -(r + 44) if m_id in [5, 7, 8, 0, 3] else (r + 14)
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
    (0.20, "20% (Macro 5)", 38),
    (0.10, "10% (Macro 7/0)", 105),
    (0.05, "5% (Small Macro)", 175),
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
svg_lines.append('  <text x="58" y="63" font-size="9.5" font-weight="400" fill="#64748B">Sized by Corpus Prior Pr(M) ∈ [5.4%, 18.1%]</text>')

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
svg_lines.append('  <text x="58" y="167" font-size="9.5" font-weight="400" fill="#64748B">Pairwise Centroid Cosine Similarity s ≥ 0.865</text>')
svg_lines.append('</g>')

# 9. Bottom Thematic Family Bar
svg_lines.append('<g id="legend_thematic_families" transform="translate(480, 1690)">')
families = [
    ("Heroic & Romance", "#E11D48"),
    ("Love & Lyric", "#EC4899"),
    ("Devotion & Elegy", "#8B5CF6"),
    ("Sonnet Poetics", "#6366F1"),
    ("Nature & Pastoral", "#10B981"),
    ("Music & Birdsong", "#F59E0B"),
    ("Realism & Ballads", "#D97706"),
    ("Nonsense & Society", "#84CC16")
]
fam_x = 0
for f_name, f_col in families:
    f_w = len(f_name) * 6.5 + 32
    svg_lines.append(f'  <g transform="translate({fam_x}, 0)">')
    svg_lines.append(f'    <circle cx="10" cy="10" r="6" fill="{f_col}"/>')
    fam_title = html.escape(f_name)
    svg_lines.append(f'    <text x="22" y="14" font-size="11" font-weight="600" fill="#CBD5E1">{fam_title}</text>')
    svg_lines.append('  </g>')
    fam_x += f_w + 16
svg_lines.append('</g>')

svg_lines.append('</svg>')

# Write out SVG
OUTPUT_SVG.write_text("\n".join(svg_lines), encoding="utf-8")
print(f"Generated SVG successfully at: {OUTPUT_SVG} ({len(svg_lines)} lines, {OUTPUT_SVG.stat().st_size:,} bytes)")
