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
    6: {"base": "#10B981", "light": "#A7F3D0", "name": "Seasonal Pastoral & Orchards"},
    7: {"base": "#0284C7", "light": "#BAE6FD", "name": "Nocturne, Cosmos & Waters"},
    8: {"base": "#0D9488", "light": "#99F6E4", "name": "Oceanic Maritime Voyages"},
    9: {"base": "#D946EF", "light": "#F5D0FE", "name": "Aestheticism & Decadence"},
    10: {"base": "#EC4899", "light": "#FBCFE8", "name": "Romantic Passion & Roses"},
    11: {"base": "#8B5CF6", "light": "#DDD6FE", "name": "Elegiac Mourning & Faith"},
    12: {"base": "#F59E0B", "light": "#FDE68A", "name": "Avian Lyric & Melody"},
    13: {"base": "#4F46E5", "light": "#C7D2FE", "name": "Sacred Devotion & Sonnets"},
}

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
ax1.text(0, 0.12, "8,955", fontsize=30, fontweight="800", color="#F8FAFC", ha="center", va="center")
ax1.text(0, -0.06, "HISTORICAL POEMS", fontsize=10, fontweight="700", color="#94A3B8", ha="center", va="center")
ax1.text(0, -0.22, "12 Macro Pillars\nMean Cohesion = 0.892", fontsize=9.5, fontweight="500", color="#64748B", ha="center", va="center")

ax1.set_title("Corpus Distribution across 12 Macro Pillars (1798–1929)\nPrimary Assignment Share (N = 8,955 poems)",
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
# 2. GENERATE INTERACTIVE STANDALONE VECTOR SVG DASHBOARD
# ==============================================================================
print("Generating interactive standalone SVG donut dashboard...")

SVG_W = 2000
SVG_H = 1200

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
    .donut-slice:hover { opacity: 0.92; filter: drop-shadow(0 0 12px rgba(255, 255, 255, 0.4)); transform: scale(1.025); transform-origin: 520px 620px; }
    .legend-card { transition: transform 0.2s ease, fill-opacity 0.2s ease; cursor: pointer; }
    .legend-card:hover { transform: translateX(6px); }
  </style>''')
svg_lines.append('</defs>')

# Header
svg_lines.append('<g id="header" transform="translate(60, 65)">')
svg_lines.append('  <text x="0" y="0" font-size="28" font-weight="800" fill="#F8FAFC" letter-spacing="-0.5">CORPUS THEMATIC DISTRIBUTION (1798–1929)</text>')
svg_lines.append('  <text x="0" y="24" font-size="14" font-weight="500" fill="#94A3B8">Relative Proportions of 12 Macro Thematic Pillars across 8,955 Historical English Poems • Primary Assignments and Calibrated Priors</text>')
svg_lines.append('</g>')

# Donut Geometry Settings
CX = 520
CY = 620
R_OUT = 360
R_IN = 210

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
    
    # Outer arc
    x1 = CX + R_OUT * math.cos(a0)
    y1 = CY + R_OUT * math.sin(a0)
    x2 = CX + R_OUT * math.cos(a1)
    y2 = CY + R_OUT * math.sin(a1)
    
    # Inner arc
    x3 = CX + R_IN * math.cos(a1)
    y3 = CY + R_IN * math.sin(a1)
    x4 = CX + R_IN * math.cos(a0)
    y4 = CY + R_IN * math.sin(a0)
    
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
    
    # Text inside slice if sufficiently large (>= 6%)
    if r["percentage"] >= 6.0:
        r_mid = (R_OUT + R_IN) / 2
        tx = CX + r_mid * math.cos(mid_angle)
        ty = CY + r_mid * math.sin(mid_angle)
        label_elements.append(
            f'  <text x="{tx:.1f}" y="{ty-4:.1f}" font-size="12" font-weight="800" fill="#FFFFFF" text-anchor="middle" filter="url(#shadow)" class="donut-label" data-macro-id="{pid}">M{pid}</text>'
        )
        label_elements.append(
            f'  <text x="{tx:.1f}" y="{ty+11:.1f}" font-size="11" font-weight="700" fill="{col_light}" text-anchor="middle" class="donut-label" data-macro-id="{pid}">{r["percentage"]:.1f}%</text>'
        )

# Append Donut Slices
svg_lines.append('<g id="donut_chart">')
svg_lines.extend(slice_elements)
svg_lines.extend(label_elements)

# Center Hole Display
svg_lines.append(f'  <circle cx="{CX}" cy="{CY}" r="{R_IN-2}" fill="#0F172A" stroke="#1E293B" stroke-width="2"/>')
svg_lines.append(f'  <text x="{CX}" y="{CY-22}" font-size="36" font-weight="800" fill="#F8FAFC" text-anchor="middle">8,955</text>')
svg_lines.append(f'  <text x="{CX}" y="{CY+4}" font-size="11" font-weight="700" fill="#94A3B8" text-anchor="middle" letter-spacing="1.5">HISTORICAL POEMS</text>')
svg_lines.append(f'  <text x="{CX}" y="{CY+26}" font-size="11" font-weight="500" fill="#64748B" text-anchor="middle">12 Macro Pillars</text>')
svg_lines.append(f'  <text x="{CX}" y="{CY+44}" font-size="10" font-weight="600" fill="#38BDF8" text-anchor="middle">Mean Cohesion = 0.892</text>')
svg_lines.append('</g>')

# ------------------------------------------------------------------------------
# Right Panel: Interactive Macro Detail Cards (2 Columns x 6 Rows)
# ------------------------------------------------------------------------------
PANEL_X = 1000
PANEL_Y = 140
PANEL_W = 940
CARD_W = 455
CARD_H = 76

svg_lines.append(f'<g id="cards_panel" transform="translate({PANEL_X}, {PANEL_Y})">')
svg_lines.append('  <text x="0" y="0" font-size="18" font-weight="700" fill="#F8FAFC">Macro Thematic Pillars Breakdown</text>')
svg_lines.append('  <text x="0" y="20" font-size="12" font-weight="400" fill="#64748B">Hover over any card or donut slice to inspect underlying thematic metadata</text>')

for idx, r in df_sorted.iterrows():
    pid = int(r["macro_id"])
    col = COLOR_PALETTE[pid]["base"]
    col_light = COLOR_PALETTE[pid]["light"]
    
    col_idx = idx % 2
    row_idx = idx // 2
    
    card_x = col_idx * (CARD_W + 20)
    card_y = 45 + row_idx * (CARD_H + 14)
    
    raw_title = r["macro_title"]
    title_display = html.escape(raw_title if len(raw_title) <= 34 else raw_title[:32] + "...")
    kw_anchor = html.escape(str(r["macro_keywords_summary"]))
    
    card_tooltip = html.escape(
        f"Macro {pid}: {raw_title}\n"
        f"Empirical Anchor: {r['macro_keywords_summary']}\n"
        f"Primary Poems: {r['poem_count']:,} ({r['percentage']:.1f}%)\n"
        f"Corpus Prior Pr: {r['corpus_prior_probability']:.4f}\n"
        f"Intra-Pillar Cohesion: {r['cohesion_score']:.4f}\n"
        f"Nearest Competing Distance: {r['nearest_competing_distance']:.4f}"
    )
    
    svg_lines.append(f'  <g class="legend-card" data-macro-id="{pid}" transform="translate({card_x}, {card_y})">')
    svg_lines.append(f'    <rect width="{CARD_W}" height="{CARD_H}" rx="10" fill="#0F172A" stroke="#1E293B" stroke-width="1.2" filter="url(#shadow)">')
    svg_lines.append(f'      <title>{card_tooltip}</title>')
    svg_lines.append('    </rect>')
    
    # Left color strip
    svg_lines.append(f'    <rect x="0" y="0" width="8" height="{CARD_H}" rx="4" fill="{col}"/>')
    
    # Text content
    svg_lines.append(f'    <text x="22" y="24" font-size="12" font-weight="700" fill="#F8FAFC">M{pid}: {title_display}</text>')
    svg_lines.append(f'    <text x="22" y="42" font-size="10" font-weight="500" fill="{col_light}">[{kw_anchor}]</text>')
    svg_lines.append(f'    <text x="22" y="60" font-size="9.5" font-weight="500" fill="#94A3B8">{r["member_facet_count"]} Facet{"s" if r["member_facet_count"] > 1 else ""} • Cohesion {r["cohesion_score"]:.3f}</text>')
    
    # Right-aligned stats
    svg_lines.append(f'    <text x="{CARD_W - 18}" y="24" font-size="13" font-weight="800" fill="#FFFFFF" text-anchor="end">{r["percentage"]:.1f}%</text>')
    svg_lines.append(f'    <text x="{CARD_W - 18}" y="42" font-size="10" font-weight="600" fill="#94A3B8" text-anchor="end">{r["poem_count"]:,} poems</text>')
    svg_lines.append(f'    <text x="{CARD_W - 18}" y="60" font-size="9.5" font-weight="700" fill="#38BDF8" text-anchor="end">Pr: {r["corpus_prior_probability"]:.4f}</text>')
    
    svg_lines.append('  </g>')

svg_lines.append('</g>')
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
