#!/usr/bin/env python3
"""
scripts/32_plot_macros_over_time.py

Visualizes the temporal evolution of the 12 Macro Thematic Pillars across
1798–1929 using both high-resolution publication PNG figures (Matplotlib/Seaborn)
and an interactive standalone vector SVG dashboard.

Produces:
1. outputs/topic_discovery/macro_trends_over_time.png (300 DPI composite figure)
2. outputs/topic_discovery/macro_trends_over_time.svg (Interactive standalone SVG)
3. data/topics/macro_trends_over_time.svg (Catalog copy)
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
import seaborn as sns

ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ROOT / "outputs/topic_discovery"
DATA_DIR = ROOT / "data/topics"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR.mkdir(parents=True, exist_ok=True)

# 1. Load Data
PARQUET_PATH = DATA_DIR / "two_tier_assignments_all.parquet"
TRENDS_PATH = DATA_DIR / "two_tier_decadal_trends.csv"
MACRO_PATH = DATA_DIR / "two_tier_macro_catalog.csv"

df_assign = pd.read_parquet(PARQUET_PATH)
df_trends = pd.read_csv(TRENDS_PATH)
df_macro = pd.read_csv(MACRO_PATH)

DECADES = [
    "1790s", "1800s", "1810s", "1820s", "1830s", "1840s",
    "1850s", "1860s", "1870s", "1880s", "1890s", "1900s", "1910s", "1920s"
]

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

# Compute Thematic Composition Matrix P(Macro | Decade)
non_abstained = df_assign[~df_assign["is_theme_abstained"] & (df_assign["decade"] != "Unknown")]
crosstab_raw = pd.crosstab(non_abstained["primary_macro_id"], non_abstained["decade"])
crosstab_pct = crosstab_raw.div(crosstab_raw.sum(axis=0), axis=1) * 100.0

n_macros = len(df_macro)

# Extract Lift Dictionary R_{k, d}
lift_dict = {}
for idx, row in df_trends.iterrows():
    pid = int(row["pillar_id"])
    lift_dict[pid] = {}
    for d_idx, dec in enumerate(DECADES):
        lift_col = f"lift_{dec}"
        lift_dict[pid][dec] = float(row.get(lift_col, 0.0))

print(f"Loaded {len(df_assign):,} poems across {len(DECADES)} decades for {n_macros} macros.")

# ==============================================================================
# 2. GENERATE HIGH-RESOLUTION PUBLICATION PNG PLOT (Matplotlib & Seaborn)
# ==============================================================================
print("Generating publication-grade PNG visualization (300 DPI)...")

plt.style.use("dark_background")
fig = plt.figure(figsize=(22, 32), dpi=300)
fig.patch.set_facecolor("#0A0E1A")

gs = fig.add_gridspec(3, 1, height_ratios=[1.1, 1.1, 2.0], hspace=0.30)

macro_ids = df_macro.sort_values("macro_id")["macro_id"].tolist()

# ------------------------------------------------------------------------------
# Panel A: 100% Stacked Area Composition over Time
# ------------------------------------------------------------------------------
ax1 = fig.add_subplot(gs[0])
ax1.set_facecolor("#0F172A")

x_indices = np.arange(len(DECADES))
composition_stack = np.zeros((n_macros, len(DECADES)))
for i, pid in enumerate(macro_ids):
    for d_idx, dec in enumerate(DECADES):
        composition_stack[i, d_idx] = crosstab_pct.loc[pid, dec] if (pid in crosstab_pct.index and dec in crosstab_pct.columns) else 0.0

y_stack = np.cumsum(composition_stack, axis=0)

# Plot stacked areas
first_pid = macro_ids[0]
ax1.fill_between(x_indices, 0, y_stack[0], color=COLOR_PALETTE[first_pid]["base"], alpha=0.85, label=f"M{first_pid}: {COLOR_PALETTE[first_pid]['name']}")
for i in range(1, n_macros):
    pid = macro_ids[i]
    ax1.fill_between(
        x_indices,
        y_stack[i - 1],
        y_stack[i],
        color=COLOR_PALETTE[pid]["base"],
        alpha=0.85,
        label=f"M{pid}: {COLOR_PALETTE[pid]['name']}",
    )

ax1.set_title("A. Thematic Composition of Historical English Poetry (1790s–1920s)\nNormalized Share of Active Macro Pillars per Decade",
              fontsize=16, fontweight="bold", pad=14, color="#F8FAFC", loc="left")
ax1.set_ylabel("Share within Decade (%)", fontsize=12, fontweight="600", color="#94A3B8")
ax1.set_xticks(x_indices)
ax1.set_xticklabels(DECADES, fontsize=11, fontweight="600", color="#CBD5E1")
ax1.set_xlim(0, len(DECADES) - 1)
ax1.set_ylim(0, 100)
ax1.grid(True, linestyle="--", alpha=0.25, color="#475569")

# Annotations for major literary milestones
ax1.annotate("High Romantic Peak\n(Scott, Byron, Shelley)", xy=(3, 75), xytext=(2.2, 88),
             arrowprops=dict(facecolor="#FDA4AF", shrink=0.05, width=1.5, headwidth=6),
             fontsize=10, fontweight="bold", color="#FDA4AF", ha="center")

ax1.annotate("Lear Nonsense Explosion\n(Book of Nonsense, 1846)", xy=(5, 30), xytext=(5, 12),
             arrowprops=dict(facecolor="#BEF264", shrink=0.05, width=1.5, headwidth=6),
             fontsize=10, fontweight="bold", color="#BEF264", ha="center")

ax1.annotate("Modernist / Realist Diversification\n(Spoon River & Dialect Surge)", xy=(12, 50), xytext=(10.5, 65),
             arrowprops=dict(facecolor="#FBBF24", shrink=0.05, width=1.5, headwidth=6),
             fontsize=10, fontweight="bold", color="#FBBF24", ha="center")

ax1.legend(loc="upper left", bbox_to_anchor=(1.01, 1.0), frameon=True, facecolor="#0F172A",
           edgecolor="#334155", fontsize=10, title="Macro Thematic Pillars", title_fontsize=11)

# ------------------------------------------------------------------------------
# Panel B: Relative Historical Enrichment Lift R_{k, d} Heatmap
# ------------------------------------------------------------------------------
ax2 = fig.add_subplot(gs[1])
ax2.set_facecolor("#0F172A")

macro_labels_short = [
    f"M{r['macro_id']}: {r['macro_title']}"
    for _, r in df_macro.iterrows()
]

# Build 2D lift array aligned with macro_ids
lift_matrix_arr = np.zeros((n_macros, len(DECADES)))
for i, pid in enumerate(macro_ids):
    for d_idx, dec in enumerate(DECADES):
        lift_matrix_arr[i, d_idx] = lift_dict.get(pid, {}).get(dec, 0.0)

# Custom colormap for lift
cmap = sns.dark_palette("#38BDF8", n_colors=100, as_cmap=True)

sns.heatmap(
    lift_matrix_arr,
    ax=ax2,
    cmap="rocket_r",
    annot=True,
    fmt=".1f",
    annot_kws={"size": 9.5, "weight": "bold"},
    cbar_kws={"label": "Relative Enrichment Lift R_{k,d}"},
    xticklabels=DECADES,
    yticklabels=macro_labels_short,
    linewidths=0.5,
    linecolor="#1E293B",
)

ax2.set_title("B. Historical Relative Enrichment Lift ($R_{k, d} = \\Pr(d \\mid k) / \\Pr(d)$)\nValues > 1.0 indicate statistical over-representation in that decade; > 2.0 indicates intense historical concentration",
              fontsize=16, fontweight="bold", pad=14, color="#F8FAFC", loc="left")
ax2.set_xlabel("Publication Decade", fontsize=12, fontweight="600", color="#94A3B8")
ax2.tick_params(axis="x", rotation=0, labelsize=11, colors="#CBD5E1")
ax2.tick_params(axis="y", labelsize=10, colors="#CBD5E1")

# ------------------------------------------------------------------------------
# Panel C: 13-Panel Small Multiples Grid (Continuous Trajectories)
# ------------------------------------------------------------------------------
sub_gs = gs[2].subgridspec(5, 3, hspace=0.45, wspace=0.25)

for i, pid in enumerate(macro_ids):
    row_idx = i // 3
    col_idx = i % 3
    sub_ax = fig.add_subplot(sub_gs[row_idx, col_idx])
    sub_ax.set_facecolor("#0F172A")

    col_base = COLOR_PALETTE[pid]["base"]
    col_light = COLOR_PALETTE[pid]["light"]
    m_row = df_macro[df_macro["macro_id"] == pid].iloc[0]

    # Percentage trajectory within macro P(d | k)
    p_d_k = [df_trends[df_trends["pillar_id"] == pid][f"pct_{d}"].values[0] for d in DECADES]

    sub_ax.plot(x_indices, p_d_k, color=col_base, linewidth=2.4, marker="o", markersize=4.5)
    sub_ax.fill_between(x_indices, 0, p_d_k, color=col_base, alpha=0.25)

    peak_idx = int(np.argmax(p_d_k))
    peak_val = p_d_k[peak_idx]
    peak_dec = DECADES[peak_idx]

    sub_ax.scatter([peak_idx], [peak_val], color="#FFFFFF", s=35, zorder=5, edgecolor=col_base, linewidth=1.5)
    sub_ax.text(peak_idx, peak_val + max(2.5, peak_val * 0.08), f"{peak_dec}\n({peak_val:.1f}%)",
                fontsize=8, fontweight="bold", color="#F8FAFC", ha="center")

    title_clean = m_row["macro_title"]
    if len(title_clean) > 36:
        title_clean = title_clean[:34] + "..."
    sub_ax.set_title(f"M{pid}: {title_clean}\n[{m_row['macro_keywords_summary']}]",
                     fontsize=10.5, fontweight="bold", color=col_light, pad=6, loc="left")

    sub_ax.set_xticks(x_indices[::2])
    sub_ax.set_xticklabels(DECADES[::2], fontsize=8.5, color="#94A3B8")
    sub_ax.set_ylabel("% of Macro", fontsize=8.5, color="#64748B")
    sub_ax.set_ylim(0, max(p_d_k) * 1.35 + 2.0)
    sub_ax.grid(True, linestyle=":", alpha=0.3, color="#334155")

for unused in range(n_macros, 15):
    fig.add_subplot(sub_gs[unused // 3, unused % 3]).axis("off")

png_path = OUTPUT_DIR / "macro_trends_over_time.png"
fig.savefig(png_path, dpi=300, bbox_inches="tight", facecolor=fig.get_facecolor(), edgecolor="none")
plt.close(fig)
print(f"Saved PNG publication figure to {png_path} ({png_path.stat().st_size:,} bytes)")


# ==============================================================================
# 3. GENERATE INTERACTIVE STANDALONE VECTOR SVG DASHBOARD
# ==============================================================================
print("Generating interactive standalone SVG dashboard...")

SVG_WIDTH = 2400
SVG_HEIGHT = 1650

svg_lines = []
svg_lines.append('<?xml version="1.0" encoding="UTF-8"?>')
svg_lines.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SVG_WIDTH} {SVG_HEIGHT}" width="100%" height="100%" '
                 f'style="background-color: #0A0E1A; font-family: -apple-system, BlinkMacSystemFont, \'Segoe UI\', Roboto, sans-serif;">')

svg_lines.append('<defs>')
svg_lines.append('''  <filter id="shadow" x="-20%" y="-20%" width="140%" height="140%">
    <feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="#000000" flood-opacity="0.6"/>
  </filter>''')
svg_lines.append('''  <style>
    .legend-item:hover { opacity: 1.0; cursor: pointer; }
    .data-point { transition: r 0.2s ease, fill 0.2s ease; }
    .data-point:hover { r: 7px; fill: #FFFFFF !important; cursor: pointer; }
    .heatmap-cell { transition: opacity 0.2s ease, stroke-width 0.2s ease; }
    .heatmap-cell:hover { opacity: 1.0; stroke: #FFFFFF !important; stroke-width: 2px !important; cursor: pointer; }
    .line-series { transition: stroke-width 0.2s ease, opacity 0.2s ease; }
    .line-series:hover { stroke-width: 4.5px !important; opacity: 1.0 !important; cursor: pointer; }
  </style>''')
svg_lines.append('</defs>')

# Header
svg_lines.append('<g id="header" transform="translate(60, 65)">')
svg_lines.append('  <text x="0" y="0" font-size="28" font-weight="800" fill="#F8FAFC" letter-spacing="-0.5">TEMPORAL TRAJECTORIES OF HISTORICAL ENGLISH POETRY (1798–1929)</text>')
svg_lines.append(f'  <text x="0" y="24" font-size="14" font-weight="500" fill="#94A3B8">Decadal Dynamics of {n_macros} Macro Thematic Pillars across 8,955 Canonical Poems • Normalized Market Shares and Relative Historical Enrichment</text>')
svg_lines.append('</g>')

# ------------------------------------------------------------------------------
# Left Chart: Multi-Line Trajectory Chart (Decadal Share P(Macro | Decade))
# ------------------------------------------------------------------------------
CHART_X = 60
CHART_Y = 130
CHART_W = 1420
CHART_H = 720

svg_lines.append(f'<g id="line_chart" transform="translate({CHART_X}, {CHART_Y})">')
svg_lines.append(f'  <rect width="{CHART_W}" height="{CHART_H}" rx="12" fill="#0F172A" stroke="#1E293B" stroke-width="1.5" filter="url(#shadow)"/>')
svg_lines.append('  <text x="30" y="38" font-size="16" font-weight="700" fill="#F8FAFC">A. Decadal Thematic Trajectories (% Share within Decade)</text>')
svg_lines.append('  <text x="30" y="56" font-size="11" font-weight="400" fill="#64748B">Shows how the thematic landscape shifted from Romantic Epic &amp; Odes to Victorian Whimsy and Modern Realism</text>')

PLOT_PAD_L = 70
PLOT_PAD_R = 50
PLOT_PAD_T = 90
PLOT_PAD_B = 60
PW = CHART_W - PLOT_PAD_L - PLOT_PAD_R
PH = CHART_H - PLOT_PAD_T - PLOT_PAD_B

# Y Axis Gridlines (0% to 80%)
MAX_Y = 80.0
for y_val in [0, 20, 40, 60, 80]:
    y_pos = PLOT_PAD_T + PH - (y_val / MAX_Y) * PH
    svg_lines.append(f'  <line x1="{PLOT_PAD_L}" y1="{y_pos:.1f}" x2="{PLOT_PAD_L + PW}" y2="{y_pos:.1f}" stroke="#334155" stroke-width="1" stroke-dasharray="4,4" stroke-opacity="0.5"/>')
    svg_lines.append(f'  <text x="{PLOT_PAD_L - 12}" y="{y_pos + 4:.1f}" font-size="11" font-weight="500" fill="#94A3B8" text-anchor="end">{y_val}%</text>')

# X Axis Ticks
dec_x_coords = {}
for i, dec in enumerate(DECADES):
    x_pos = PLOT_PAD_L + (i / (len(DECADES) - 1)) * PW
    dec_x_coords[dec] = x_pos
    svg_lines.append(f'  <line x1="{x_pos:.1f}" y1="{PLOT_PAD_T}" x2="{x_pos:.1f}" y2="{PLOT_PAD_T + PH}" stroke="#1E293B" stroke-width="1"/>')
    svg_lines.append(f'  <text x="{x_pos:.1f}" y="{PLOT_PAD_T + PH + 22}" font-size="11" font-weight="600" fill="#CBD5E1" text-anchor="middle">{dec}</text>')

# Plot lines and points for each macro
for pid in df_macro.sort_values("macro_id")["macro_id"].tolist():
    col = COLOR_PALETTE[pid]["base"]
    m_name = COLOR_PALETTE[pid]["name"]
    m_full_title = df_macro[df_macro["macro_id"] == pid]["macro_title"].values[0]
    
    pts = []
    for dec in DECADES:
        val = crosstab_pct.loc[pid, dec] if (pid in crosstab_pct.index and dec in crosstab_pct.columns) else 0.0
        x_pos = dec_x_coords[dec]
        y_pos = PLOT_PAD_T + PH - (min(MAX_Y, val) / MAX_Y) * PH
        pts.append((x_pos, y_pos, val, dec))
    
    # Path
    path_d = "M " + " L ".join([f"{x:.1f},{y:.1f}" for x, y, _, _ in pts])
    svg_lines.append(f'  <!-- Macro {pid} Path -->')
    svg_lines.append(f'  <path d="{path_d}" fill="none" stroke="{col}" stroke-width="2.5" opacity="0.85" class="line-series" data-macro-id="{pid}"/>')
    
    # Circles & Tooltips
    for x_pos, y_pos, val, dec in pts:
        lift_val = lift_dict.get(pid, {}).get(dec, 0.0)
        tooltip = html.escape(f"Macro {pid}: {m_full_title}&#10;Decade: {dec}&#10;Share in Decade: {val:.1f}%&#10;Relative Enrichment Lift: {lift_val:.2f}x")
        svg_lines.append(f'  <circle cx="{x_pos:.1f}" cy="{y_pos:.1f}" r="4" fill="{col}" stroke="#0F172A" stroke-width="1.5" class="data-point" data-macro-id="{pid}">')
        svg_lines.append(f'    <title>{tooltip}</title>')
        svg_lines.append('  </circle>')

svg_lines.append('</g>')

# ------------------------------------------------------------------------------
# Right Panel: Interactive Macro Legend & Key Metrics Cards
# ------------------------------------------------------------------------------
LEG_X = 1510
LEG_Y = 130
LEG_W = 830
LEG_H = 720

svg_lines.append(f'<g id="legend_panel" transform="translate({LEG_X}, {LEG_Y})">')
svg_lines.append(f'  <rect width="{LEG_W}" height="{LEG_H}" rx="12" fill="#0F172A" stroke="#1E293B" stroke-width="1.5" filter="url(#shadow)"/>')
svg_lines.append('  <text x="24" y="38" font-size="16" font-weight="700" fill="#F8FAFC">Macro Thematic Pillars &amp; Historical Anchors</text>')
svg_lines.append('  <text x="24" y="56" font-size="11" font-weight="400" fill="#64748B">Click/hover to inspect macro details, corpus shares, and canonical poets</text>')

card_spacing = (LEG_H - 90) / n_macros
card_h = min(44, card_spacing - 6)

for idx, r in df_macro.iterrows():
    pid = int(r["macro_id"])
    col = COLOR_PALETTE[pid]["base"]
    col_light = COLOR_PALETTE[pid]["light"]
    item_y = 80 + idx * card_spacing
    
    svg_lines.append(f'  <g class="legend-item" data-macro-id="{pid}" transform="translate(24, {item_y:.1f})">')
    svg_lines.append(f'    <rect width="{LEG_W - 48}" height="{card_h:.1f}" rx="8" fill="#1E293B" fill-opacity="0.6" stroke="#334155" stroke-width="1"/>')
    svg_lines.append(f'    <circle cx="20" cy="{card_h/2:.1f}" r="7" fill="{col}"/>')
    svg_lines.append(f'    <text x="36" y="{card_h/2 - 2:.1f}" font-size="11.5" font-weight="700" fill="#F8FAFC">M{pid}: {html.escape(r["macro_title"])}</text>')
    svg_lines.append(f'    <text x="36" y="{card_h/2 + 12:.1f}" font-size="9.5" font-weight="500" fill="{col_light}">[{html.escape(r["macro_keywords_summary"])}]</text>')
    
    # Prior and Count
    svg_lines.append(f'    <text x="{LEG_W - 65}" y="{card_h/2 - 2:.1f}" font-size="11" font-weight="700" fill="#CBD5E1" text-anchor="end">{r["corpus_prior_probability"]*100:.1f}%</text>')
    svg_lines.append(f'    <text x="{LEG_W - 65}" y="{card_h/2 + 11:.1f}" font-size="9" font-weight="500" fill="#64748B" text-anchor="end">{r["poem_count"]:,} poems</text>')
    svg_lines.append('  </g>')

svg_lines.append('</g>')

# ------------------------------------------------------------------------------
# Bottom Panel: Relative Historical Enrichment Heatmap Matrix
# ------------------------------------------------------------------------------
HEAT_X = 60
HEAT_Y = 880
HEAT_W = 2280
HEAT_H = 710

svg_lines.append(f'<g id="heatmap_panel" transform="translate({HEAT_X}, {HEAT_Y})">')
svg_lines.append(f'  <rect width="{HEAT_W}" height="{HEAT_H}" rx="12" fill="#0F172A" stroke="#1E293B" stroke-width="1.5" filter="url(#shadow)"/>')
svg_lines.append('  <text x="30" y="38" font-size="16" font-weight="700" fill="#F8FAFC">B. Historical Relative Enrichment Lift Heatmap Matrix ($R_{k, d} = \\Pr(d \\mid k) / \\Pr(d)$)</text>')
svg_lines.append('  <text x="30" y="56" font-size="11" font-weight="400" fill="#64748B">Identifies the specific decade where each poetic movement was uniquely concentrated relative to global corpus volume</text>')

H_PAD_L = 360
H_PAD_R = 40
H_PAD_T = 90
H_PAD_B = 50
HW = HEAT_W - H_PAD_L - H_PAD_R
HH = HEAT_H - H_PAD_T - H_PAD_B

cell_w = HW / len(DECADES)
cell_h = HH / n_macros

# Decade Column Headers
for j, dec in enumerate(DECADES):
    cx = H_PAD_L + j * cell_w + cell_w / 2
    svg_lines.append(f'  <text x="{cx:.1f}" y="{H_PAD_T - 12}" font-size="12" font-weight="700" fill="#CBD5E1" text-anchor="middle">{dec}</text>')

# Rows for each macro
for row_idx, pid in enumerate(df_macro.sort_values("macro_id")["macro_id"].tolist()):
    cy = H_PAD_T + row_idx * cell_h + cell_h / 2
    m_title = df_macro[df_macro["macro_id"] == pid]["macro_title"].values[0]
    col = COLOR_PALETTE[pid]["base"]
    
    # Row label
    svg_lines.append(f'  <text x="{H_PAD_L - 16}" y="{cy + 4:.1f}" font-size="11.5" font-weight="600" fill="#E2E8F0" text-anchor="end" class="heatmap-row-label" data-macro-id="{pid}">M{pid}: {html.escape(m_title)}</text>')
    
    for j, dec in enumerate(DECADES):
        rx = H_PAD_L + j * cell_w
        ry = H_PAD_T + row_idx * cell_h
        lift = lift_dict.get(pid, {}).get(dec, 0.0)
        
        # Color intensity based on lift
        if lift == 0.0:
            fill_col = "#0B1120"
            text_col = "#334155"
        elif lift < 1.0:
            intensity = min(1.0, lift / 1.0)
            fill_col = f"rgb({int(15 + 20*intensity)}, {int(23 + 30*intensity)}, {int(42 + 40*intensity)})"
            text_col = "#94A3B8"
        elif lift < 2.0:
            # Moderate enrichment
            fill_col = f"rgb({int(30 + 80*(lift-1.0))}, {int(40 + 60*(lift-1.0))}, {int(80 + 30*(lift-1.0))})"
            text_col = "#E2E8F0"
        else:
            # High enrichment (>2.0x lift)
            glow_intensity = min(1.0, (lift - 2.0) / 4.0)
            fill_col = f"rgb({int(180 + 75*glow_intensity)}, {int(40 + 30*glow_intensity)}, {int(70 + 20*glow_intensity)})"
            text_col = "#FFFFFF"
        
        tooltip = html.escape(f"Macro {pid}: {m_title}&#10;Decade: {dec}&#10;Relative Lift: {lift:.2f}x&#10;({'High Historical Concentration' if lift >= 2.0 else 'Moderate Concentration' if lift >= 1.0 else 'Under-represented'})")
        svg_lines.append(f'  <rect x="{rx+2:.1f}" y="{ry+2:.1f}" width="{cell_w-4:.1f}" height="{cell_h-4:.1f}" rx="4" fill="{fill_col}" stroke="#1E293B" stroke-width="1" class="heatmap-cell" data-macro-id="{pid}">')
        svg_lines.append(f'    <title>{tooltip}</title>')
        svg_lines.append('  </rect>')
        
        # Text label inside cell
        font_weight = "800" if lift >= 2.0 else "600"
        svg_lines.append(f'  <text x="{rx + cell_w/2:.1f}" y="{ry + cell_h/2 + 4:.1f}" font-size="10.5" font-weight="{font_weight}" fill="{text_col}" text-anchor="middle">{lift:.1f}x</text>')

svg_lines.append('</g>')
svg_lines.append('</svg>')

svg_content = "\n".join(svg_lines)
svg_path = OUTPUT_DIR / "macro_trends_over_time.svg"
with open(svg_path, "w", encoding="utf-8") as f:
    f.write(svg_content)
print(f"Saved interactive SVG dashboard to {svg_path} ({len(svg_lines)} lines, {svg_path.stat().st_size:,} bytes)")

# Mirror to data/topics/
svg_data_path = DATA_DIR / "macro_trends_over_time.svg"
with open(svg_data_path, "w", encoding="utf-8") as f:
    f.write(svg_content)
print(f"Mirrored SVG to {svg_data_path}")

print("\nAll temporal plots successfully generated!")
