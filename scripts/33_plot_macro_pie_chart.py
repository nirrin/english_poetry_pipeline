#!/usr/bin/env python3
"""
scripts/33_plot_macro_pie_chart.py

Generates publication-quality donut/pie charts illustrating the corpus distribution
across the 12 Macro Thematic Pillars:
1. outputs/topic_discovery/macro_pie_chart.png (300 DPI high-res figure)
2. outputs/topic_discovery/macro_pie_chart.svg (Interactive standalone SVG dashboard)
3. data/topics/macro_pie_chart.svg (Catalog copy)
"""

from __future__ import annotations
import math
import html
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ROOT / "outputs/topic_discovery"
DATA_DIR = ROOT / "data/topics"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR.mkdir(parents=True, exist_ok=True)

MACRO_CSV = DATA_DIR / "two_tier_macro_catalog.csv"
df_macro = pd.read_csv(MACRO_CSV)

COLOR_PALETTE = {
    1: {"base": "#E11D48", "light": "#FECDD3", "name": "Chivalric Romance & Epic"},
    2: {"base": "#B45309", "light": "#FDE68A", "name": "Dialect & Oral Ballad"},
    3: {"base": "#F97316", "light": "#FED7AA", "name": "War, Liberty & Pioneers"},
    4: {"base": "#9333EA", "light": "#E9D5FF", "name": "Italian Verse Tragedy"},
    5: {"base": "#84CC16", "light": "#D9F99D", "name": "Realist Epitaphs & Satire"},
    6: {"base": "#10B981", "light": "#A7F3D0", "name": "Spiritual Devotion & Folk Hymns"},
    7: {"base": "#0284C7", "light": "#BAE6FD", "name": "Romantic Love & Youth"},
    8: {"base": "#0D9488", "light": "#99F6E4", "name": "Oceanic Maritime Voyages"},
    9: {"base": "#D946EF", "light": "#F5D0FE", "name": "Aestheticism & Decadence"},
    10: {"base": "#EC4899", "light": "#FBCFE8", "name": "Mountain Roads & Alpine Travel"},
    11: {"base": "#8B5CF6", "light": "#DDD6FE", "name": "Elegiac Mourning & Faith"},
    12: {"base": "#F59E0B", "light": "#FDE68A", "name": "Avian Lyric & Melody"},
    13: {"base": "#4F46E5", "light": "#C7D2FE", "name": "Seasonal Nature & Vernal Cycles"},
}
_fallback_colors = ["#0EA5E9", "#F97316", "#22C55E", "#A855F7", "#E11D48", "#EAB308", "#14B8A6"]
for _, row in df_macro.iterrows():
    pid = int(row["macro_id"])
    COLOR_PALETTE.setdefault(pid, {
        "base": _fallback_colors[pid % len(_fallback_colors)],
        "light": _fallback_colors[pid % len(_fallback_colors)],
        "name": str(row["macro_title"]),
    })

TOTAL_POEMS = df_macro["poem_count"].sum()

# Sort macros by primary poem count for elegant clockwise presentation
df_sorted = df_macro.sort_values(by="poem_count", ascending=False).reset_index(drop=True)

# ==============================================================================
# 1. GENERATE PUBLICATION-GRADE MATPLOTLIB PNG (300 DPI)
# ==============================================================================
print("Generating publication PNG donut figure (300 DPI)...")

plt.style.use("dark_background")
fig = plt.figure(figsize=(20, 11), dpi=300)
fig.patch.set_facecolor("#0A0E1A")

gs = fig.add_gridspec(1, 2, width_ratios=[1.15, 0.85], wspace=0.15)

# Left Panel: Donut Chart
ax1 = fig.add_subplot(gs[0])
ax1.set_facecolor("#0A0E1A")

counts = df_sorted["poem_count"].values
labels_short = [f"M{r['macro_id']}: {r['macro_title']}" for _, r in df_sorted.iterrows()]
colors = [COLOR_PALETTE[int(r["macro_id"])]["base"] for _, r in df_sorted.iterrows()]

# Explode largest slice (Chivalric Romance) slightly
explode = [0.04 if int(r["macro_id"]) == 1 else 0.0 for _, r in df_sorted.iterrows()]

wedges, texts, autotexts = ax1.pie(
    counts,
    explode=explode,
    colors=colors,
    autopct=lambda pct: f"{pct:.1f}%" if pct >= 5.0 else "",
    pctdistance=0.76,
    startangle=140,
    wedgeprops=dict(width=0.46, edgecolor="#0A0E1A", linewidth=2.5),
)

# Style autopct text
for at in autotexts:
    at.set_fontsize(10.5)
    at.set_fontweight("bold")
    at.set_color("#FFFFFF")

# Center circle badge
ax1.text(0, 0.12, f"{int(TOTAL_POEMS):,}", fontsize=30, fontweight="800", color="#F8FAFC", ha="center", va="center")
ax1.text(0, -0.06, "HISTORICAL POEMS", fontsize=10, fontweight="700", color="#94A3B8", ha="center", va="center")
ax1.text(0, -0.22, f"{len(df_macro)} Macro Pillars", fontsize=9.5, fontweight="500", color="#64748B", ha="center", va="center")

ax1.set_title(f"Corpus Distribution across {len(df_macro)} Macro Pillars (1798–1929)\nPrimary Assignment Share (N = {int(TOTAL_POEMS):,} poems)",
              fontsize=15, fontweight="bold", pad=16, color="#F8FAFC", loc="center")

# Right Panel: Structured Breakdown Table & Prior Comparison
ax2 = fig.add_subplot(gs[1])
ax2.set_facecolor("#0F172A")
ax2.axis("off")

ax2.text(0.04, 0.95, "THEMATIC MACRO PILLARS SUMMARY", fontsize=14, fontweight="800", color="#F8FAFC")
ax2.text(0.04, 0.91, "Ranked by primary corpus volume with calibrated corpus priors", fontsize=9.5, fontweight="400", color="#64748B")

table_y_start = 0.84
row_h = 0.065

# Table header
ax2.text(0.04, table_y_start, "Pillar / Title", fontsize=10, fontweight="700", color="#94A3B8")
ax2.text(0.60, table_y_start, "Poems", fontsize=10, fontweight="700", color="#94A3B8", ha="right")
ax2.text(0.76, table_y_start, "Share", fontsize=10, fontweight="700", color="#94A3B8", ha="right")
ax2.text(0.95, table_y_start, "Prior Pr", fontsize=10, fontweight="700", color="#94A3B8", ha="right")

ax2.plot([0.04, 0.96], [table_y_start - 0.015, table_y_start - 0.015], color="#334155", linewidth=1.2)

for i, (_, r) in enumerate(df_sorted.iterrows()):
    pid = int(r["macro_id"])
    y = table_y_start - 0.04 - i * row_h
    col = COLOR_PALETTE[pid]["base"]
    col_light = COLOR_PALETTE[pid]["light"]
    
    # Colored indicator dot
    ax2.scatter(0.05, y + 0.012, color=col, s=40, zorder=5)
    
    # Title & Keywords
    title_short = r["macro_title"]
    if len(title_short) > 28:
        title_short = title_short[:26] + "..."
    ax2.text(0.08, y + 0.018, f"M{pid}: {title_short}", fontsize=10, fontweight="700", color="#F8FAFC")
    ax2.text(0.08, y - 0.005, f"[{r['macro_keywords_summary']}]", fontsize=8.5, fontweight="500", color=col_light)
    
    # Metrics
    ax2.text(0.60, y + 0.008, f"{r['poem_count']:,}", fontsize=9.5, fontweight="600", color="#CBD5E1", ha="right")
    ax2.text(0.76, y + 0.008, f"{r['percentage']:.1f}%", fontsize=9.5, fontweight="700", color="#F8FAFC", ha="right")
    ax2.text(0.95, y + 0.008, f"{r['corpus_prior_probability']:.4f}", fontsize=9.5, fontweight="600", color="#38BDF8", ha="right")
    
    # Subtle separator line
    if i < len(df_sorted) - 1:
        ax2.plot([0.04, 0.96], [y - 0.02, y - 0.02], color="#1E293B", linewidth=0.8)

png_path = OUTPUT_DIR / "macro_pie_chart.png"
fig.savefig(png_path, dpi=300, bbox_inches="tight", facecolor=fig.get_facecolor(), edgecolor="none")
plt.close(fig)
print(f"Saved publication PNG donut chart to {png_path} ({png_path.stat().st_size:,} bytes)")


# ==============================================================================
# 2. GENERATE INTERACTIVE STANDALONE VECTOR SVG DASHBOARD (Widescreen 16:9)
# ==============================================================================
print("Generating interactive standalone SVG donut dashboard...")

SVG_W = 2400
SVG_H = 1380

svg_lines = []
svg_lines.append('<?xml version="1.0" encoding="UTF-8"?>')
svg_lines.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SVG_W} {SVG_H}" width="100%" height="100%" '
                 f'style="background-color: #0A0E1A; font-family: -apple-system, BlinkMacSystemFont, \'Segoe UI\', Roboto, sans-serif;">')

svg_lines.append('<defs>')
svg_lines.append('''  <filter id="shadow" x="-20%" y="-20%" width="140%" height="140%">
    <feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="#000000" flood-opacity="0.6"/>
  </filter>''')
svg_lines.append('''  <style>
    .donut-slice { transition: transform 0.25s ease, opacity 0.2s ease, filter 0.2s ease; cursor: pointer; }
    .donut-slice:hover { opacity: 0.94; filter: drop-shadow(0 0 16px rgba(255, 255, 255, 0.45)); }
    .table-row-group { transition: opacity 0.2s ease; }
    .table-row-group:hover { opacity: 0.9; cursor: pointer; }
  </style>''')
svg_lines.append('</defs>')

# Header
svg_lines.append('<g id="header" transform="translate(60, 55)">')
svg_lines.append('  <text x="0" y="0" font-size="28" font-weight="800" fill="#F8FAFC" letter-spacing="-0.5">CORPUS THEMATIC DISTRIBUTION (1798–1929)</text>')
svg_lines.append('  <text x="0" y="24" font-size="14" font-weight="500" fill="#94A3B8">Relative Proportions of 13 Macro Thematic Pillars across 8,955 Historical English Poems • Primary Assignments &amp; Calibrated Priors</text>')
svg_lines.append('</g>')

# ------------------------------------------------------------------------------
# Left Panel: Donut Chart
# ------------------------------------------------------------------------------
DONUT_PANEL_X = 60
DONUT_PANEL_Y = 110
DONUT_PANEL_W = 1280
DONUT_PANEL_H = 1210

svg_lines.append(f'<g id="donut_panel" transform="translate({DONUT_PANEL_X}, {DONUT_PANEL_Y})">')
svg_lines.append(f'  <rect width="{DONUT_PANEL_W}" height="{DONUT_PANEL_H}" rx="14" fill="#0F172A" stroke="#1E293B" stroke-width="1.5" filter="url(#shadow)"/>')

CX = DONUT_PANEL_W / 2  # 640
CY = DONUT_PANEL_H / 2  # 605
R_OUT = 450
R_IN = 265

# Calculate Slices
current_angle = -math.pi / 2  # Start at 12 o'clock

slice_elements = []
label_elements = []

for _, r in df_sorted.iterrows():
    pid = int(r["macro_id"])
    pct = r["percentage"] / 100.0
    angle_span = pct * 2 * math.pi
    a0 = current_angle
    a1 = current_angle + angle_span
    current_angle = a1
    
    mid_angle = (a0 + a1) / 2
    large_arc = 1 if angle_span > math.pi else 0
    
    # Explode largest slice (M1) slightly outward
    shift_r = 16 if pid == 1 else 0
    scx = CX + shift_r * math.cos(mid_angle)
    scy = CY + shift_r * math.sin(mid_angle)
    
    # Outer arc
    x1 = scx + R_OUT * math.cos(a0)
    y1 = scy + R_OUT * math.sin(a0)
    x2 = scx + R_OUT * math.cos(a1)
    y2 = scy + R_OUT * math.sin(a1)
    
    # Inner arc
    x3 = scx + R_IN * math.cos(a1)
    y3 = scy + R_IN * math.sin(a1)
    x4 = scx + R_IN * math.cos(a0)
    y4 = scy + R_IN * math.sin(a0)
    
    col = COLOR_PALETTE[pid]["base"]
    col_light = COLOR_PALETTE[pid]["light"]
    m_title = html.escape(r["macro_title"])
    kw_anchor = html.escape(str(r["macro_keywords_summary"]))
    
    path_d = f"M {x1:.2f} {y1:.2f} A {R_OUT} {R_OUT} 0 {large_arc} 1 {x2:.2f} {y2:.2f} L {x3:.2f} {y3:.2f} A {R_IN} {R_IN} 0 {large_arc} 0 {x4:.2f} {y4:.2f} Z"
    
    tooltip = html.escape(
        f"Macro {pid}: {r['macro_title']}\n"
        f"Keywords: {r['macro_keywords_summary']}\n"
        f"Primary Poems: {r['poem_count']:,} ({r['percentage']:.1f}%)\n"
        f"Corpus Prior Pr: {r['corpus_prior_probability']:.4f}\n"
        f"Intra-Pillar Cohesion: {r['cohesion_score']:.4f}\n"
        f"Nearest Competing Distance: {r['nearest_competing_distance']:.4f}\n"
        f"Member Granular Facets: {r['member_facet_count']}"
    )
    
    slice_elements.append(
        f'  <path d="{path_d}" fill="{col}" stroke="#0A0E1A" stroke-width="2.5" class="donut-slice" data-macro-id="{pid}">'
        f'<title>{tooltip}</title></path>'
    )
    
    # Text inside slice if sufficiently large (>= 5.5%)
    if r["percentage"] >= 5.5:
        r_mid = (R_OUT + R_IN) / 2
        tx = scx + r_mid * math.cos(mid_angle)
        ty = scy + r_mid * math.sin(mid_angle)
        label_elements.append(
            f'  <text x="{tx:.1f}" y="{ty-4:.1f}" font-size="13" font-weight="800" fill="#FFFFFF" text-anchor="middle" filter="url(#shadow)" class="donut-label" data-macro-id="{pid}">M{pid}</text>'
        )
        label_elements.append(
            f'  <text x="{tx:.1f}" y="{ty+12:.1f}" font-size="12" font-weight="700" fill="{col_light}" text-anchor="middle" class="donut-label" data-macro-id="{pid}">{r["percentage"]:.1f}%</text>'
        )

# Append Donut Slices
svg_lines.append('<g id="donut_chart">')
svg_lines.extend(slice_elements)
svg_lines.extend(label_elements)

# Center Hole Display
svg_lines.append(f'  <circle cx="{CX}" cy="{CY}" r="{R_IN-4}" fill="#0A0E1A" stroke="#1E293B" stroke-width="2.5"/>')
svg_lines.append(f'  <text x="{CX}" y="{CY-26}" font-size="42" font-weight="800" fill="#F8FAFC" text-anchor="middle">8,955</text>')
svg_lines.append(f'  <text x="{CX}" y="{CY+6}" font-size="13" font-weight="700" fill="#94A3B8" text-anchor="middle" letter-spacing="1.5">HISTORICAL POEMS</text>')
svg_lines.append(f'  <text x="{CX}" y="{CY+30}" font-size="12" font-weight="500" fill="#64748B" text-anchor="middle">13 Macro Thematic Pillars</text>')
svg_lines.append(f'  <text x="{CX}" y="{CY+52}" font-size="11" font-weight="600" fill="#38BDF8" text-anchor="middle">Peak Silhouette s = 0.185 (d_cut = 0.61)</text>')
svg_lines.append('</g>')
svg_lines.append('</g>')  # End donut_panel

# ------------------------------------------------------------------------------
# Right Panel: Structured Breakdown Table & Prior Comparison
# ------------------------------------------------------------------------------
TABLE_PANEL_X = 1380
TABLE_PANEL_Y = 110
TABLE_PANEL_W = 960
TABLE_PANEL_H = 1210

svg_lines.append(f'<g id="summary_table_card" transform="translate({TABLE_PANEL_X}, {TABLE_PANEL_Y})">')
svg_lines.append(f'  <rect width="{TABLE_PANEL_W}" height="{TABLE_PANEL_H}" rx="14" fill="#0F172A" stroke="#1E293B" stroke-width="1.5" filter="url(#shadow)"/>')

# Title & Subtitle
svg_lines.append('  <text x="35" y="44" font-size="18" font-weight="800" fill="#F8FAFC">THEMATIC MACRO PILLARS SUMMARY</text>')
svg_lines.append('  <text x="35" y="68" font-size="12" font-weight="400" fill="#64748B">Ranked by primary corpus volume with calibrated corpus priors Pr(M)</text>')

# Table Header
HDR_Y = 96
svg_lines.append(f'  <rect x="25" y="{HDR_Y}" width="{TABLE_PANEL_W - 50}" height="34" rx="6" fill="#1E293B"/>')
svg_lines.append(f'  <text x="45" y="{HDR_Y + 22}" font-size="11.5" font-weight="700" fill="#94A3B8">Pillar / Tradition Title</text>')
svg_lines.append(f'  <text x="580" y="{HDR_Y + 22}" font-size="11.5" font-weight="700" fill="#94A3B8" text-anchor="end">Poems</text>')
svg_lines.append(f'  <text x="730" y="{HDR_Y + 22}" font-size="11.5" font-weight="700" fill="#94A3B8" text-anchor="end">Share %</text>')
svg_lines.append(f'  <text x="900" y="{HDR_Y + 22}" font-size="11.5" font-weight="700" fill="#94A3B8" text-anchor="end">Prior Pr(M)</text>')

ROW_START_Y = 170
ROW_STEP = 76

for i, (_, r) in enumerate(df_sorted.iterrows()):
    pid = int(r["macro_id"])
    y_r = ROW_START_Y + i * ROW_STEP
    col = COLOR_PALETTE[pid]["base"]
    col_light = COLOR_PALETTE[pid]["light"]
    
    t_clean = str(r["macro_title"])
    if len(t_clean) > 36:
        t_clean = t_clean[:34] + "..."
    esc_title = html.escape(t_clean)
    kw_str = str(r["macro_keywords_summary"])
    if len(kw_str) > 42:
        kw_str = kw_str[:40] + "..."
    esc_kw = html.escape(kw_str)
    
    svg_lines.append(f'  <g class="table-row-group" data-macro-id="{pid}">')
    # Indicator dot
    svg_lines.append(f'    <circle cx="45" cy="{y_r - 4}" r="7" fill="{col}"/>')
    # Title & keywords
    svg_lines.append(f'    <text x="65" y="{y_r}" font-size="13" font-weight="700" fill="#F8FAFC">M{pid}: {esc_title}</text>')
    svg_lines.append(f'    <text x="65" y="{y_r + 20}" font-size="11" font-weight="500" fill="{col_light}">[{esc_kw}]</text>')
    # Metrics
    svg_lines.append(f'    <text x="580" y="{y_r + 4}" font-size="13" font-weight="600" fill="#CBD5E1" text-anchor="end">{r["poem_count"]:,}</text>')
    svg_lines.append(f'    <text x="730" y="{y_r + 4}" font-size="14" font-weight="800" fill="#F8FAFC" text-anchor="end">{r["percentage"]:.1f}%</text>')
    svg_lines.append(f'    <text x="900" y="{y_r + 4}" font-size="13" font-weight="600" fill="#38BDF8" text-anchor="end">{r["corpus_prior_probability"]:.4f}</text>')
    # Separator
    if i < len(df_sorted) - 1:
        svg_lines.append(f'    <line x1="25" y1="{y_r + 34}" x2="{TABLE_PANEL_W - 25}" y2="{y_r + 34}" stroke="#1E293B" stroke-width="0.8"/>')
    svg_lines.append('  </g>')

svg_lines.append('</g>')  # End summary_table_card

svg_lines.append('</svg>')

svg_content = "\n".join(svg_lines)
svg_path = OUTPUT_DIR / "macro_pie_chart.svg"
with open(svg_path, "w", encoding="utf-8") as f:
    f.write(svg_content)
print(f"Saved interactive SVG donut dashboard to {svg_path} ({len(svg_lines)} lines, {svg_path.stat().st_size:,} bytes)")

# Mirror to data/topics/
svg_data_path = DATA_DIR / "macro_pie_chart.svg"
with open(svg_data_path, "w", encoding="utf-8") as f:
    f.write(svg_content)
print(f"Mirrored SVG to {svg_data_path}")

print("\nAll macro pie/donut charts successfully generated!")
