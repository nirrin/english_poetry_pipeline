#!/usr/bin/env python3
"""
Plot the top 10 discovered topics over time (1798–1929).
Produces publication-ready multi-panel visualizations:
1. Composite figure: Decadal trends overlay + Small multiples + Heatmap.
2. Individual focused plots.
Saves outputs to both `reports/figures/` and the artifacts directory.
"""

import os
import shutil
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Set publication style
plt.style.use('seaborn-v0_8-whitegrid')
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['font.size'] = 10
plt.rcParams['axes.titlesize'] = 11
plt.rcParams['axes.titleweight'] = 'bold'
plt.rcParams['axes.labelsize'] = 10
plt.rcParams['axes.labelweight'] = 'bold'
plt.rcParams['figure.titlesize'] = 14
plt.rcParams['figure.titleweight'] = 'bold'

ARTIFACT_DIR = "/var/home/nir/.gemini/antigravity-cli/brain/ab15629f-467b-4c8c-b393-89079d48c332"
FIG_DIR = "reports/figures"
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(ARTIFACT_DIR, exist_ok=True)

# 1. Load data
topics_df = pd.read_csv("data/topics/discovered_60_topics.csv")
pct_df = pd.read_csv("data/trends/discovered_primary_topic_pct_by_decade.csv")
cont_df = pd.read_csv("data/trends/discovered_60_trends_by_decade.csv")

# Identify top 10 topics by poem count
top10_meta = topics_df.sort_values(by="poem_count", ascending=False).head(10).reset_index(drop=True)
top10_ids = top10_meta["topic_id"].tolist()
top10_titles = dict(zip(top10_meta["topic_id"], top10_meta["topic_title"]))

print(f"Top 10 topics selected: {top10_ids}")
for _, r in top10_meta.iterrows():
    print(f"  Topic {r['topic_id']}: {r['topic_title']} (N={r['poem_count']}, {r['sample_share_pct']:.1f}%)")

# Extract decade columns
decades = [c for c in pct_df.columns if c not in ["topic_id", "topic_title"]]
decade_labels = [f"{d}s" for d in decades]
decade_years = [int(d) for d in decades]

# Filter percentage dataframe for top 10
top10_pct = pct_df[pct_df["topic_id"].isin(top10_ids)].copy()
top10_pct["sort_idx"] = top10_pct["topic_id"].map(lambda x: top10_ids.index(x))
top10_pct = top10_pct.sort_values("sort_idx").reset_index(drop=True)

# Filter continuous dataframe for top 10
top10_cont = cont_df[cont_df["topic_id"].isin(top10_ids)].copy()
top10_cont["sort_idx"] = top10_cont["topic_id"].map(lambda x: top10_ids.index(x))
top10_cont = top10_cont.sort_values("sort_idx").reset_index(drop=True)

# Palettes
colors = sns.color_palette("tab10", 10)

# ==============================================================================
# FIGURE 1: Comprehensive 3-Panel Figure
# ==============================================================================
fig = plt.figure(figsize=(16, 14), constrained_layout=True)
gs = fig.add_gridspec(3, 2, height_ratios=[1.2, 1.4, 1.0])

# Subplot 1 (Top Spanning): Line plot of percentage shares
ax1 = fig.add_subplot(gs[0, :])
for i, (_, row) in enumerate(top10_pct.iterrows()):
    vals = row[decades].values.astype(float)
    label = f"T{row['topic_id']}: {row['topic_title']}"
    ax1.plot(decade_labels, vals, marker='o', linewidth=2.2, markersize=5, label=label, color=colors[i])

ax1.set_title("A. Top 10 Topics Decadal Prevalence (% of Poems per Decade, 1798–1929)", pad=10)
ax1.set_xlabel("Decade")
ax1.set_ylabel("Share of Decade's Poems (%)")
ax1.set_ylim(bottom=0)
ax1.legend(loc="upper left", bbox_to_anchor=(1.01, 1.0), frameon=True, fontsize=9, title="Top 10 Topics")
ax1.grid(True, linestyle="--", alpha=0.6)

# Subplot 2 (Middle Left & Right): Small multiples (2x5 grid embedded)
sub_gs = gs[1, :].subgridspec(2, 5)
for idx, (_, row) in enumerate(top10_pct.iterrows()):
    r_idx, c_idx = divmod(idx, 5)
    ax_sub = fig.add_subplot(sub_gs[r_idx, c_idx])
    vals = row[decades].values.astype(float)
    c = colors[idx]
    
    ax_sub.plot(decade_labels, vals, color=c, linewidth=2)
    ax_sub.fill_between(decade_labels, vals, alpha=0.25, color=c)
    
    # Peak annotation
    peak_i = np.argmax(vals)
    peak_val = vals[peak_i]
    if peak_val > 0:
        ax_sub.scatter([decade_labels[peak_i]], [peak_val], color=c, s=30, zorder=5)
        ax_sub.text(peak_i, peak_val + 0.5, f"{peak_val:.1f}%", ha='center', va='bottom', fontsize=7.5, fontweight='bold', color=c)
    
    title_short = row['topic_title']
    if len(title_short) > 22:
        title_short = title_short[:20] + "..."
    ax_sub.set_title(f"T{row['topic_id']}: {title_short}", fontsize=9, pad=4)
    ax_sub.set_ylim(0, max(12.0, peak_val * 1.35))
    ax_sub.tick_params(axis='x', rotation=45, labelsize=7)
    ax_sub.tick_params(axis='y', labelsize=7)
    
    # Only label left and bottom
    if c_idx > 0:
        ax_sub.set_ylabel("")
    else:
        ax_sub.set_ylabel("% Share", fontsize=8)

# Subplot 3 (Bottom Left): Heatmap of Percentages
ax_heat = fig.add_subplot(gs[2, 0])
heat_data = top10_pct[decades].values.astype(float)
y_labels = [f"T{r['topic_id']}: {r['topic_title']}" for _, r in top10_pct.iterrows()]
sns.heatmap(heat_data, ax=ax_heat, cmap="YlGnBu", xticklabels=decade_labels, yticklabels=y_labels,
            cbar_kws={'label': '% Share'}, annot=True, fmt=".1f", annot_kws={'size': 7})
ax_heat.set_title("B. Decadal Prevalence Heatmap (%)", pad=8)
ax_heat.set_xlabel("Decade")
ax_heat.tick_params(axis='x', rotation=45, labelsize=8)
ax_heat.tick_params(axis='y', labelsize=8)

# Subplot 4 (Bottom Right): Continuous Semantic Alignment Trajectories
ax_cont = fig.add_subplot(gs[2, 1])
for i, (_, row) in enumerate(top10_cont.iterrows()):
    vals = row[decades].values.astype(float)
    label = f"T{row['topic_id']}"
    ax_cont.plot(decade_labels, vals, marker='s', linewidth=1.8, markersize=4, label=label, color=colors[i])

ax_cont.set_title("C. Continuous Semantic Intensity (Mean Cosine Score)", pad=8)
ax_cont.set_xlabel("Decade")
ax_cont.set_ylabel("Mean Document-Topic Similarity")
ax_cont.legend(loc="upper left", bbox_to_anchor=(1.01, 1.0), frameon=True, fontsize=8, ncol=2)
ax_cont.tick_params(axis='x', rotation=45, labelsize=8)
ax_cont.grid(True, linestyle="--", alpha=0.6)

fig.suptitle("Evolution of Top 10 English Poetry Topics Over Time (1798–1929)\nCorpus B: 5,000 Stratified Project Gutenberg Poems", fontsize=15, y=1.02)

out_composite_png = os.path.join(FIG_DIR, "top_10_topics_over_time.png")
out_composite_svg = os.path.join(FIG_DIR, "top_10_topics_over_time.svg")
fig.savefig(out_composite_png, dpi=300, bbox_inches="tight")
fig.savefig(out_composite_svg, format="svg", bbox_inches="tight")
plt.close(fig)

print(f"Saved composite plot to {out_composite_png} and {out_composite_svg}")

# Copy to brain artifact directory
shutil.copy(out_composite_png, os.path.join(ARTIFACT_DIR, "top_10_topics_over_time.png"))
shutil.copy(out_composite_svg, os.path.join(ARTIFACT_DIR, "top_10_topics_over_time.svg"))
print(f"Copied plots to {ARTIFACT_DIR}")

# ==============================================================================
# FIGURE 2: Focused Clean Line Plot (Decadal Share)
# ==============================================================================
fig2, ax2 = plt.subplots(figsize=(12, 7), constrained_layout=True)
for i, (_, row) in enumerate(top10_pct.iterrows()):
    vals = row[decades].values.astype(float)
    label = f"T{row['topic_id']}: {row['topic_title']}"
    ax2.plot(decade_labels, vals, marker='o', linewidth=2.5, markersize=6, label=label, color=colors[i])

ax2.set_title("Prevalence Trajectories of the Top 10 Poetry Topics (1798–1929)\nDecadal Share (%) of Stratified 5,000-Poem Sample", fontsize=13, pad=12)
ax2.set_xlabel("Decade", fontsize=11, fontweight='bold')
ax2.set_ylabel("Share of Decade's Poems (%)", fontsize=11, fontweight='bold')
ax2.set_ylim(0, max(top10_pct[decades].values.max() * 1.1, 15))
ax2.legend(loc="upper left", bbox_to_anchor=(1.01, 1.0), frameon=True, fontsize=10, title="Top 10 Discovered Topics", title_fontsize=11)
ax2.grid(True, linestyle="--", alpha=0.5)

out_line_png = os.path.join(FIG_DIR, "top_10_topics_line_plot.png")
fig2.savefig(out_line_png, dpi=300, bbox_inches="tight")
plt.close(fig2)
shutil.copy(out_line_png, os.path.join(ARTIFACT_DIR, "top_10_topics_line_plot.png"))
print(f"Saved focused line plot to {out_line_png}")

print("Plot generation completed successfully!")
