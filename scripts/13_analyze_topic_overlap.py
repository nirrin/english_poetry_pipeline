#!/usr/bin/env python3
"""
Analyze and visualize topic overlap in English Poetry (1798–1929).
Computes:
1. Primary-Secondary document co-occurrence.
2. Continuous semantic score correlation.
3. Polythematicity metrics across the 5,000 poems.
Generates publication-quality heatmaps and data artifacts.
"""

import os
import shutil
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

plt.style.use('seaborn-v0_8-whitegrid')
plt.rcParams['font.family'] = 'DejaVu Sans'

FIG_DIR = "reports/figures"
ARTIFACT_DIR = "/var/home/nir/.gemini/antigravity-cli/brain/ab15629f-467b-4c8c-b393-89079d48c332"
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(ARTIFACT_DIR, exist_ok=True)

# 1. Load data
two = pd.read_csv("data/topics/discovered_top_two_topics.csv")
topics_df = pd.read_csv("data/topics/discovered_60_topics.csv")
scores = pd.read_csv("data/topics/discovered_scores_long.csv")

# Identify top 20 topics
top20 = topics_df.sort_values(by="poem_count", ascending=False).head(20).reset_index(drop=True)
top20_names = top20["topic_title"].tolist()
top20_ids = top20["topic_id"].tolist()

# 2. Compute Co-occurrence Matrix (symmetrical across 5,000 poems)
cooc_matrix = pd.DataFrame(0, index=top20_names, columns=top20_names)
for _, r in two.iterrows():
    p, s = r["primary_topic_name"], r["secondary_topic_name"]
    if p in top20_names and s in top20_names and p != s:
        cooc_matrix.loc[p, s] += 1
        cooc_matrix.loc[s, p] += 1

# 3. Compute Continuous Score Correlation Matrix for Top 20
pivot = scores.pivot(index="canonical_poem_id", columns="topic_name", values="approx_topic_score")
corr_matrix = pivot[top20_names].corr()

# 4. Generate Composite Overlap Figure (2-Panel Heatmap)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(18, 8), constrained_layout=True)

# Panel A: Document Co-occurrence
mask_diag = np.eye(len(top20_names), dtype=bool)
sns.heatmap(cooc_matrix, ax=ax1, cmap="YlOrRd", annot=True, fmt="d", cbar_kws={'label': 'Co-occurring Poems'},
            annot_kws={'size': 7.5}, mask=mask_diag, linewidths=0.5)
ax1.set_title("A. Poem Co-occurrence Frequency (Primary & Secondary Topic Overlap)\nNumber of poems in 5,000-sample assigning both topics", fontsize=11, fontweight="bold", pad=10)
ax1.tick_params(axis='x', rotation=45, labelsize=8.5)
ax1.tick_params(axis='y', rotation=0, labelsize=8.5)

# Panel B: Continuous Semantic Correlation
sns.heatmap(corr_matrix, ax=ax2, cmap="vlag", center=0, vmin=-0.8, vmax=0.8, annot=True, fmt=".2f",
            cbar_kws={'label': 'Pearson Correlation (r)'}, annot_kws={'size': 7}, linewidths=0.5)
ax2.set_title("B. Semantic Affinity Correlation Matrix (r)\nPairwise alignment of continuous document-topic similarity scores", fontsize=11, fontweight="bold", pad=10)
ax2.tick_params(axis='x', rotation=45, labelsize=8.5)
ax2.tick_params(axis='y', rotation=0, labelsize=8.5)

fig.suptitle("Thematic Overlap and Semantic Structure Across the Top 20 English Poetry Topics (1798–1929)", fontsize=13, fontweight="bold", y=1.03)

out_fig = os.path.join(FIG_DIR, "top_20_topic_overlap_heatmap.png")
fig.savefig(out_fig, dpi=300, bbox_inches="tight")
plt.close(fig)

shutil.copy(out_fig, os.path.join(ARTIFACT_DIR, "top_20_topic_overlap_heatmap.png"))
print(f"Saved overlap heatmap to {out_fig} and {ARTIFACT_DIR}")

# 5. Export Pairwise Overlap Summary Table
pairs = []
for i in range(len(top20_names)):
    for j in range(i+1, len(top20_names)):
        t1, t2 = top20_names[i], top20_names[j]
        pairs.append({
            'topic_1': t1,
            'topic_2': t2,
            'cooccurring_poems': cooc_matrix.loc[t1, t2],
            'correlation': round(corr_matrix.loc[t1, t2], 3)
        })

df_overlap = pd.DataFrame(pairs).sort_values(by="cooccurring_poems", ascending=False)
out_csv = "data/trends/topic_pairwise_overlap.csv"
df_overlap.to_csv(out_csv, index=False)
print(f"Saved pairwise overlap data to {out_csv}")
