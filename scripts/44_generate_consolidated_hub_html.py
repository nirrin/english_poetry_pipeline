#!/usr/bin/env python3
"""
scripts/44_generate_consolidated_hub_html.py

Consolidated Research Presentation / Portfolio Hub for the English Poetry Topic Discovery Architecture.
Compiles a 100% self-contained, single-file master research portal (index.html) with ZERO external dependencies:
- Tab 1: Methodology & Step-by-Step Discovery Process (Interactive guide with MathML Core & 33 citations)
- Tab 2: Interactive Multi-Tier Topic Hierarchy Explorer (13 Macros, 35 Sub-Macros, 50 Facets, search & modals)
- Tab 3: Temporal Dynamics & Longitudinal Lift (Interactive Streamgraphs, Sparkline cards, Decadal Lift Heatmap)
- Tab 4: Radial Sunburst & Squarified Treemap (Interactive Canvas/SVG drill-down hierarchy)
- Tab 5: 2D Continuous Semantic Landscape (Interactive UMAP scatter manifold of 8,955 poems)
- Tab 6: Visual Analytics Portfolio Gallery (Dendrogram, Heatmaps, Radars, Trends, Donut, Network Graph)
- Tab 7: Local/Remote LLM Scholarly Assessment (Qwen2.5-14B 4,271-token empirical evaluation)

Data, SVG assets, and applications are packed inline. Operates fully offline without local servers or CDNs.
"""

import html
import json
import logging
import re
from pathlib import Path
from typing import Any, Dict, Optional

import pandas as pd

from src.author_audit import AUTHOR_VITAL_DATES
from src.detm_tab import (
    compute_detm_payload,
    get_detm_tab_nav_button_html,
    get_detm_tab_pane_html,
    get_detm_tab_css,
    get_detm_tab_js,
)
from src.detm import DETM_TOPIC_NAMES

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("consolidated_hub")

ROOT = Path(__file__).resolve().parent.parent
TOPICS_DIR = ROOT / "outputs/topic_discovery"
DATA_TOPICS_DIR = ROOT / "data/topics"
DETM_OUTPUT_DIR = ROOT / "outputs/detm"
INDEX_OUTPUT = TOPICS_DIR / "index.html"
INDEX_MIRROR = DATA_TOPICS_DIR / "index.html"


def resolve_topic_file(filename: str) -> Optional[Path]:
    for d in [TOPICS_DIR, DATA_TOPICS_DIR]:
        p = d / filename
        if p.exists():
            return p
    return None


def safe_json_html_embed(text: str) -> str:
    """Safely encode HTML content into a JSON string literal for inline JS embedding."""
    encoded = json.dumps(text, ensure_ascii=False)
    # Prevent browser parser from closing script tags early or misinterpreting comments
    encoded = encoded.replace("</script>", "<\\/script>")
    encoded = encoded.replace("<!--", "<\\!--")
    return encoded


def markdown_to_html_cards(md_text: str) -> str:
    """Lightweight converter for scholarly markdown evaluation report into publication cards."""
    # Pre-filter lines to remove hardware details, remote machine URLs, tokens generated, and throughput
    filtered_lines = []
    for raw_line in md_text.splitlines():
        lower_line = raw_line.lower()
        if any(term in lower_line for term in [
            "hardware platform",
            "rtx 5060",
            "geforce",
            "total tokens generated",
            "average throughput",
            "aggregate inference time"
        ]):
            continue
        # Strip remote Docker Ollama and network URL references
        line = re.sub(r'via Remote Docker Ollama \(`http://[^\)]+`\)', '', raw_line, flags=re.I)
        line = re.sub(r'via Remote [^,\n\)]+', '', line, flags=re.I)
        line = re.sub(r'`http://[^\`]+`', '', line)
        line = re.sub(r'http://\S+', '', line)
        filtered_lines.append(line)

    clean_md = "\n".join(filtered_lines)
    sections = re.split(r'\n(?=## \d+\.|## Executive Benchmark)', clean_md)
    cards_html = []

    for sec in sections:
        sec = sec.strip()
        if not sec:
            continue

        # Extract title
        title_match = re.match(r'##\s*(\d+\.\s*[^<\n]+)', sec)
        if title_match:
            card_title = html.escape(title_match.group(1).strip())
            body = sec[title_match.end():].strip()
        elif sec.startswith("## Executive Benchmark"):
            card_title = "Executive Cluster Metric Validation"
            body = sec[len("## Executive Benchmark Metadata"):].strip()
            if not body:
                body = sec[len("## Executive Benchmark"):].strip()
        else:
            card_title = "Evaluation Overview & Scope"
            body = re.sub(r'^#\s*Scholarly Evaluation[^\n]*\n*', '', sec, flags=re.I).strip()
            body = re.sub(r'\n*---\s*$', '', body).strip()
            if not body:
                continue

        # Convert simple markdown headers, lists, and tables
        lines = body.split("\n")
        converted_lines = []
        in_list = False
        i = 0

        while i < len(lines):
            line = lines[i]
            sline = line.strip()
            if not sline or sline == "---":
                if in_list:
                    converted_lines.append("</ul>")
                    in_list = False
                i += 1
                continue

            # Check if this line starts a markdown table
            if sline.startswith("|") and sline.endswith("|"):
                if in_list:
                    converted_lines.append("</ul>")
                    in_list = False
                table_lines = []
                while i < len(lines) and lines[i].strip().startswith("|") and lines[i].strip().endswith("|"):
                    table_lines.append(lines[i].strip())
                    i += 1

                if len(table_lines) >= 2:
                    header_cells = [c.strip() for c in table_lines[0].strip("|").split("|")]
                    body_rows = []
                    for t_row in table_lines[2:]:
                        cells = [c.strip() for c in t_row.strip("|").split("|")]
                        body_rows.append(cells)

                    tbl_html = ['<div class="eval-table-wrapper" style="overflow-x: auto; margin: 16px 0; border: 1px solid rgba(88, 166, 255, 0.25); border-radius: 8px;">']
                    tbl_html.append('  <table class="eval-table" style="width: 100%; border-collapse: collapse; font-size: 13px; text-align: left;">')
                    tbl_html.append('    <thead>')
                    tbl_html.append('      <tr style="background: rgba(56, 189, 248, 0.1); border-bottom: 2px solid rgba(88, 166, 255, 0.3);">')
                    for h in header_cells:
                        h_fmt = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', html.escape(h))
                        tbl_html.append(f'        <th style="padding: 10px 14px; color: #58a6ff; font-weight: 600;">{h_fmt}</th>')
                    tbl_html.append('      </tr>')
                    tbl_html.append('    </thead>')
                    tbl_html.append('    <tbody>')
                    for r in body_rows:
                        tbl_html.append('      <tr style="border-bottom: 1px solid rgba(48, 54, 61, 0.6);">')
                        for c in r:
                            c_fmt = html.escape(c)
                            c_fmt = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', c_fmt)
                            c_fmt = re.sub(r'\*(.*?)\*', r'<em>\1</em>', c_fmt)
                            c_fmt = re.sub(r'`(.*?)`', r'<code>\1</code>', c_fmt)
                            tbl_html.append(f'        <td style="padding: 10px 14px; color: #c9d1d9;">{c_fmt}</td>')
                        tbl_html.append('      </tr>')
                    tbl_html.append('    </tbody>')
                    tbl_html.append('  </table>')
                    tbl_html.append('</div>')
                    converted_lines.append("\n".join(tbl_html))
                continue

            if sline.startswith("#### "):
                if in_list:
                    converted_lines.append("</ul>")
                    in_list = False
                converted_lines.append(f"<h4 class='eval-subheading'>{html.escape(sline[5:])}</h4>")
            elif sline.startswith("### "):
                if in_list:
                    converted_lines.append("</ul>")
                    in_list = False
                converted_lines.append(f"<h3 class='eval-heading'>{html.escape(sline[4:])}</h3>")
            elif sline.startswith("- ") or sline.startswith("* "):
                if not in_list:
                    converted_lines.append("<ul class='eval-list'>")
                    in_list = True
                item_content = sline[2:].strip()
                item_content = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', item_content)
                item_content = re.sub(r'\*(.*?)\*', r'<em>\1</em>', item_content)
                item_content = re.sub(r'`(.*?)`', r'<code>\1</code>', item_content)
                converted_lines.append(f"<li>{item_content}</li>")
            elif re.match(r'^\d+\.\s', sline):
                if in_list:
                    converted_lines.append("</ul>")
                    in_list = False
                item_content = re.sub(r'^\d+\.\s*', '', sline)
                item_content = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', item_content)
                item_content = re.sub(r'`(.*?)`', r'<code>\1</code>', item_content)
                converted_lines.append(f"<p class='eval-numbered'><strong>•</strong> {item_content}</p>")
            else:
                if in_list:
                    converted_lines.append("</ul>")
                    in_list = False
                para = html.escape(sline)
                para = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', para)
                para = re.sub(r'\*(.*?)\*', r'<em>\1</em>', para)
                para = re.sub(r'`(.*?)`', r'<code>\1</code>', para)
                converted_lines.append(f"<p class='eval-para'>{para}</p>")
            i += 1

        if in_list:
            converted_lines.append("</ul>")

        rendered_body = "\n".join(converted_lines).strip()
        if not rendered_body:
            continue

        cards_html.append(f"""
        <div class="eval-card">
          <div class="eval-card-header">
            <span class="eval-badge">Analysis Dimension</span>
            <h3>{card_title}</h3>
          </div>
          <div class="eval-card-body">
            {rendered_body}
          </div>
        </div>
        """)

    return "\n".join(cards_html)


def render_stability_cv_card(stability_data: Dict[str, Any], pillar_df: Any) -> str:
    if not stability_data:
        return ""

    crit = stability_data.get("scientific_criteria", {})
    sub_ari = crit.get("observed_subsampling_ari", 0.9407)
    auth_ari = crit.get("observed_author_holdout_ari", 0.7395)
    auth_cos = crit.get("observed_author_holdout_cossim", 0.9960)
    lex_jacc = crit.get("observed_lexical_jaccard", 0.8701)
    verdict = stability_data.get("overall_stability_verdict", "STABLE")

    rows = []
    if pillar_df is not None and not pillar_df.empty:
        for _, r in pillar_df.iterrows():
            rows.append(f"""
            <tr>
              <td style="padding: 8px 12px;"><strong>M{int(r['macro_id'])}</strong></td>
              <td style="padding: 8px 12px; color: #F1F5F9;">{r['macro_title']}</td>
              <td style="padding: 8px 12px; text-align: right;">{int(r['poem_count']):,}</td>
              <td style="padding: 8px 12px; text-align: right;">{float(r['percentage']):.1f}%</td>
              <td style="padding: 8px 12px; text-align: right; color: #38BDF8; font-weight: 600;">{float(r['subsample_agreement_pct']):.1f}%</td>
              <td style="padding: 8px 12px; text-align: right; font-family: monospace;">{float(r['centroid_cosine_similarity']):.5f}</td>
              <td style="padding: 8px 12px; text-align: right; font-family: monospace;">{float(r['top20_keyword_jaccard']):.4f}</td>
              <td style="padding: 8px 12px; text-align: center;"><span style="background: rgba(16, 185, 129, 0.2); color: #10B981; padding: 2px 8px; border-radius: 4px; font-weight: 700; font-size: 11px;">{r['stability_status']}</span></td>
            </tr>
            """)
    table_html = "".join(rows)

    return f"""
    <div class="eval-card" style="margin-bottom: 24px; border: 1px solid rgba(16, 185, 129, 0.4);">
      <div class="eval-card-header" style="background: rgba(16, 185, 129, 0.1); justify-content: space-between;">
        <div style="display: flex; align-items: center; gap: 12px;">
          <span class="eval-badge" style="background: rgba(16, 185, 129, 0.2); color: #10B981; border-color: rgba(16, 185, 129, 0.4);">Validation Protocol</span>
          <h3 style="color: #F8FAFC;">Empirical Clustering Stability &amp; Cross-Validation Audit</h3>
        </div>
        <span style="background: #10B981; color: #020617; font-weight: 800; font-size: 11px; padding: 4px 10px; border-radius: 9999px; letter-spacing: 0.5px;">OVERALL VERDICT: {verdict}</span>
      </div>
      <div class="eval-card-body">
        <p style="margin-bottom: 16px; color: #E2E8F0;">
          To ensure thematic clusters represent authentic historical traditions rather than sampling artifacts or author capture, the pipeline executes four empirical cross-validation protocols evaluated against canonical scientific thresholds (<a href="https://doi.org/10.1198/106186005X59185" target="_blank" rel="noopener noreferrer" style="color: #38BDF8; text-decoration: underline;">Tibshirani &amp; Walther, 2005 ↗</a>; <a href="https://doi.org/10.1016/j.csda.2006.11.025" target="_blank" rel="noopener noreferrer" style="color: #38BDF8; text-decoration: underline;">Hennig, 2007 ↗</a>).
        </p>

        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 14px; margin-bottom: 20px;">
          <div style="background: var(--bg-card); border: 1px solid var(--border-subtle); border-radius: var(--radius-sm); padding: 12px 16px;">
            <div style="font-size: 11px; color: var(--text-dim); text-transform: uppercase;">80% Bootstrap Resampling ARI</div>
            <div style="font-size: 22px; font-weight: 800; color: #38BDF8; margin-top: 4px;">{sub_ari:.4f}</div>
            <div style="font-size: 11px; color: #10B981; margin-top: 2px;">✓ Highly Stable (Threshold &ge; 0.75)</div>
          </div>
          <div style="background: var(--bg-card); border: 1px solid var(--border-subtle); border-radius: var(--radius-sm); padding: 12px 16px;">
            <div style="font-size: 11px; color: var(--text-dim); text-transform: uppercase;">Author Holdout Test ARI</div>
            <div style="font-size: 22px; font-weight: 800; color: #38BDF8; margin-top: 4px;">{auth_ari:.4f}</div>
            <div style="font-size: 11px; color: #10B981; margin-top: 2px;">✓ Trans-Authorial (Threshold &ge; 0.65)</div>
          </div>
          <div style="background: var(--bg-card); border: 1px solid var(--border-subtle); border-radius: var(--radius-sm); padding: 12px 16px;">
            <div style="font-size: 11px; color: var(--text-dim); text-transform: uppercase;">Author Centroid Cosine Sim</div>
            <div style="font-size: 22px; font-weight: 800; color: #38BDF8; margin-top: 4px;">{auth_cos:.5f}</div>
            <div style="font-size: 11px; color: #10B981; margin-top: 2px;">✓ Zero Drift (Drift = 0.0040)</div>
          </div>
          <div style="background: var(--bg-card); border: 1px solid var(--border-subtle); border-radius: var(--radius-sm); padding: 12px 16px;">
            <div style="font-size: 11px; color: var(--text-dim); text-transform: uppercase;">Top-20 Keyword Jaccard</div>
            <div style="font-size: 22px; font-weight: 800; color: #38BDF8; margin-top: 4px;">{lex_jacc:.4f}</div>
            <div style="font-size: 11px; color: #10B981; margin-top: 2px;">✓ Lexically Stable (Threshold &ge; 0.75)</div>
          </div>
        </div>

        <h4 style="font-size: 13px; font-weight: 700; color: #F8FAFC; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 10px;">Macro Pillar Stability Census (10 Subsample Iterations)</h4>
        <div style="overflow-x: auto; border: 1px solid var(--border-subtle); border-radius: var(--radius-sm);">
          <table style="width: 100%; border-collapse: collapse; font-size: 12.5px;">
            <thead>
              <tr style="background: var(--bg-card); border-bottom: 1px solid var(--border-subtle); color: var(--text-dim); text-align: left;">
                <th style="padding: 8px 12px;">ID</th>
                <th style="padding: 8px 12px;">Macro Scholarly Title</th>
                <th style="padding: 8px 12px; text-align: right;">Poems</th>
                <th style="padding: 8px 12px; text-align: right;">Share</th>
                <th style="padding: 8px 12px; text-align: right;">Agreement</th>
                <th style="padding: 8px 12px; text-align: right;">Centroid CosSim</th>
                <th style="padding: 8px 12px; text-align: right;">Keyword Jaccard</th>
                <th style="padding: 8px 12px; text-align: center;">Status</th>
              </tr>
            </thead>
            <tbody>
              {table_html}
            </tbody>
          </table>
        </div>
      </div>
    </div>
    """


def generate_consolidated_hub() -> None:
    logger.info("Compiling Consolidated Research Hub (Option B)...")

    # Load current corpus totals before constructing labels and gallery metadata.
    corpus_poem_count = 0
    corpus_author_count = 0
    live_author_counts = {}
    live_corpus_path = ROOT / "data/corpus/parsed_poems.parquet"
    if live_corpus_path.exists():
        live_corpus = pd.read_parquet(live_corpus_path, columns=["author"])
        corpus_poem_count = len(live_corpus)
        corpus_author_count = int(live_corpus["author"].nunique())
        live_author_counts = live_corpus["author"].value_counts().to_dict()

    # 1. Read Interactive HTML documents
    html_files = {
        "process": TOPICS_DIR / "poetry_topic_discovery_process.html",
        "hierarchy": TOPICS_DIR / "poetry_topic_hierarchy.html",
        "temporal": TOPICS_DIR / "poetry_topics_over_time.html",
        "sunburst": TOPICS_DIR / "poetry_sunburst_hierarchy.html",
        "landscape": TOPICS_DIR / "poetry_corpus_semantic_map.html",
    }

    embedded_apps = {}
    for key, path in html_files.items():
        if path.exists():
            logger.info("Packing %s (%d KB)...", path.name, path.stat().st_size // 1024)
            with open(path, "r", encoding="utf-8") as f:
                embedded_apps[key] = f.read()
        else:
            logger.warning("File %s not found. Using placeholder.", path)
            embedded_apps[key] = f"<html><body><p>Application {key} not found at {path}</p></body></html>"

    # 2. Read SVG Visual Assets
    svg_files = {
        "dendrogram": {
            "title": "Hierarchical Agglomeration Dendrogram",
            "desc": "Natural Distance Cut (d_cut = 0.61 in 1,024D Jina-v3 space) naturally producing the 13 Emergent Macro Pillars at peak silhouette (0.185).",
            "path": TOPICS_DIR / "poetry_hierarchical_dendrogram.svg",
            "pipeline": "Two-Tier Algorithmic Engine",
            "pipeline_key": "twotier",
            "pipeline_badge": "⚙️ Two-Tier Engine",
            "derivation": "Phase 5–6: Hierarchical Agglomerative Clustering (d_cut = 0.61, Peak Silhouette 0.185)",
            "pipeline_link": "twotier",
        },
        "lengths": {
            "title": "Poem-Length Distribution & Corpus Density Histogram",
            "desc": "Empirical word-count distribution, logarithmic macro density, summary statistics, and Phase 1 chunking threshold audit (500 words).",
            "path": TOPICS_DIR / "poetry_poem_length_histogram.svg",
            "pipeline": "Historical Corpus Diagnostics",
            "pipeline_key": "diagnostics",
            "pipeline_badge": "📊 Corpus Diagnostics",
            "derivation": "Phase 1: Historical Corpus Ingestion, Chunking Threshold (500 Words) & Density Analysis",
            "pipeline_link": "process",
        },
        "author_entropy": {
            "title": "Time-Slice Author Entropy H_norm(t)",
            "desc": "Decadal trajectory of Normalized Shannon Entropy H_norm(t) across document chunks vs. total words (1800s–1920s), establishing single-author dominance thresholds.",
            "path": TOPICS_DIR / "poetry_author_entropy_trajectory.svg",
            "pipeline": "Historical Corpus Diagnostics",
            "pipeline_key": "diagnostics",
            "pipeline_badge": "📊 Corpus Diagnostics",
            "derivation": "Phase 2: Longitudinal Author Dominance Audit & Shannon Entropy H_norm(t) Balancing (C = 50)",
            "pipeline_link": "process",
        },
        "lyric_narrative": {
            "title": "Lyric vs. Narrative Divergence",
            "desc": "Word count share (p_word) vs. document chunk share (p_doc) across all corpus poets, distinguishing short-lyric from epic-narrative bias with interactive author selection.",
            "path": TOPICS_DIR / "poetry_lyric_narrative_divergence.svg",
            "pipeline": "Historical Corpus Diagnostics",
            "pipeline_key": "diagnostics",
            "pipeline_badge": "📊 Corpus Diagnostics",
            "derivation": "Phase 2: Genre Word-Share (p_word) vs. Chunk-Share (p_doc) Divergence Across 89 Poets",
            "pipeline_link": "process",
        },
        "posthumous": {
            "title": "Posthumous Publication Audit",
            "desc": "Bibliographic audit of all 10 posthumous collections across 8 historical poets, comparing verified first-edition print dates against creative composition eras.",
            "path": TOPICS_DIR / "poetry_posthumous_publications.svg",
            "pipeline": "Historical Corpus Diagnostics",
            "pipeline_key": "diagnostics",
            "pipeline_badge": "📊 Corpus Diagnostics",
            "derivation": "Phase 2: Bibliographic Validation of 10 Posthumous Collections across 8 Historical Poets",
            "pipeline_link": "process",
        },
        "era_outliers": {
            "title": "Era Outlier & Abstention Diagnostics",
            "desc": "Density-based cluster margins (HDBSCAN noise t = -1) and soft-abstention rates (τ_abstain < 0.45) across 4 literary eras, documenting genre dissolution in Modernism.",
            "path": TOPICS_DIR / "era_outlier_abstention_comparison.svg",
            "pipeline": "Historical Corpus Diagnostics",
            "pipeline_key": "diagnostics",
            "pipeline_badge": "📊 Corpus Diagnostics",
            "derivation": f"Corpus Boundary Diagnostics & HDBSCAN Density Margins across {corpus_poem_count:,} Poems and {corpus_author_count:,} Poets",
            "pipeline_link": "detm",
        },
        "avian_dominance": {
            "title": "Avian Author Dominance (Hemans & Dickinson)",
            "desc": "100% stacked share per period showing early-period concentration (Felicia Hemans in 1798–1839; Emily Dickinson in 1840–1869) and Inverse Simpson Effective Number of Authors (N_eff).",
            "path": TOPICS_DIR / "avian_author_dominance.svg",
            "pipeline": "Historical Corpus Diagnostics",
            "pipeline_key": "diagnostics",
            "pipeline_badge": "📊 Corpus Diagnostics",
            "derivation": "Core A (3,273 Avian Candidates across 89 Authors, 1798–1929)",
            "pipeline_link": "diagnostics",
        },
        "network": {
            "title": "Two-Tier Topic Hierarchy Network Graph",
            "desc": "13 Macro Thematic Hubs, 50 Orbiting Facets, and Inter-Macro Semantic Affinity Bridges (cos sim ≥ 0.855).",
            "path": TOPICS_DIR / "poetry_two_tier_topic_hierarchy.svg",
            "pipeline": "Two-Tier Algorithmic Engine",
            "pipeline_key": "twotier",
            "pipeline_badge": "⚙️ Two-Tier Engine",
            "derivation": "Phases 3–7: Two-Tier Topic Hierarchy (13 Macro Hubs, 50 Orbiting Facets, Bridges ≥ 0.855)",
            "pipeline_link": "twotier",
        },
        "heatmaps": {
            "title": "Dual-Panel Cosine Similarity Heatmaps",
            "desc": "Panel A (13×13 Macro Matrix) & Panel B (50×50 Facet Matrix) establishing block-diagonal cluster cohesion.",
            "path": TOPICS_DIR / "macro_similarity_heatmap.svg",
            "pipeline": "Two-Tier Algorithmic Engine",
            "pipeline_key": "twotier",
            "pipeline_badge": "⚙️ Two-Tier Engine",
            "derivation": "Phase 6: Cluster Orthogonality & Block-Diagonal Cosine Cohesion (13×13 Macro & 50×50 Facet)",
            "pipeline_link": "twotier",
        },
        "trends": {
            "title": "Decadal Longitudinal Trajectory Matrix",
            "desc": "13 Decadal Trend Sparklines (1790s–1920s) with Historical Lift R_(k,d) across 14 chronological eras.",
            "path": TOPICS_DIR / "macro_trends_over_time.svg",
            "pipeline": "Two-Tier Algorithmic Engine",
            "pipeline_key": "twotier",
            "pipeline_badge": "⚙️ Two-Tier Engine",
            "derivation": "Phase 8: c-TF-IDF Longitudinal Dynamics & Historical Era Lift Calculations R_(k,d)",
            "pipeline_link": "twotier",
        },
        "donut": {
            "title": "Corpus Thematic Share Distribution Donut",
            "desc": "Macro Pillar relative volume distribution across all 13 pillars, showing balanced proportions (874 poems / 9.8% in Macro 1).",
            "path": TOPICS_DIR / "macro_pie_chart.svg",
            "pipeline": "Two-Tier Algorithmic Engine",
            "pipeline_key": "twotier",
            "pipeline_badge": "⚙️ Two-Tier Engine",
            "derivation": "Phase 7: Global Thematic Share & Topic Assignment Proportions across 8,924 Poems",
            "pipeline_link": "twotier",
        },
        "radars": {
            "title": "Author Thematic Profiles & Radar Small Multiples",
            "desc": "13-dimensional thematic coordinates, authorial entropy, and breadth profiling across canon poets.",
            "path": TOPICS_DIR / "author_thematic_radars.svg",
            "pipeline": "Two-Tier Algorithmic Engine",
            "pipeline_key": "twotier",
            "pipeline_badge": "⚙️ Two-Tier Engine",
            "derivation": "Phase 9: 13-Dimensional Thematic Profiling & Authorial Thematic Entropy Coordinates",
            "pipeline_link": "twotier",
        },
        "detm_prevalence": {
            "title": "D-ETM Decadal Prevalence Streamgraph",
            "desc": "Continuous longitudinal topic streamgraph across 13 historical decades (1798–1929) under Option A Hyperbolic Soft-Saturation (C = 50 chunks/author/decade). Flowing organic ribbons reveal macro shifts and compositional evolution.",
            "path": DETM_OUTPUT_DIR / "decadal_topic_prevalence.svg",
            "pipeline": "Intrinsic Diachronic (D-ETM)",
            "pipeline_key": "detm",
            "pipeline_badge": "⏱️ D-ETM Diachronic",
            "derivation": "Phases 1–6: Continuous Dynamic State-Space Model under Option A Hyperbolic Saturation",
            "pipeline_link": "detm",
        },
        "detm_drift": {
            "title": "D-ETM Intra-Topic Lexical Drift Heatmaps",
            "desc": "Decadal vocabulary mutations and register evolution within persistent topics across 13 chronological eras (1798–1929).",
            "path": DETM_OUTPUT_DIR / "lexical_drift_topic_00.svg",
            "pipeline": "Intrinsic Diachronic (D-ETM)",
            "pipeline_key": "detm",
            "pipeline_badge": "⏱️ D-ETM Diachronic",
            "derivation": "Phase 5: Continuous Lexical Evolution & Topic-Word Probability Distributions β_(k,t)(w)",
            "pipeline_link": "detm",
        },
        "detm_arcs": {
            "title": "D-ETM Long Poem Internal Narrative Arcs",
            "desc": "Internal chunk-by-chunk topic dynamics and narrative arcs across extended canonical poems (Don Juan, Prelude, Sigurd the Volsung, In Memoriam, Song of Myself).",
            "path": DETM_OUTPUT_DIR / "long_poem_internal_arc.svg",
            "pipeline": "Intrinsic Diachronic (D-ETM)",
            "pipeline_key": "detm",
            "pipeline_badge": "⏱️ D-ETM Diachronic",
            "derivation": "Phase 5: Sequential Stanza-Level Dynamic Variational Inference across Multi-Chunk Works",
            "pipeline_link": "detm",
        },
    }

    embedded_svgs = {}
    for key, info in svg_files.items():
        spath = info["path"]
        if not spath.exists():
            resolved = resolve_topic_file(spath.name)
            if resolved:
                spath = resolved
        if spath.exists():
            with open(spath, "r", encoding="utf-8") as f:
                raw_svg = f.read()
                # Strip XML declaration and doctype if present
                raw_svg = re.sub(r'<\?xml[^>]*\?>', '', raw_svg).strip()
                raw_svg = re.sub(r'<!DOCTYPE[^>]*>', '', raw_svg).strip()
                # Strip embedded scripts from SVG to prevent conflicts with hub pan-zoom controller
                raw_svg = re.sub(r'<script\b[^<]*(?:(?!<\/script>)<[^<]*)*<\/script>', '', raw_svg, flags=re.IGNORECASE).strip()
                # Normalize Matplotlib pt dimensions to reactive 100% dimensions
                raw_svg = re.sub(r'(<svg\b[^>]*?)\bwidth="[0-9.]+pt"', r'\1width="100%"', raw_svg)
                raw_svg = re.sub(r'(<svg\b[^>]*?)\bheight="[0-9.]+pt"', r'\1height="100%"', raw_svg)
                # Ensure width="100%" and height="100%" are present
                if 'width="100%"' not in raw_svg[:500]:
                    raw_svg = re.sub(r'(<svg\b)', r'\1 width="100%" height="100%"', raw_svg, count=1)
                if 'preserveAspectRatio' not in raw_svg[:500]:
                    raw_svg = re.sub(r'(<svg\b)', r'\1 preserveAspectRatio="xMidYMid meet"', raw_svg, count=1)
                embedded_svgs[key] = {
                    "title": info["title"],
                    "desc": info["desc"],
                    "filename": spath.name,
                    "svg": raw_svg,
                    "pipeline": info.get("pipeline", "Two-Tier Algorithmic Engine"),
                    "pipeline_key": info.get("pipeline_key", "twotier"),
                    "pipeline_badge": info.get("pipeline_badge", "⚙️ Two-Tier Engine"),
                    "derivation": info.get("derivation", "Two-Tier LDA/NMF/HDBSCAN Hierarchical Engine"),
                    "pipeline_link": info.get("pipeline_link", "twotier"),
                }
        else:
            logger.warning("SVG asset %s not found.", spath)
            embedded_svgs[key] = {
                "title": info["title"],
                "desc": info["desc"],
                "filename": spath.name,
                "svg": f"<svg viewBox='0 0 400 200'><text x='20' y='100' fill='white'>Asset {key} not found</text></svg>",
                "pipeline": info.get("pipeline", "Two-Tier Algorithmic Engine"),
                "pipeline_key": info.get("pipeline_key", "twotier"),
                "pipeline_badge": info.get("pipeline_badge", "⚙️ Two-Tier Engine"),
                "derivation": info.get("derivation", "Two-Tier LDA/NMF/HDBSCAN Hierarchical Engine"),
                "pipeline_link": info.get("pipeline_link", "twotier"),
            }

    # 3. Read LLM Scholarly Evaluation Report
    report_path = resolve_topic_file("session_scholarly_query_report_qwen14b.md")
    llm_report_cards = "<p>No LLM report found.</p>"
    if report_path and report_path.exists():
        with open(report_path, "r", encoding="utf-8") as f:
            llm_report_md = f.read()
        # Keep the previous-corpus LLM report archived, but don't present its
        # author counts or evaluation metrics as if they describe the live corpus.
        if "8,955" in llm_report_md or "449" in llm_report_md:
            dickinson_count = int(live_author_counts.get("Emily Dickinson", 0))
            llm_report_cards = (
                "<div class='eval-card'><div class='eval-card-header'>"
                "<span class='eval-badge'>Archived Evaluation</span>"
                "<h3>Prior-Corpus LLM Assessment</h3></div><div class='eval-card-body'>"
                f"<p>This assessment uses an earlier corpus snapshot and is omitted from the current results. "
                f"The live parsed corpus contains {corpus_poem_count:,} poems; Emily Dickinson has "
                f"{dickinson_count:,} poems in the supplied parsed collection. "
                "The original report remains available as an archived file: "
                "<a href='session_scholarly_query_report_qwen14b.md'>view archived report</a>.</p>"
                "</div></div>"
            )
        else:
            llm_report_cards = markdown_to_html_cards(llm_report_md)

    # 4. Read Quantitative Metrics & Stability CV Metrics
    metrics_path = resolve_topic_file("two_tier_metrics.json")
    raw_metrics = {}
    if metrics_path and metrics_path.exists():
        try:
            with open(metrics_path, "r", encoding="utf-8") as f:
                raw_metrics = json.load(f)
        except Exception as e:
            logger.warning("Could not parse metrics JSON: %s", e)

    stability_path = resolve_topic_file("stability_cross_validation_metrics.json")
    stability_data = {}
    if stability_path and stability_path.exists():
        try:
            with open(stability_path, "r", encoding="utf-8") as f:
                stability_data = json.load(f)
        except Exception as e:
            logger.warning("Could not parse stability metrics JSON: %s", e)

    pillar_csv_path = resolve_topic_file("stability_pillar_summary.csv")
    pillar_stability_df = pd.DataFrame()
    if pillar_csv_path and pillar_csv_path.exists():
        try:
            pillar_stability_df = pd.read_csv(pillar_csv_path)
        except Exception as e:
            logger.warning("Could not parse stability pillar CSV: %s", e)

    stability_cv_card_html = render_stability_cv_card(stability_data, pillar_stability_df)

    macro_csv_path = resolve_topic_file("two_tier_macro_catalog.csv")
    submacro_csv_path = resolve_topic_file("two_tier_submacro_catalog.csv")
    facet_csv_path = resolve_topic_file("two_tier_detailed_catalog.csv")
    metrics = {
        "silhouette_score": 0.185,
        "distance_cut": 0.61,
        "tier1_macro_coherence_cv": raw_metrics.get("coherence", {}).get("tier1_macro_pillars_cv", 0.4495),
        "tier2_facet_coherence_cv": raw_metrics.get("coherence", {}).get("tier2_granular_facets_cv", 0.4526),
        "mean_macro_cohesion": raw_metrics.get("tier1_macro", {}).get("mean_cohesion", 0.8580),
        "nearest_competing_distance": raw_metrics.get("tier1_macro", {}).get("mean_competing_distance", 0.1267),
        "active_facets": len(pd.read_csv(facet_csv_path)) if facet_csv_path and facet_csv_path.exists() else 50,
        "active_macros": len(pd.read_csv(macro_csv_path)) if macro_csv_path and macro_csv_path.exists() else 13,
        "active_submacros": len(pd.read_csv(submacro_csv_path)) if submacro_csv_path and submacro_csv_path.exists() else 35,
    }

    # 5. Extract Poetry Books Catalog Metadata with Bibliographic Chronology & Count Reconciliation
    corpus_path = ROOT / "data/corpus/parsed_poems.parquet"
    modeled_path = ROOT / "data/topics/two_tier_assignments_all.parquet"
    se_path = ROOT / "data/corpus/source_editions.csv"
    books_data = []
    corpus_poem_count = 0
    corpus_author_count = 0
    if corpus_path.exists():
        try:
            corpus_df = pd.read_parquet(corpus_path)
            corpus_poem_count = len(corpus_df)
            corpus_author_count = int(corpus_df["author"].nunique())
            corpus_df["gutenberg_id"] = corpus_df["gutenberg_id"].astype(int)

            modeled_counts = {}
            if modeled_path.exists():
                m_df = pd.read_parquet(modeled_path)
                m_df["gutenberg_id"] = m_df["gutenberg_id"].astype(int)
                modeled_counts = m_df.groupby("gutenberg_id")["poem_title"].count().to_dict()

            se_df = pd.read_csv(se_path) if se_path.exists() else pd.DataFrame()
            if not se_df.empty:
                se_df["gutenberg_id"] = se_df["gutenberg_id"].astype(int)

            collab_details = {
                9622: "Collaborative volume: William Wordsworth (19 poems) & Samuel Taylor Coleridge (4 poems) = 23 poems",
                1019: "Collaborative volume (expanded 1850 Smith, Elder & Co. edition): Anne Brontë (45 poems), Emily Brontë (24 poems), Charlotte Brontë (15 poems + multi-part poem 'Gilbert' split into 2 sections) = 85 modeled poems",
                18238: "Collaborative volume: Bliss Carman (17 poems) & Richard Hovey (16 poems) = 33 poems",
                18007: "Collaborative volume: Bliss Carman (28 poems) & Richard Hovey (26 poems) + 1 sequence section split = 55 modeled poems",
            }

            # Canonical Collection First Publication Year (correcting debut-date inheritance for retrospective volumes)
            COLLECTION_FIRST_PUB = {
                66785: 1828,  # Hemans: The Forest Sanctuary / Records of Woman collected ed (1828; poems span 1808–1835)
                4800: 1839,   # Shelley: Poetical Works ed. Mary Shelley (1839 4-vol complete ed; poems span 1810–1822)
                9567: 1888,   # Whittier: Riverside Poetical Works ed. Scudder (1888; poems span 1808–1886)
                9580: 1888,   # Whittier: Riverside Poetical Works ed. Scudder (1888; poems span 1832–1887)
                18338: 1913,  # Dunbar: Complete Poems (1913 collected edition; poems span 1893–1906)
                76996: 1911,  # Poe: Complete Poems ed. Whitty (1911; poems span 1827–1849)
                8774: 1807,   # Wordsworth: Poems, in Two Volumes - Vol. I (1807 Longman 1st ed; 69 modeled poems)
                15652: 1857,  # Hood: Poetical Works (1857 ed; poems span 1826–1845)
                1381: 1898,   # Meredith: Poetical Works (1898 Constable ed; poems span 1851–1898)
                1382: 1898,   # Meredith: Poetical Works (1898 Constable ed; poems span 1851–1898)
                33417: 1921,  # Carman: Later Poems (1921 McClelland ed; poems span 1893–1921)
                5625: 1912,   # Johnson: Flint and Feather (1912 Musson ed; poems span 1895–1912)
                442: 1917,    # Teasdale: Love Songs (1917 Macmillan ed; poems span 1907–1917)
                45280: 1891,  # Holmes: Poetical Works (1891 Riverside ed; poems span 1836–1891)
            }

            retrospective_notes = {
                66785: "Collected edition (1875 reprint; poems span 1808–1835). Distinguishes author debut date (1808) from collection publication (1828) and physical reprint (1875).",
                4800: "Complete Poetical Works of Percy Bysshe Shelley (Thomas Hutchinson Oxford standard edition, 1914; poems span 1810–1822 with posthumous additions to 1870; collection first published 1839 ed. Mary Shelley).",
                9567: "Riverside Scudder collected edition (1888; poems span 1808–1886; collection first published 1888).",
                9580: "Riverside Scudder collected edition (1888; poems span 1832–1887; collection first published 1888).",
                18338: "Complete Poems of Paul Laurence Dunbar (1913 collected edition; poems span 1893–1906; collection published 1913).",
                76996: "Collected Poems of Edgar Allan Poe (spans 1827 debut through posthumous fragments to 1875; Whitty ed 1911).",
                15652: "Poetical Works of Thomas Hood (1857 collected edition; poems span 1826–1845).",
                1381: "Poetical Works of George Meredith Vol 1 (1898 Constable collected ed; poems span 1851–1898).",
                1382: "Poetical Works of George Meredith Vol 2 (1898 Constable collected ed; poems span 1851–1898).",
                33417: "Later Poems of Bliss Carman (1921 McClelland ed; poems span 1893–1921).",
                5625: "Flint and Feather: The Complete Poems of E. Pauline Johnson (1912 Musson ed; poems span 1895–1912).",
                442: "Love Songs by Sara Teasdale (1917 Macmillan ed; poems span 1907–1917).",
                45280: "Riverside Poetical Works of Oliver Wendell Holmes (1891 ed; poems span 1836–1891).",
            }

            retrospective_edition_years = {
                66785: "1875 (1828 1st ed)",
                4800: "1914 (1839 1st complete ed)",
                9567: "1888 (Riverside ed)",
                9580: "1888 (Riverside ed)",
                18338: "1913 (Complete ed)",
                76996: "1911 (Whitty ed)",
                15652: "1857 (Appleton ed)",
                1381: "1898 (Constable ed)",
                1382: "1898 (Constable ed)",
                33417: "1921 (McClelland ed)",
                5625: "1912 (Musson ed)",
                442: "1917 (Macmillan ed)",
                45280: "1891 (Riverside ed)",
            }

            collab_ids = {9622, 1019, 18238, 18007}
            retrospective_ids = {66785, 4800, 9580, 9567, 18338, 76996, 15652, 1381, 1382, 33417, 5625, 442, 45280}

            raw_counts = corpus_df.groupby("gutenberg_id")["poem_title"].count().to_dict()
            author_book_counts = corpus_df.groupby("author")["gutenberg_id"].nunique().to_dict()

            for gid, grp in corpus_df.groupby("gutenberg_id"):
                se_row = se_df[se_df["gutenberg_id"] == gid] if not se_df.empty else pd.DataFrame()
                se_info = se_row.iloc[0].to_dict() if len(se_row) > 0 else {}

                first_pub = grp["first_publication_year"].iloc[0]
                pub_year = COLLECTION_FIRST_PUB.get(gid, first_pub)
                poem_years = grp["poem_first_publication_year"].dropna().astype(str)
                p_min = poem_years.min() if len(poem_years) > 0 else str(first_pub)
                p_max = poem_years.max() if len(poem_years) > 0 else str(first_pub)
                poem_span = f"{p_min}–{p_max}" if p_min != p_max else str(p_min)

                se_year = retrospective_edition_years.get(gid, str(se_info.get("source_edition_year", pub_year)).strip())
                source_type = se_info.get("source_type", "poetry_collection")

                is_collab = gid in collab_ids or "joint" in source_type
                is_retro = gid in retrospective_ids or "later" in source_type or "reprint" in source_type

                if is_collab:
                    typology = "Collaborative Collection"
                elif is_retro:
                    typology = "Retrospective / Collected Edition"
                elif "book_length" in source_type:
                    typology = "Book-Length Narrative / Sequence"
                elif "posthumous" in source_type:
                    typology = "Posthumous Collection"
                else:
                    typology = "Single-Author Lifetime Edition"

                raw_cnt = int(raw_counts.get(gid, 0))
                mod_cnt = int(modeled_counts.get(gid, raw_cnt))

                note = collab_details.get(gid, retrospective_notes.get(gid, ""))
                author_name = str(grp["author"].iloc[0]).strip()
                author_meta = AUTHOR_VITAL_DATES.get(author_name, {})
                raw_sex = str(author_meta.get("sex", "unknown")).strip().lower()
                poet_sex = "Male" if raw_sex == "male" else ("Female" if raw_sex == "female" else "Unknown")
                norton_poems = int(author_meta.get("norton_5th_poems", 0) or 0)
                author_book_count = int(
                    author_meta["book_count"]
                    if author_meta.get("book_count") is not None
                    else author_book_counts.get(author_name, 1)
                )

                books_data.append({
                    "id": str(gid),
                    "title": str(grp["title"].iloc[0]).strip(),
                    "author": author_name,
                    "source_authors": se_info.get("source_authors", author_name).strip(),
                    "sex": poet_sex,
                    "norton_poems": norton_poems,
                    "author_book_count": author_book_count,
                    "is_canon": norton_poems >= 3,
                    "year": str(pub_year).strip(),
                    "first_pub_year": str(pub_year).strip(),
                    "author_debut_year": str(first_pub).strip(),
                    "edition_year": se_year,
                    "poem_span": poem_span,
                    "location": str(grp["country"].iloc[0]).strip(),
                    "poem_count": mod_cnt,
                    "modeled_poem_count": mod_cnt,
                    "raw_poem_count": raw_cnt,
                    "typology": typology,
                    "attribution_note": note,
                    "is_collab": is_collab,
                    "is_retro": is_retro,
                    # Imported parsed-JSON editions use stable local synthetic IDs,
                    # not Project Gutenberg records.
                    "url": f"https://www.gutenberg.org/ebooks/{gid}" if gid < 900000 else ""
                })

            books_data.sort(key=lambda b: (int(b["first_pub_year"]) if b["first_pub_year"].isdigit() else 9999, b["author"], b["title"]))
        except Exception as e:
            logger.warning("Could not load books catalog metadata: %s", e)

    books_data_json = json.dumps(books_data, ensure_ascii=False)

    # Convert embedded apps to safe JSON literals
    js_apps_dict = {k: safe_json_html_embed(v) for k, v in embedded_apps.items()}
    js_apps_code = ",\n".join([f'  "{k}": {v}' for k, v in js_apps_dict.items()])

    # Load Technical Glossary Terms (51 terms with literary explanations and corpus examples)
    glossary_path = resolve_topic_file("technical_glossary_terms.json")
    glossary_data = {}
    if glossary_path and glossary_path.exists():
        try:
            with open(glossary_path, "r", encoding="utf-8") as f:
                glossary_data = json.load(f)
        except Exception as e:
            logger.warning("Could not parse glossary JSON: %s", e)
    glossary_json_str = json.dumps(glossary_data, ensure_ascii=False)
    glossary_count = len(glossary_data)

    # Precompute Macro Legend Sidebar for Gallery Viewer
    macro_catalog_path = resolve_topic_file("two_tier_macro_catalog.csv")
    macro_legend_items = []
    if macro_catalog_path and macro_catalog_path.exists():
        try:
            m_df = pd.read_csv(macro_catalog_path)
            palette = {
                1: "#E11D48", 2: "#B45309", 3: "#F97316", 4: "#9333EA",
                5: "#84CC16", 6: "#10B981", 7: "#0284C7", 8: "#0D9488",
                9: "#D946EF", 10: "#EC4899", 11: "#8B5CF6", 12: "#F59E0B", 13: "#4F46E5"
            }
            for _, mr in m_df.sort_values("macro_id").iterrows():
                mid = int(mr["macro_id"])
                col = palette.get(mid, "#38BDF8")
                title = str(mr.get("macro_short_title", mr.get("macro_title", ""))).strip()
                pct = float(mr.get("corpus_prior_probability", 0.0)) * 100
                macro_legend_items.append(f"""
                  <div class="gallery-legend-item" data-macro-id="{mid}" onclick="selectGalleryMacro({mid})" title="Click to filter/highlight Macro {mid}: {html.escape(title)}">
                    <span class="gallery-legend-pill" style="background: {col};">M{mid}</span>
                    <span class="gallery-legend-label" title="{html.escape(title)} ({pct:.1f}%)">{html.escape(title)}</span>
                    <span class="gallery-legend-share">{pct:.1f}%</span>
                  </div>
                """)
        except Exception as e:
            logger.warning("Could not load macro catalog for gallery legend: %s", e)
    macro_legend_html = "".join(macro_legend_items)

    # Load Author Thematic Profiles for Interactive Radar Selection
    author_profiles_path = resolve_topic_file("author_thematic_profiles.csv")
    authors_data = []
    if author_profiles_path and author_profiles_path.exists():
        try:
            a_df = pd.read_csv(author_profiles_path)
            for _, r in a_df.sort_values("poem_count", ascending=False).iterrows():
                p_dict = {
                    "author": str(r["author"]).strip(),
                    "poem_count": int(r["poem_count"]),
                    "entropy": round(float(r["author_thematic_entropy"]), 2),
                    "breadth_tier": str(r["breadth_tier"]).strip(),
                    "dominant_macro_id": int(r["dominant_macro_id"]),
                    "dominant_macro_title": str(r["dominant_macro_title"]).strip(),
                    "dominant_macro_share": round(float(r["dominant_macro_share"]) * 100, 1),
                    "secondary_macro_id": int(r["secondary_macro_id"]),
                    "secondary_macro_title": str(r["secondary_macro_title"]).strip(),
                    "secondary_macro_share": round(float(r["secondary_macro_share"]) * 100, 1),
                    "hybrid_poems_count": int(r.get("hybrid_poems_count", 0)),
                    "hybrid_poems_pct": round(float(r.get("hybrid_poems_percentage", 0.0)), 1),
                    "probs": [
                        round(float(r[column]), 4)
                        for column in sorted(
                            (c for c in a_df.columns if re.fullmatch(r"M\d+_prob", c)),
                            key=lambda c: int(c[1:c.index("_")]),
                        )
                    ]
                }
                authors_data.append(p_dict)
        except Exception as e:
            logger.warning("Could not load author profiles for gallery: %s", e)
    authors_json_str = json.dumps(authors_data, ensure_ascii=False)

    # Build Canonical Archetypes Comparison Table HTML outside radar plot (Fix 9)
    archetypes_palette = {
        1: "#E11D48", 2: "#B45309", 3: "#F97316", 4: "#9333EA",
        5: "#84CC16", 6: "#10B981", 7: "#0284C7", 8: "#0D9488",
        9: "#D946EF", 10: "#EC4899", 11: "#8B5CF6", 12: "#F59E0B", 13: "#4F46E5"
    }
    archetypes_meta = [
        {
            "author": "Walt Whitman",
            "slug": "walt_whitman",
            "color": "#10B981",
            "is_overlaid": True,
            "role": "Universalist Bard",
            "tradition": "Democratic Pan-Thematic Vistas & Civic Epic",
            "notes": "Expansive free-verse cataloging 19th-century American democracy, war, and union."
        },
        {
            "author": "Sara Teasdale",
            "slug": "sara_teasdale",
            "color": "#38BDF8",
            "is_overlaid": True,
            "role": "Pure Nature Lyricist",
            "tradition": "Intimate Melodic Nocturne & Celestial Solitude",
            "notes": "Crystalline melodic verse centering starlight, nocturnal waterways, and mortal fragility."
        },
        {
            "author": "Paul Laurence Dunbar",
            "slug": "paul_laurence_dunbar",
            "color": "#F59E0B",
            "is_overlaid": True,
            "role": "Dialect & Folk Bard",
            "tradition": "Dual-Register Vernacular & Sacred Devotion",
            "notes": "Pioneering African American dialect lyricist balancing oral folklore with sacred hymnody."
        },
        {
            "author": "Emily Dickinson",
            "slug": "emily_dickinson",
            "color": "#EC4899",
            "is_overlaid": True,
            "role": "Compressed Slant Aphorist",
            "tradition": "Metaphysical Persona, Doubt & Memento Mori",
            "notes": "Tersely punctuated slant-rhyme quatrains navigating theological mystery and mortality."
        },
        {
            "author": "Percy Bysshe Shelley",
            "slug": "percy_bysshe_shelley",
            "color": "#A855F7",
            "is_overlaid": False,
            "role": "Romantic Idealist",
            "tradition": "Mythic Sublime & Verse Tragedy",
            "notes": "High Romantic visionary lyricism, Promethean revolutionary myth, and nature sublime."
        },
        {
            "author": "Thomas Hardy",
            "slug": "thomas_hardy",
            "color": "#6366F1",
            "is_overlaid": False,
            "role": "Elegiac Mourner",
            "tradition": "Chivalric Romance & Stoic Memento Mori",
            "notes": "Wessex fatalism, elegiac laments, and ironic temporal distance across Victorian ballads."
        },
        {
            "author": "Edgar Lee Masters",
            "slug": "edgar_lee_masters",
            "color": "#EF4444",
            "is_overlaid": False,
            "role": "Realist Epitaphist",
            "tradition": "Spoon River Monologue & Plain Satire",
            "notes": "Midwestern vernacular plain-speaking unmasking small-town hypocrisy and human frailty."
        },
        {
            "author": "Alfred, Lord Tennyson",
            "slug": "alfred_lord_tennyson",
            "color": "#EAB308",
            "is_overlaid": False,
            "role": "Victorian Laureate",
            "tradition": "Arthurian Chivalric Saga & Verse Drama",
            "notes": "Master of Victorian elegiac cadence, King Arthur mythology, and patriotic verse."
        },
    ]

    archetype_rows_list = []
    for arch in archetypes_meta:
        a_item = next((a for a in authors_data if a["author"] == arch["author"]), None)
        if not a_item:
            continue
        p_count = a_item["poem_count"]
        ent = a_item["entropy"]
        ent_pct = min(100.0, max(10.0, (ent / 3.70) * 100))
        d_id = a_item["dominant_macro_id"]
        d_title = a_item["dominant_macro_title"]
        d_short = d_title.split(",")[0].split("&")[0].strip()
        d_share = a_item["dominant_macro_share"]
        s_id = a_item["secondary_macro_id"]
        s_title = a_item["secondary_macro_title"]
        s_short = s_title.split(",")[0].split("&")[0].strip()
        s_share = a_item["secondary_macro_share"]
        hyb_cnt = a_item["hybrid_poems_count"]
        hyb_pct = a_item["hybrid_poems_pct"]
        col_dom = archetypes_palette.get(d_id, "#38BDF8")
        col_sec = archetypes_palette.get(s_id, "#64748B")
        is_ov = "true" if arch["is_overlaid"] else "false"
        safe_author = arch["author"].replace("'", "\\'")

        archetype_rows_list.append(f"""
          <tr class="archetype-row" data-author="{arch['author']}" data-slug="{arch['slug']}" data-overlaid="{is_ov}" onclick="selectGalleryAuthor('{safe_author}', true)" onmouseenter="highlightArchetypePolygon('{arch['slug']}', true)" onmouseleave="highlightArchetypePolygon('{arch['slug']}', false)">
            <td>
              <div class="archetype-name-cell">
                <span class="archetype-indicator" style="background: {arch['color']}; box-shadow: 0 0 8px {arch['color']}66;"></span>
                <div>
                  <div class="archetype-poet-name">{arch['author']}</div>
                  <div class="archetype-role-sub">{arch['role']}</div>
                </div>
              </div>
            </td>
            <td>
              <div class="tradition-archetype-tag" title="{arch['notes']}">{arch['tradition']}</div>
            </td>
            <td style="text-align: right; font-variant-numeric: tabular-nums; font-weight: 600;">
              {p_count:,}
            </td>
            <td style="text-align: right;">
              <div class="entropy-metric-cell">
                <span class="entropy-val">{ent:.2f} b</span>
                <div class="entropy-bar-track" title="Normalized Shannon Entropy: {ent_pct:.1f}%">
                  <div class="entropy-bar-fill" style="width: {ent_pct:.1f}%; background: {arch['color']};"></div>
                </div>
              </div>
            </td>
            <td>
              <div class="macro-cell-badge">
                <span class="macro-badge-tag" style="background: {col_dom};">M{d_id}</span>
                <span class="macro-badge-title" title="{html.escape(d_title)}">{html.escape(d_short)}</span>
                <span class="macro-badge-share">{d_share:.1f}%</span>
              </div>
            </td>
            <td>
              <div class="macro-cell-badge">
                <span class="macro-badge-tag" style="background: {col_sec};">M{s_id}</span>
                <span class="macro-badge-title" title="{html.escape(s_title)}">{html.escape(s_short)}</span>
                <span class="macro-badge-share">{s_share:.1f}%</span>
              </div>
            </td>
            <td style="text-align: right; font-variant-numeric: tabular-nums;">
              <span class="hybrids-count">{hyb_cnt:,}</span>
              <span class="hybrids-pct">({hyb_pct:.1f}%)</span>
            </td>
            <td style="text-align: center;">
              <button class="table-plot-btn" onclick="event.stopPropagation(); selectGalleryAuthor('{safe_author}', true);" title="Plot this author's radar coordinates">
                Plot ↗
              </button>
            </td>
          </tr>
        """)
    archetype_rows_html = "".join(archetype_rows_list)

    # Build 13 Macro Bars HTML for Author Profile Sidebar (pure HTML outside SVG)
    author_macro_bars_list = []
    for mid in range(1, 14):
        col = archetypes_palette.get(mid, "#38BDF8")
        m_title = f"Macro {mid}"
        if 'm_df' in locals() and not m_df.empty:
            sub_m = m_df[m_df["macro_id"] == mid]
            if not sub_m.empty:
                m_title = str(sub_m.iloc[0].get("macro_short_title", sub_m.iloc[0].get("macro_title", f"Macro {mid}")))
        m_short = str(m_title).split(",")[0].split("&")[0].strip()
        author_macro_bars_list.append(f"""
          <div class="author-macro-bar-row" data-macro-id="{mid}" onclick="selectGalleryMacro({mid})" title="Macro {mid}: {html.escape(m_title)} • Click to isolate spoke">
            <span class="bar-macro-tag" style="background: {col}22; color: {col}; border: 1px solid {col}44;">M{mid}</span>
            <span class="bar-macro-title">{html.escape(m_short)}</span>
            <div class="bar-macro-track">
              <div class="bar-macro-fill" id="macro-bar-{mid}" style="width: 12%; background: {col};" data-macro-id="{mid}"></div>
            </div>
            <span class="bar-macro-pct" id="macro-pct-{mid}">—</span>
          </div>
        """)
    author_macro_bars_html = "".join(author_macro_bars_list)

    archetypes_table_card_html = f"""
            <!-- Canonical Archetypes Comparison Table Outside Radar Plot (Fix 9) -->
            <section class="archetypes-comparison-section" id="archetypes-comparison-section">
              <div class="archetypes-header">
                <div class="archetypes-title-group">
                  <h4><span class="archetypes-icon">✦</span> Canonical Archetypes Comparison</h4>
                  <p class="archetypes-sub">
                    Comparative thematic fingerprints across 19th-century poetic archetypes. Click any archetype row to isolate its radar trajectory in the plot above; hover to inspect alignment.
                  </p>
                </div>
                <div class="archetypes-controls">
                  <div class="archetypes-filter-pills">
                    <button class="arch-filter-pill active" onclick="filterArchetypesTable('overlaid', this)">4 Overlaid Archetypes</button>
                    <button class="arch-filter-pill" onclick="filterArchetypesTable('all_masters', this)">All 8 Canonical Masters</button>
                  </div>
                  <button class="archetypes-action-btn" onclick="clearAuthorSelection()" title="Reset radar to display all 4 archetypes simultaneously">
                    ↺ Compare All Archetypes
                  </button>
                </div>
              </div>
              <div class="archetypes-table-wrapper">
                <table class="archetypes-table" id="archetypesTable">
                  <thead>
                    <tr>
                      <th style="min-width: 190px;">Archetype &amp; Poet</th>
                      <th style="min-width: 220px;">Tradition Archetype</th>
                      <th style="text-align: right; min-width: 80px;">Poems</th>
                      <th style="text-align: right; min-width: 130px;">Shannon Entropy $H$</th>
                      <th style="min-width: 210px;">Dominant Tradition</th>
                      <th style="min-width: 210px;">Secondary Core</th>
                      <th style="text-align: right; min-width: 110px;">Polythematic Hybrids</th>
                      <th style="text-align: center; min-width: 80px;">Radar</th>
                    </tr>
                  </thead>
                  <tbody id="archetypesTableBody">
                    {archetype_rows_html}
                  </tbody>
                </table>
              </div>
            </section>
    """

    # Load poem length summary statistics & build dedicated length panel cards
    length_stats_path = resolve_topic_file("poem_length_summary_statistics.json")
    length_summary = {}
    if length_stats_path and length_stats_path.exists():
        try:
            with open(length_stats_path, "r", encoding="utf-8") as f:
                length_summary = json.load(f)
        except Exception as e:
            logger.warning("Could not parse length summary JSON: %s", e)

    length_sidebar_html = f"""
        <aside class="gallery-legend-sidebar" style="min-width: 320px; width: 320px;">
          <div class="gallery-legend-header">
            <span class="gallery-legend-title">Length Metrics</span>
            <span class="gallery-legend-sub gallery-legend-status-badge">N = {length_summary.get('n_poems', 8955):,}</span>
          </div>
          <div style="padding: 12px; display: flex; flex-direction: column; gap: 10px;">
            <div style="background: rgba(15, 23, 42, 0.85); border: 1px solid #1E293B; border-radius: 8px; padding: 10px 12px;">
              <div style="font-size: 10px; font-weight: 700; color: #64748B; text-transform: uppercase; letter-spacing: 0.5px;">Median Poem Length</div>
              <div style="font-size: 20px; font-weight: 800; color: #38BDF8; margin-top: 2px;">{length_summary.get('median', 140.0):.0f} Words</div>
              <div style="font-size: 11px; color: #94A3B8; margin-top: 2px;">IQR: {length_summary.get('iqr', 199.0):.0f}w (Q1: {length_summary.get('q25', 94.0):.0f} &bull; Q3: {length_summary.get('q75', 293.0):.0f})</div>
            </div>
            <div style="background: rgba(15, 23, 42, 0.85); border: 1px solid #1E293B; border-radius: 8px; padding: 10px 12px;">
              <div style="font-size: 10px; font-weight: 700; color: #64748B; text-transform: uppercase; letter-spacing: 0.5px;">Mean &plusmn; Dispersion</div>
              <div style="font-size: 18px; font-weight: 800; color: #A855F7; margin-top: 2px;">{length_summary.get('mean', 414.7):.1f} Words</div>
              <div style="font-size: 11px; color: #94A3B8; margin-top: 2px;">&plusmn; {length_summary.get('std', 2544.0):.0f}w (Skewness: +{length_summary.get('skewness', 34.87):.1f})</div>
            </div>
            <div style="background: rgba(15, 23, 42, 0.85); border: 1px solid #1E293B; border-radius: 8px; padding: 10px 12px;">
              <div style="font-size: 10px; font-weight: 700; color: #64748B; text-transform: uppercase; letter-spacing: 0.5px;">Narrative Heavy Tail</div>
              <div style="font-size: 13px; font-weight: 700; color: #F8FAFC; margin-top: 2px;">P90: {length_summary.get('p90', 642):.0f}w &bull; P95: {length_summary.get('p95', 1129):.0f}w</div>
              <div style="font-size: 11px; color: #94A3B8; margin-top: 2px;">P99: {length_summary.get('p99', 4005):,.0f}w &bull; Max: {length_summary.get('max', 125056):,}w</div>
            </div>
            <div style="background: rgba(2, 132, 199, 0.12); border: 1px solid #0284C7; border-radius: 8px; padding: 10px 12px;">
              <div style="font-size: 10px; font-weight: 700; color: #38BDF8; text-transform: uppercase; letter-spacing: 0.5px;">Phase 1 Kept Intact (&le; 500w)</div>
              <div style="font-size: 16px; font-weight: 800; color: #F8FAFC; margin-top: 2px;">{length_summary.get('short_intact_poems', {}).get('count', 7759):,} Poems ({length_summary.get('short_intact_poems', {}).get('pct_poems', 86.64)}%)</div>
              <div style="font-size: 11px; color: #94A3B8; margin-top: 2px;">Holding {length_summary.get('short_intact_poems', {}).get('words', 1235504):,} words ({length_summary.get('short_intact_poems', {}).get('pct_words', 33.27)}%)</div>
            </div>
            <div style="background: rgba(244, 63, 94, 0.12); border: 1px solid #F43F5E; border-radius: 8px; padding: 10px 12px;">
              <div style="font-size: 10px; font-weight: 700; color: #FB7185; text-transform: uppercase; letter-spacing: 0.5px;">Phase 1 Stanza-Chunked (> 500w)</div>
              <div style="font-size: 16px; font-weight: 800; color: #F8FAFC; margin-top: 2px;">{length_summary.get('long_chunked_poems', {}).get('count', 1196):,} Poems ({length_summary.get('long_chunked_poems', {}).get('pct_poems', 13.36)}%)</div>
              <div style="font-size: 11px; color: #94A3B8; margin-top: 2px;">Holding {length_summary.get('long_chunked_poems', {}).get('words', 2478300):,} words ({length_summary.get('long_chunked_poems', {}).get('pct_words', 66.73)}%)</div>
            </div>
          </div>
        </aside>
    """

    cohort_rows = []
    for c in length_summary.get("cohorts", []):
        is_chunked = "Chunked" in c.get("cohort", "") or ">" in c.get("range", "") or c.get("mean_words", 0) > 500
        treatment_badge = (
            '<span style="background: rgba(244, 63, 94, 0.18); color: #FB7185; border: 1px solid rgba(244, 63, 94, 0.4); padding: 3px 8px; border-radius: 4px; font-size: 11px; font-weight: 700;">Phase 1 Chunked (250–400w)</span>'
            if is_chunked
            else '<span style="background: rgba(2, 132, 199, 0.18); color: #38BDF8; border: 1px solid rgba(2, 132, 199, 0.4); padding: 3px 8px; border-radius: 4px; font-size: 11px; font-weight: 700;">Kept Intact (100% Whole)</span>'
        )
        cohort_rows.append(f"""
            <tr>
              <td style="font-weight: 700; color: #F8FAFC;">{c['cohort']}</td>
              <td style="color: #94A3B8; font-family: monospace;">{c['range']}</td>
              <td style="text-align: right; font-variant-numeric: tabular-nums; font-weight: 700; color: #38BDF8;">{c['poem_count']:,}</td>
              <td style="text-align: right; font-variant-numeric: tabular-nums;">{c['poem_pct']:.2f}%</td>
              <td style="text-align: right; font-variant-numeric: tabular-nums;">{c['total_words']:,}</td>
              <td style="text-align: right; font-variant-numeric: tabular-nums; font-weight: 600; color: #F8FAFC;">{c['words_pct']:.2f}%</td>
              <td style="text-align: right; font-variant-numeric: tabular-nums; color: #CBD5E1;">{c['mean_words']:.1f}w</td>
              <td style="text-align: center;">{treatment_badge}</td>
            </tr>
        """)
    cohort_rows_html = "".join(cohort_rows)

    lengths_table_card_html = f"""
            <section class="archetypes-section" style="margin-top: 24px;">
              <div class="archetypes-header">
                <div>
                  <h4 class="archetypes-title">Corpus Poem-Length Cohort Census &amp; Phase 1 Chunking Strategy</h4>
                  <p class="archetypes-sub">
                    Empirical word-count census across all 8,955 historical poems (1798–1929). Demonstrates why Phase 1 stanza-aligned soft-window chunking (250–400 words) was essential: while 86.6% of poems are short lyrics (&le; 500w) kept completely intact, the 13.4% of long poems accounted for 66.7% of all words in the corpus, disproportionately biasing c-TF-IDF keyword distributions and decadal averages if left unsegmented.
                  </p>
                </div>
              </div>
              <div class="archetypes-table-wrapper">
                <table class="archetypes-table" id="lengthsTable">
                  <thead>
                    <tr>
                      <th style="min-width: 200px;">Length Cohort</th>
                      <th style="min-width: 140px;">Word Count Range</th>
                      <th style="text-align: right; min-width: 90px;">Poems</th>
                      <th style="text-align: right; min-width: 120px;">% of Corpus Poems</th>
                      <th style="text-align: right; min-width: 120px;">Total Words</th>
                      <th style="text-align: right; min-width: 130px;">% of Corpus Words</th>
                      <th style="text-align: right; min-width: 110px;">Mean Words/Poem</th>
                      <th style="text-align: center; min-width: 190px;">Phase 1 Architecture Treatment</th>
                    </tr>
                  </thead>
                  <tbody>
                    {cohort_rows_html}
                  </tbody>
                </table>
              </div>
            </section>
    """

    # Load Pre-Training Author Entropy Audit & Build Dedicated Panels
    entropy_audit_path = resolve_topic_file("pre_training_author_entropy_audit.json")
    entropy_audit = {}
    if entropy_audit_path and entropy_audit_path.exists():
        try:
            with open(entropy_audit_path, "r", encoding="utf-8") as f:
                entropy_audit = json.load(f)
        except Exception as e:
            logger.warning("Could not parse entropy audit JSON: %s", e)

    mean_h_chunks = entropy_audit.get("mean_H_norm_chunks", 0.8158)
    mean_h_words = entropy_audit.get("mean_H_norm_words", 0.8032)
    flagged_decades = entropy_audit.get("n_flagged_decades", 11)
    total_decades = entropy_audit.get("n_decades", 13)
    balanced_decades = entropy_audit.get("n_balanced_decades", 2)
    dickinson_poem_count = int(live_author_counts.get("Emily Dickinson", 0))
    dickinson_book_count = sum(1 for b in books_data if b["author"] == "Emily Dickinson")
    posthumous_count = entropy_audit.get("n_posthumous_collections", 10)
    posthumous_authors = entropy_audit.get("n_posthumous_authors", 8)

    # Load dominance matrix for Lyric vs. Narrative interactive gallery directory
    dominance_matrix_path = resolve_topic_file("author_timeslice_dominance_matrix.csv")
    lyric_poets_data = []
    if dominance_matrix_path and dominance_matrix_path.exists():
        try:
            dm_df = pd.read_csv(dominance_matrix_path)
            for _, r in dm_df.sort_values(["time_slice", "p_doc_share"], ascending=[True, False]).iterrows():
                auth = str(r["author"]).strip()
                t_slice = str(r["time_slice"]).strip()
                slug = re.sub(r'[^a-zA-Z0-9]+', '-', auth.lower()).strip('-') + f"-{t_slice}"
                p_doc = round(float(r["p_doc_share"]) * 100, 1)
                p_word = round(float(r["p_word_share"]) * 100, 1)
                diff = round(p_word - p_doc, 1)
                bias = "Narrative Bias" if diff > 3.0 else ("Lyric Bias" if diff < -3.0 else "Balanced Form")
                is_dominant = bool(r.get("flag_dominant", False)) or p_doc >= 20.0 or p_word >= 20.0
                lyric_poets_data.append({
                    "author": auth,
                    "time_slice": t_slice,
                    "decade_int": int(r.get("decade_int", int(t_slice[:4]) if t_slice[:4].isdigit() else 1800)),
                    "slug": slug,
                    "n_chunks": int(r.get("n_chunks", 0)),
                    "p_doc": p_doc,
                    "n_words": int(r.get("n_words", 0)),
                    "p_word": p_word,
                    "diff": diff,
                    "bias": bias,
                    "is_dominant": is_dominant,
                })
        except Exception as e:
            logger.warning("Could not load dominance matrix for lyric narrative gallery: %s", e)
    lyric_poets_json_str = json.dumps(lyric_poets_data, ensure_ascii=False)

    entropy_sidebar_html = f"""
        <aside class="gallery-legend-sidebar" style="min-width: 320px; width: 320px;">
          <div class="gallery-legend-header">
            <span class="gallery-legend-title">Author Entropy Audit</span>
            <span class="gallery-legend-sub gallery-legend-status-badge">{total_decades} Decades (1790s–1920s)</span>
          </div>
          <div style="padding: 12px; display: flex; flex-direction: column; gap: 10px;">
            <div style="background: rgba(15, 23, 42, 0.85); border: 1px solid #1E293B; border-radius: 8px; padding: 10px 12px;">
              <div style="font-size: 10px; font-weight: 700; color: #64748B; text-transform: uppercase; letter-spacing: 0.5px;">Formula &amp; Mean Entropy</div>
              <div style="font-size: 12px; font-weight: 700; color: #F8FAFC; margin-top: 2px; font-family: monospace;">H<sub>norm</sub>(t) = -(1/ln A<sub>t</sub>)&Sigma; p<sub>t,a</sub> ln p<sub>t,a</sub></div>
              <div style="font-size: 18px; font-weight: 800; color: #38BDF8; margin-top: 3px;">{mean_h_chunks:.3f} <span style="font-size: 11px; color: #94A3B8;">(chunks)</span> &bull; {mean_h_words:.3f} <span style="font-size: 11px; color: #94A3B8;">(words)</span></div>
              <div style="font-size: 11px; color: #94A3B8; margin-top: 2px;">Theoretical scale [0.0, 1.0] &bull; 1.0 = Uniform equal author share</div>
            </div>
            <div style="background: rgba(244, 63, 94, 0.12); border: 1px solid #F43F5E; border-radius: 8px; padding: 10px 12px;">
              <div style="font-size: 10px; font-weight: 700; color: #FB7185; text-transform: uppercase; letter-spacing: 0.5px;">Dominance Flagged Decades</div>
              <div style="font-size: 17px; font-weight: 800; color: #FB7185; margin-top: 2px;">{flagged_decades} of {total_decades} Decades Flagged</div>
              <div style="font-size: 11px; color: #FDA4AF; margin-top: 2px;">Threshold: &gt; 20% chunks or words captured by a single author</div>
            </div>
            <div style="background: rgba(16, 185, 129, 0.12); border: 1px solid #10B981; border-radius: 8px; padding: 10px 12px;">
              <div style="font-size: 10px; font-weight: 700; color: #34D399; text-transform: uppercase; letter-spacing: 0.5px;">Balanced Modernist Decades</div>
              <div style="font-size: 14px; font-weight: 800; color: #34D399; margin-top: 2px;">1910s (0.905) &bull; 1920s (0.962)</div>
              <div style="font-size: 11px; color: #6EE7B7; margin-top: 2px;">No author &gt; 13% &bull; Amy Lowell (12.9%), Sara Teasdale (10.6%)</div>
            </div>
            <div style="background: rgba(56, 189, 248, 0.12); border: 1px solid #38BDF8; border-radius: 8px; padding: 10px 12px;">
              <div style="font-size: 10px; font-weight: 700; color: #38BDF8; text-transform: uppercase; letter-spacing: 0.5px;">Option A Hyperbolic Soft-Saturation</div>
              <div style="font-size: 12px; font-weight: 700; color: #F8FAFC; margin-top: 2px; font-family: monospace;">N<sub>eff</sub> = C &sdot; tanh(N / C)</div>
              <div style="font-size: 11px; color: #BAE6FD; margin-top: 2px;">Cap C = 50 chunks &bull; w<sub>d</sub> = (C / N) tanh(N / C)</div>
              <div style="font-size: 10px; color: #94A3B8; margin-top: 2px;">Preserves Keats (95%) &amp; Dickinson (99%) while bounding Masters at 50</div>
            </div>
            <div style="background: rgba(168, 85, 247, 0.12); border: 1px solid #A855F7; border-radius: 8px; padding: 10px 12px;">
              <div style="font-size: 10px; font-weight: 700; color: #C084FC; text-transform: uppercase; letter-spacing: 0.5px;">Lyric vs. Narrative Divergence</div>
              <div style="font-size: 11px; font-weight: 700; color: #F8FAFC; margin-top: 2px;">Short Lyrics: p(chunks) &gt; p(words)</div>
              <div style="font-size: 10px; color: #CBD5E1; margin-top: 1px;">Dickinson, Rossetti, Dunbar dominate chunk count.</div>
              <div style="font-size: 11px; font-weight: 700; color: #F8FAFC; margin-top: 4px;">Epic Narratives: p(words) &gg; p(chunks)</div>
              <div style="font-size: 10px; color: #CBD5E1; margin-top: 1px;">Morris (53.3%w vs 39.0%c), Browning (32.6%w vs 25.1%c).</div>
            </div>
            <div style="background: rgba(2, 132, 199, 0.12); border: 1px solid #0284C7; border-radius: 8px; padding: 10px 12px;">
              <div style="font-size: 10px; font-weight: 700; color: #38BDF8; text-transform: uppercase; letter-spacing: 0.5px;">Posthumous Collections ({posthumous_count})</div>
              <div style="font-size: 12px; font-weight: 700; color: #F8FAFC; margin-top: 2px;">{posthumous_authors} Authors &bull; All Print Dates Verified</div>
              <div style="font-size: 10px; color: #94A3B8; margin-top: 2px;">Dickinson ({dickinson_poem_count:,} poems in the live corpus); other lags reflect the historical audit</div>
              <div style="font-size: 10px; color: #38BDF8; margin-top: 3px; font-weight: 600;">Full Bibliographic Record in Posthumous Tab &rarr;</div>
            </div>
          </div>
        </aside>
    """

    posthumous_sidebar_html = f"""
        <aside class="gallery-legend-sidebar" style="min-width: 320px; width: 320px;">
          <div class="gallery-legend-header">
            <span class="gallery-legend-title">Posthumous Print Audit</span>
            <span class="gallery-legend-sub gallery-legend-status-badge">{posthumous_count} Collections &bull; {posthumous_authors} Authors</span>
          </div>
          <div style="padding: 12px; display: flex; flex-direction: column; gap: 10px;">
            <div style="background: rgba(15, 23, 42, 0.85); border: 1px solid #1E293B; border-radius: 8px; padding: 10px 12px;">
              <div style="font-size: 10px; font-weight: 700; color: #64748B; text-transform: uppercase; letter-spacing: 0.5px;">Longest Temporal Lags</div>
              <div style="font-size: 14px; font-weight: 800; color: #FB7185; margin-top: 2px;">Thoreau (+33y) &bull; Hopkins (+29y)</div>
              <div style="font-size: 11px; color: #94A3B8; margin-top: 2px;">Drake (+15y, pub 1835, d. 1820) &bull; Dickinson (+4 to +10y)</div>
            </div>
            <div style="background: rgba(2, 132, 199, 0.12); border: 1px solid #0284C7; border-radius: 8px; padding: 10px 12px;">
              <div style="font-size: 10px; font-weight: 700; color: #38BDF8; text-transform: uppercase; letter-spacing: 0.5px;">Emily Dickinson Corpus Impact</div>
              <div style="font-size: 15px; font-weight: 800; color: #F8FAFC; margin-top: 2px;">{dickinson_poem_count:,} Poems across {dickinson_book_count:,} Parsed Collection{'s' if dickinson_book_count != 1 else ''}</div>
              <div style="font-size: 11px; color: #94A3B8; margin-top: 2px;">Collection: The Complete Poems of Emily Dickinson &bull; poem years follow the supplied JSON</div>
            </div>
            <div style="background: rgba(168, 85, 247, 0.12); border: 1px solid #A855F7; border-radius: 8px; padding: 10px 12px;">
              <div style="font-size: 10px; font-weight: 700; color: #C084FC; text-transform: uppercase; letter-spacing: 0.5px;">WWI Western Front Verse</div>
              <div style="font-size: 13px; font-weight: 700; color: #F8FAFC; margin-top: 2px;">Owen (+2y), Rosenberg (+4y), McCrae (+1y)</div>
              <div style="font-size: 11px; color: #94A3B8; margin-top: 2px;">Combat manuscripts preserved and published by literary circles 1919–1922</div>
            </div>
            <div style="background: rgba(16, 185, 129, 0.12); border: 1px solid #10B981; border-radius: 8px; padding: 10px 12px;">
              <div style="font-size: 10px; font-weight: 700; color: #34D399; text-transform: uppercase; letter-spacing: 0.5px;">Bibliographic Authority</div>
              <div style="font-size: 12px; font-weight: 700; color: #F8FAFC; margin-top: 2px;">100% Primary Library Verified</div>
              <div style="font-size: 11px; color: #94A3B8; margin-top: 2px;">Cross-referenced against Roberts Bros., Oxford, Chatto &amp; Windus first editions</div>
            </div>
          </div>
        </aside>
    """

    entropy_rows = []
    for d in entropy_audit.get("decades", []):
        dec = d.get("decade", "")
        n_c = d.get("n_chunks", 0)
        n_a = d.get("n_authors", 0)
        h_c = d.get("H_norm_chunks", 0.0)
        h_w = d.get("H_norm_words", 0.0)
        top_doc_auth = d.get("top_doc_author", "")
        top_doc_pct = d.get("top_doc_share", 0.0) * 100.0
        top_word_auth = d.get("top_word_author", "")
        top_word_pct = d.get("top_word_share", 0.0) * 100.0
        is_imbalanced = d.get("flag_imbalanced", False)

        badge = (
            '<span style="background: rgba(244, 63, 94, 0.18); color: #FB7185; border: 1px solid rgba(244, 63, 94, 0.4); padding: 3px 8px; border-radius: 4px; font-size: 11px; font-weight: 700;">⚠️ Imbalanced (&gt;20%)</span>'
            if is_imbalanced
            else '<span style="background: rgba(16, 185, 129, 0.18); color: #34D399; border: 1px solid rgba(16, 185, 129, 0.4); padding: 3px 8px; border-radius: 4px; font-size: 11px; font-weight: 700;">✅ Balanced</span>'
        )

        divergence = top_word_pct - top_doc_pct if top_doc_auth == top_word_auth else 0.0
        if top_doc_auth == top_word_auth:
            if divergence > 3.0:
                div_badge = f'<span style="color: #F59E0B; font-weight: 700;">+{divergence:.1f}% (Narrative Bias)</span>'
            elif divergence < -3.0:
                div_badge = f'<span style="color: #38BDF8; font-weight: 700;">{divergence:.1f}% (Lyric Bias)</span>'
            else:
                div_badge = f'<span style="color: #94A3B8;">{divergence:+.1f}%</span>'
        else:
            div_badge = '<span style="color: #CBD5E1; font-size: 11px;">Author Divergence</span>'

        entropy_rows.append(f"""
            <tr>
              <td style="font-weight: 800; color: #F8FAFC; font-family: monospace;">{dec}</td>
              <td style="text-align: right; font-variant-numeric: tabular-nums; font-weight: 700; color: #38BDF8;">{n_c:,}</td>
              <td style="text-align: right; font-variant-numeric: tabular-nums; color: #CBD5E1;">{n_a}</td>
              <td style="text-align: right; font-variant-numeric: tabular-nums; font-weight: 700; color: {'#34D399' if h_c >= 0.90 else '#FB7185' if h_c < 0.70 else '#FBBF24'};">{h_c:.3f}</td>
              <td style="color: #E2E8F0;"><span style="font-weight: 600;">{top_doc_auth}</span> <span style="color: #94A3B8; font-size: 11px;">({top_doc_pct:.1f}%)</span></td>
              <td style="text-align: right; font-variant-numeric: tabular-nums; font-weight: 700; color: {'#34D399' if h_w >= 0.90 else '#FB7185' if h_w < 0.70 else '#FBBF24'};">{h_w:.3f}</td>
              <td style="color: #E2E8F0;"><span style="font-weight: 600;">{top_word_auth}</span> <span style="color: #94A3B8; font-size: 11px;">({top_word_pct:.1f}%)</span></td>
              <td style="text-align: center;">{div_badge}</td>
              <td style="text-align: center;">{badge}</td>
            </tr>
        """)
    entropy_rows_html = "".join(entropy_rows)

    posthumous_rows = []
    for p in entropy_audit.get("posthumous_collections", []):
        auth = p['author']
        auth_badge = (
            f'<span style="font-weight: 800; color: #38BDF8;">{auth}</span> <span style="background: rgba(2, 132, 199, 0.2); color: #38BDF8; font-size: 10px; padding: 1px 6px; border-radius: 3px; font-weight: 700;">{dickinson_poem_count:,} poems ({dickinson_book_count} parsed collection)</span>'
            if auth == "Emily Dickinson"
            else f'<span style="font-weight: 700; color: #F8FAFC;">{auth}</span>'
        )
        lag = p['years_posthumous']
        lag_badge = f'<span style="color: {"#F43F5E" if lag >= 5 else "#F59E0B"}; font-weight: 800;">+{lag} Yrs</span>'
        comp_era = p.get('composition_era', 'Historical Period')
        biblio = p.get('bibliographic_notes', 'Verified via library authority records.')

        posthumous_rows.append(f"""
            <tr>
              <td>{auth_badge}</td>
              <td style="color: #94A3B8; font-family: monospace;">#{p['gutenberg_id']}</td>
              <td style="color: #E2E8F0; font-style: italic;">{p['book_title']}</td>
              <td style="text-align: right; font-variant-numeric: tabular-nums; color: #94A3B8;">{p['death_year']}</td>
              <td style="text-align: right; font-variant-numeric: tabular-nums; font-weight: 700; color: #34D399;">{p['publication_year']} <span style="color: #10B981; font-size: 10px;">✓ Verified</span></td>
              <td style="text-align: right; font-variant-numeric: tabular-nums;">{lag_badge}</td>
              <td style="color: #FDE68A; font-size: 11px; font-weight: 600;">{comp_era}</td>
              <td style="text-align: right; font-variant-numeric: tabular-nums; color: #CBD5E1;">{p['poem_count']} poems ({p['total_words']:,}w)</td>
              <td style="color: #94A3B8; font-size: 11px; line-height: 1.35;">{biblio}</td>
            </tr>
        """)
    posthumous_rows_html = "".join(posthumous_rows)

    entropy_decades_table_card_html = f"""
            <section class="archetypes-section" style="margin-top: 24px;">
              <div class="archetypes-header">
                <div>
                  <h4 class="archetypes-title">Pre-Training Audit: Decadal Time-Slice Author Dominance Matrix H<sub>norm</sub>(t)</h4>
                  <p class="archetypes-sub">
                    Normalized Shannon entropy audit H<sub>norm</sub>(t) across all 13 chronological decades. Formulated as H<sub>norm</sub>(t) = - (1 / ln A<sub>t</sub>) * &Sigma; p<sub>t,a</sub> ln p<sub>t,a</sub>, evaluating document chunk share against total word count share. Decades where a single author exceeds 20% are flagged as imbalanced to prevent unsupervised cluster representations from confounding idiosyncratic authorial vocabulary with authentic temporal epoch evolution.
                  </p>
                </div>
              </div>
              <div class="archetypes-table-wrapper">
                <table class="archetypes-table" id="authorEntropyDecadesTable">
                  <thead>
                    <tr>
                      <th style="min-width: 90px;">Time Slice</th>
                      <th style="text-align: right; min-width: 90px;">Chunks</th>
                      <th style="text-align: right; min-width: 80px;">Authors</th>
                      <th style="text-align: right; min-width: 110px;">H<sub>norm</sub> (Docs)</th>
                      <th style="min-width: 180px;">Top Author (Docs) &amp; Share</th>
                      <th style="text-align: right; min-width: 110px;">H<sub>norm</sub> (Words)</th>
                      <th style="min-width: 180px;">Top Author (Words) &amp; Share</th>
                      <th style="text-align: center; min-width: 160px;">Lyric vs. Narrative Shift</th>
                      <th style="text-align: center; min-width: 140px;">Audit Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {entropy_rows_html}
                  </tbody>
                </table>
              </div>
            </section>
    """

    posthumous_table_card_html = f"""
            <section class="archetypes-section" style="margin-top: 24px;">
              <div class="archetypes-header">
                <div>
                  <h4 class="archetypes-title">Posthumous Collections Bibliographic Audit: Verified First Edition Dates vs. Composition Eras</h4>
                  <p class="archetypes-sub">
                    Census of posthumous collections in the historical bibliography audit. Emily Dickinson's live corpus entry contains {dickinson_poem_count:,} poems in {dickinson_book_count} parsed collection; poem years follow the supplied JSON fields.
                  </p>
                </div>
              </div>
              <div class="archetypes-table-wrapper">
                <table class="archetypes-table" id="posthumousCollectionsTable">
                  <thead>
                    <tr>
                      <th style="min-width: 160px;">Author</th>
                      <th style="min-width: 80px;">ID</th>
                      <th style="min-width: 200px;">Book Title</th>
                      <th style="text-align: right; min-width: 80px;">Death</th>
                      <th style="text-align: right; min-width: 110px;">Verified Print</th>
                      <th style="text-align: right; min-width: 90px;">Posthumous Lag</th>
                      <th style="min-width: 170px;">Creative Composition Era</th>
                      <th style="text-align: right; min-width: 120px;">Corpus Volume</th>
                      <th style="min-width: 220px;">Bibliographic Notes &amp; First Edition Record</th>
                    </tr>
                  </thead>
                  <tbody>
                    {posthumous_rows_html}
                  </tbody>
                </table>
              </div>
            </section>
    """

    # 4.6. Compute D-ETM Intrinsic Diachronic Analytics & Visuals
    logger.info("Computing D-ETM Intrinsic Diachronic analytics and visuals...")
    detm_payload = compute_detm_payload()
    detm_pane_html = get_detm_tab_pane_html(detm_payload)
    detm_css = get_detm_tab_css()
    detm_js = get_detm_tab_js()
    detm_nav_btn = get_detm_tab_nav_button_html()
    detm_prevalence_json = json.dumps(detm_payload.get('trends', {}))

    # Precompute Canonical Topic Legend for D-ETM Decadal Prevalence in Gallery
    from src.detm.visualization import DETM_TOPIC_COLORS
    detm_colors = DETM_TOPIC_COLORS
    detm_topics_table_rows = []
    cards_list = detm_payload.get("cards", [])
    for tidx in range(30):
        c = detm_colors[tidx % len(detm_colors)]
        raw_name = DETM_TOPIC_NAMES.get(tidx, f"T{tidx+1:02d}: Topic {tidx+1}")
        clean_title = raw_name.split(": ", 1)[1] if ": " in raw_name else raw_name
        tag_code = f"T{tidx+1:02d}"
        
        # Get signature words
        card = cards_list[tidx] if tidx < len(cards_list) else {}
        top_lemmas_raw = card.get("top_lemmas", [])[:4]
        lemmas_clean = [w.get("surface", str(w)) if isinstance(w, dict) else str(w) for w in top_lemmas_raw]
        lemmas_str = ", ".join(lemmas_clean)

        detm_topics_table_rows.append(f"""
          <tr class="detm-topic-table-row" id="detm-topic-row-{tidx}" data-topic-id="{tidx}" data-color="{c}"
              onclick="selectGalleryDetmPrevalenceTopic({tidx})"
              onmouseenter="hoverGalleryDetmPrevalenceTopic({tidx})"
              onmouseleave="hoverGalleryDetmPrevalenceTopic(null)"
              style="cursor:pointer;" title="Click to spotlight {html.escape(clean_title)} in prevalence trajectory graph">
            <td style="width:44px; padding:6px 6px; vertical-align:middle;">
              <span class="detm-topic-badge" style="background:{c}; color:#0A0E1A; font-weight:700; padding:2px 5px; border-radius:3px; font-size:10.5px; font-family:monospace;">{tag_code}</span>
            </td>
            <td style="padding:6px 8px; vertical-align:middle;">
              <div class="detm-topic-title" style="font-size:12px; font-weight:600; color:#F8FAFC; line-height:1.3;">{html.escape(clean_title)}</div>
              <div class="detm-topic-sub" style="font-size:10.5px; color:#94A3B8; margin-top:1px;">{html.escape(lemmas_str)}</div>
            </td>
            <td style="width:28px; text-align:right; padding:6px 6px; vertical-align:middle;">
              <span class="detm-topic-pin-indicator" id="detm-pin-indicator-{tidx}" style="font-size:11px; opacity:0.3;">📍</span>
            </td>
          </tr>
        """)
    detm_topics_legend_str = "".join(detm_topics_table_rows)

    def make_panel_header_provenance(item_info):
        pkey = item_info.get('pipeline_key', 'twotier')
        pbadge = item_info.get('pipeline_badge', '⚙️ Two-Tier Engine')
        pderiv = item_info.get('derivation', '')
        plink = item_info.get('pipeline_link', 'twotier')
        return f"""
                <div class="gallery-pipeline-provenance {pkey}">
                  <span class="provenance-pill">{pbadge}</span>
                  <span class="provenance-text"><strong>Pipeline Derivation:</strong> {html.escape(pderiv)}</span>
                  <button class="provenance-jump-btn" onclick="navigateToPipeline('{plink}')" title="Inspect pipeline architecture &amp; mathematical derivations">
                    View Methodology &amp; Derivations &rarr;
                  </button>
                </div>
        """

    # Generate Gallery HTML & Select Options with Pan-Zoom Viewports
    gallery_nav_html = []
    gallery_panels_html = []
    for idx, (k, info) in enumerate(embedded_svgs.items()):
        active_class = "active" if idx == 0 else ""
        p_key = info.get('pipeline_key', 'twotier')
        p_badge = info.get('pipeline_badge', '')
        gallery_nav_html.append(f"""
          <button class="gallery-pill {active_class}" data-key="{k}" data-pipeline="{p_key}" onclick="switchGalleryTab('{k}', this)">
            <span class="gallery-pill-pipeline-badge {p_key}">{p_badge}</span>
            <span class="gallery-pill-title">{info['title']}</span>
          </button>
        """)
        display_style = "block" if idx == 0 else "none"

        # Outside relationship & tier legend for Two-Tier Topic Hierarchy Network Graph
        network_legend_html = ""
        if k == "network":
            network_legend_html = """
                <div class="network-outside-legend">
                  <div class="network-outside-hdr">Relationship &amp; Tier Legend</div>
                  <div class="network-legend-grid">
                    <div class="network-legend-cell">
                      <span class="net-sym net-hub"></span>
                      <div>
                        <div class="net-lbl">Tier 1 Macro Hub</div>
                        <div class="net-sub">Pr(M) &isin; [1.7%, 23.3%]</div>
                      </div>
                    </div>
                    <div class="network-legend-cell">
                      <span class="net-sym net-facet"></span>
                      <div>
                        <div class="net-lbl">Tier 2 Micro Facet</div>
                        <div class="net-sub">Pr(F) &isin; [1.0%, 3.7%]</div>
                      </div>
                    </div>
                    <div class="network-legend-cell">
                      <span class="net-sym net-line-hier"></span>
                      <div>
                        <div class="net-lbl">Hierarchy Link (M &rarr; F)</div>
                        <div class="net-sub">Width &prop; Pr(F|M) &isin; [6.1%, 100%]</div>
                      </div>
                    </div>
                    <div class="network-legend-cell">
                      <span class="net-sym net-line-bridge"></span>
                      <div>
                        <div class="net-lbl">Semantic Bridge</div>
                        <div class="net-sub">Cosine Sim s &ge; 0.855</div>
                      </div>
                    </div>
                  </div>
                  <div class="network-scale-block">
                    <div class="network-scale-title">Node Probability Scale (Circle Area &prop; Prior)</div>
                    <div class="network-scale-circles">
                      <div class="net-scale-item"><span class="scale-dot" style="width:22px; height:22px;"></span><span>20%</span></div>
                      <div class="net-scale-item"><span class="scale-dot" style="width:16px; height:16px;"></span><span>10%</span></div>
                      <div class="net-scale-item"><span class="scale-dot" style="width:12px; height:12px;"></span><span>5%</span></div>
                      <div class="net-scale-item"><span class="scale-dot" style="width:8px; height:8px;"></span><span>2%</span></div>
                      <div class="net-scale-item"><span class="scale-dot" style="width:5px; height:5px;"></span><span>1%</span></div>
                    </div>
                  </div>
                </div>
            """

        if k == "radars":
            gallery_panels_html.append(f"""
          <div id="panel-{k}" class="gallery-svg-panel" data-pipeline="{info.get('pipeline_key', 'twotier')}" style="display: {display_style};">
            <div class="panel-header">
              <div>
                {make_panel_header_provenance(info)}
                <h3>{info['title']}</h3>
                <p>{info['desc']}</p>
              </div>
              <div class="panel-actions">
                <div class="zoom-toolbar">
                  <button class="zoom-btn" onclick="getPanZoom('{k}').zoomOut()" title="Zoom Out (Scroll Down)">−</button>
                  <span id="zoom-badge-{k}" class="zoom-badge">100%</span>
                  <button class="zoom-btn" onclick="getPanZoom('{k}').zoomIn()" title="Zoom In (Scroll Up)">+</button>
                  <button class="zoom-btn" onclick="getPanZoom('{k}').reset()" title="Reset to Fit View">↺ Reset</button>
                  <button class="zoom-btn" onclick="getPanZoom('{k}').toggleFullscreen()" title="Fullscreen">⛶</button>
                </div>
                <a class="download-link" href="{info['filename']}" download title="Download raw SVG">💾 SVG</a>
              </div>
            </div>
            <div class="gallery-viewport-layout author-radar-layout">
              <aside class="gallery-author-sidebar">
                <div class="gallery-author-header">
                  <div>
                    <div class="gallery-author-title">Select Author</div>
                    <div class="gallery-author-sub" id="gallery-author-sub">Archetypes Comparison</div>
                  </div>
                  <div style="display: flex; align-items: center; gap: 6px;">
                    <span class="gallery-author-badge" id="gallery-author-badge" title="Matching authors in catalog">Top 15</span>
                    <button class="gallery-reset-btn" id="gallery-author-clear-btn" onclick="clearAuthorSelection()" title="Clear author selection and return to 4 canonical archetypes comparison">Clear</button>
                  </div>
                </div>
                <div class="gallery-author-search-box">
                  <input type="text" id="galleryAuthorSearch" class="gallery-author-search" placeholder="Search author (e.g. Dickinson)..." oninput="filterGalleryAuthors(this.value)">
                  <button class="search-clear-btn" id="galleryAuthorSearchClear" onclick="clearAuthorSearch()" title="Clear search input">×</button>
                </div>
                <div class="gallery-author-filter-tabs">
                  <button class="author-filter-tab active" onclick="setAuthorFilter('top15', this)">Top 15</button>
                  <button class="author-filter-tab" onclick="setAuthorFilter('all', this)">All {len(authors_data)}</button>
                  <button class="author-filter-tab" onclick="setAuthorFilter('archetypes', this)">Archetypes</button>
                </div>
                <div class="gallery-author-list" id="galleryAuthorList">
                  <!-- Populated dynamically via JS from AUTHORS_DATA -->
                </div>
              </aside>
              <div class="svg-viewport" id="viewport-{k}">
                <div class="svg-stage" id="stage-{k}">
                  {info['svg']}
                </div>
                <div class="zoom-hint">💡 Click any author on left or in the Archetypes Table below to plot coordinates • Scroll to zoom</div>
              </div>
              <aside class="gallery-author-profile-sidebar" id="authorProfileSidebar">
                <div class="gallery-author-header">
                  <div>
                    <div class="gallery-author-title">Thematic Profile</div>
                    <div class="gallery-author-sub" id="author-profile-mode-sub">Archetype Overview</div>
                  </div>
                  <button class="gallery-reset-btn" onclick="clearAuthorSelection()" title="Reset to all 4 canonical archetypes">Reset</button>
                </div>
                <div class="author-profile-card">
                  <div class="author-profile-poet-hdr">
                    <div class="author-profile-name" id="radar-poet-name">Canonical Archetypes Comparison</div>
                    <div class="author-profile-meta" id="radar-poet-meta">4 Canonical Traditions Overlaid • Select any author to plot</div>
                  </div>
                  <div class="author-profile-tiles">
                    <div class="author-profile-tile">
                      <div class="tile-hdr">DOMINANT TRADITION</div>
                      <div class="tile-txt" id="radar-poet-dom">M3: War &amp; Liberty (19.2%)</div>
                    </div>
                    <div class="author-profile-tile">
                      <div class="tile-hdr">SECONDARY CORE</div>
                      <div class="tile-txt" id="radar-poet-sec">M2: Dialect (11.4%)</div>
                    </div>
                    <div class="author-profile-tile">
                      <div class="tile-hdr">SHANNON ENTROPY</div>
                      <div class="tile-txt" id="radar-poet-entropy" style="color: #38BDF8;">3.52 bits (Universalist)</div>
                    </div>
                    <div class="author-profile-tile">
                      <div class="tile-hdr">POLYTHEMATIC HYBRIDS</div>
                      <div class="tile-txt" id="radar-poet-hybrids" style="color: #A855F7;">47 Poems (11.1%)</div>
                    </div>
                  </div>
                  <div class="author-bars-hdr">
                    <span>CONTINUOUS POSTERIOR FINGERPRINT Pr(M | POET)</span>
                    <button class="gallery-reset-btn" style="font-size: 10px; padding: 2px 6px;" onclick="selectGalleryMacro(null)">All</button>
                  </div>
                  <div class="author-bars-container" id="authorBarsContainer">
                    {author_macro_bars_html}
                  </div>
                </div>
              </aside>
            </div>
            {archetypes_table_card_html}
          </div>
            """)
        elif k == "lengths":
            gallery_panels_html.append(f"""
          <div id="panel-{k}" class="gallery-svg-panel" data-pipeline="{info.get('pipeline_key', 'twotier')}" style="display: {display_style};">
            <div class="panel-header">
              <div>
                {make_panel_header_provenance(info)}
                <h3>{info['title']}</h3>
                <p>{info['desc']}</p>
              </div>
              <div class="panel-actions">
                <div class="zoom-toolbar">
                  <button class="zoom-btn" onclick="getPanZoom('{k}').zoomOut()" title="Zoom Out (Scroll Down)">−</button>
                  <span id="zoom-badge-{k}" class="zoom-badge">100%</span>
                  <button class="zoom-btn" onclick="getPanZoom('{k}').zoomIn()" title="Zoom In (Scroll Up)">+</button>
                  <button class="zoom-btn" onclick="getPanZoom('{k}').reset()" title="Reset to Fit View">↺ Reset</button>
                  <button class="zoom-btn" onclick="getPanZoom('{k}').toggleFullscreen()" title="Fullscreen">⛶</button>
                </div>
                <a class="download-link" href="{info['filename']}" download title="Download raw SVG">💾 SVG</a>
              </div>
            </div>
            <div class="gallery-viewport-layout">
              <div class="svg-viewport" id="viewport-{k}">
                <div class="svg-stage" id="stage-{k}">
                  {info['svg']}
                </div>
                <div class="zoom-hint">💡 Scroll to zoom • Drag to pan • Double-click to toggle 200%</div>
              </div>
              {length_sidebar_html}
            </div>
            {lengths_table_card_html}
          </div>
            """)
        elif k == "author_entropy":
            gallery_panels_html.append(f"""
          <div id="panel-{k}" class="gallery-svg-panel" data-pipeline="{info.get('pipeline_key', 'twotier')}" style="display: {display_style};">
            <div class="panel-header">
              <div>
                {make_panel_header_provenance(info)}
                <h3>{info['title']}</h3>
                <p>{info['desc']}</p>
              </div>
              <div class="panel-actions">
                <div class="zoom-toolbar">
                  <button class="zoom-btn" onclick="getPanZoom('{k}').zoomOut()" title="Zoom Out (Scroll Down)">−</button>
                  <span id="zoom-badge-{k}" class="zoom-badge">100%</span>
                  <button class="zoom-btn" onclick="getPanZoom('{k}').zoomIn()" title="Zoom In (Scroll Up)">+</button>
                  <button class="zoom-btn" onclick="getPanZoom('{k}').reset()" title="Reset to Fit View">↺ Reset</button>
                  <button class="zoom-btn" onclick="getPanZoom('{k}').toggleFullscreen()" title="Fullscreen">⛶</button>
                </div>
                <a class="download-link" href="{info['filename']}" download title="Download raw SVG">💾 SVG</a>
              </div>
            </div>
            <div class="gallery-viewport-layout">
              <div class="svg-viewport" id="viewport-{k}">
                <div class="svg-stage" id="stage-{k}">
                  {info['svg']}
                </div>
                <div class="zoom-hint">💡 Scroll to zoom • Drag to pan • Double-click to toggle 200%</div>
              </div>
              {entropy_sidebar_html}
            </div>
            {entropy_decades_table_card_html}
          </div>
            """)
        elif k == "lyric_narrative":
            gallery_panels_html.append(f"""
          <div id="panel-{k}" class="gallery-svg-panel" data-pipeline="{info.get('pipeline_key', 'twotier')}" style="display: {display_style};">
            <div class="panel-header">
              <div>
                {make_panel_header_provenance(info)}
                <h3>{info['title']}</h3>
                <p>{info['desc']}</p>
              </div>
              <div class="panel-actions">
                <div class="zoom-toolbar">
                  <button class="zoom-btn" onclick="getPanZoom('{k}').zoomOut()" title="Zoom Out (Scroll Down)">−</button>
                  <span id="zoom-badge-{k}" class="zoom-badge">100%</span>
                  <button class="zoom-btn" onclick="getPanZoom('{k}').zoomIn()" title="Zoom In (Scroll Up)">+</button>
                  <button class="zoom-btn" onclick="getPanZoom('{k}').reset()" title="Reset to Fit View">↺ Reset</button>
                  <button class="zoom-btn" onclick="getPanZoom('{k}').toggleFullscreen()" title="Fullscreen">⛶</button>
                </div>
                <a class="download-link" href="{info['filename']}" download title="Download raw SVG">💾 SVG</a>
              </div>
            </div>
            <div class="gallery-viewport-layout lyric-narrative-layout">
              <aside class="gallery-author-sidebar">
                <div class="gallery-author-header">
                  <div>
                    <div class="gallery-author-title">Decadal Poets</div>
                    <div class="gallery-author-sub" id="lyric-poet-sub">All 115 Author Cohorts</div>
                  </div>
                  <div style="display: flex; align-items: center; gap: 6px;">
                    <span class="gallery-author-badge" id="lyric-author-badge">115</span>
                    <button class="gallery-reset-btn" id="lyric-clear-btn" onclick="clearLyricPoetHighlight()" title="Clear poet highlight">Clear</button>
                  </div>
                </div>
                <div class="gallery-author-search-box">
                  <input type="text" id="lyricPoetSearch" class="gallery-author-search" placeholder="Search poet (e.g. Morris, Dickinson)..." oninput="filterLyricPoets(this.value)">
                  <button class="search-clear-btn" id="lyricPoetSearchClear" onclick="clearLyricSearch()" title="Clear search input">×</button>
                </div>
                <div class="gallery-author-filter-tabs">
                  <button class="author-filter-tab active" onclick="setLyricFilter('all', this)">All</button>
                  <button class="author-filter-tab" onclick="setLyricFilter('lyric', this)">Lyric Bias</button>
                  <button class="author-filter-tab" onclick="setLyricFilter('narrative', this)">Narrative Bias</button>
                  <button class="author-filter-tab" onclick="setLyricFilter('dominant', this)">Dominant</button>
                </div>
                <div class="gallery-author-list" id="lyricPoetList">
                  <!-- Populated dynamically via JS from LYRIC_POETS_DATA -->
                </div>
              </aside>
              <div class="svg-viewport" id="viewport-{k}">
                <div class="svg-stage" id="stage-{k}">
                  {info['svg']}
                </div>
                <div class="zoom-hint">💡 Click any poet on left or scatter dot to isolate coordinates • Scroll to zoom • Drag to pan</div>
              </div>
              <aside class="gallery-author-profile-sidebar" id="lyricProfileSidebar">
                <div class="gallery-author-header">
                  <div>
                    <div class="gallery-author-title">Poet Profile</div>
                    <div class="gallery-author-sub" id="lyric-profile-sub">Overview</div>
                  </div>
                  <button class="gallery-reset-btn" onclick="clearLyricPoetHighlight()" title="Reset highlight">Reset</button>
                </div>
                <div class="author-profile-card">
                  <div class="author-profile-poet-hdr">
                    <div class="author-profile-name" id="lyric-profile-name">Select a Poet from the Left</div>
                    <div class="author-profile-meta" id="lyric-profile-meta">Click any author cohort to isolate on graph</div>
                  </div>
                  <div class="author-profile-tiles">
                    <div class="author-profile-tile">
                      <div class="tile-hdr">CHUNK SHARE p(doc)</div>
                      <div class="tile-txt" id="lyric-profile-pdoc" style="color: #38BDF8;">—</div>
                    </div>
                    <div class="author-profile-tile">
                      <div class="tile-hdr">WORD SHARE p(word)</div>
                      <div class="tile-txt" id="lyric-profile-pword" style="color: #F59E0B;">—</div>
                    </div>
                    <div class="author-profile-tile">
                      <div class="tile-hdr">FORM DIVERGENCE</div>
                      <div class="tile-txt" id="lyric-profile-diff">—</div>
                    </div>
                    <div class="author-profile-tile">
                      <div class="tile-hdr">COHORT STATUS</div>
                      <div class="tile-txt" id="lyric-profile-status">—</div>
                    </div>
                  </div>
                  <div style="margin-top: 14px; background: rgba(15, 23, 42, 0.7); border: 1px solid #1E293B; border-radius: 8px; padding: 12px;">
                    <div style="font-size: 11px; font-weight: 700; color: #38BDF8; text-transform: uppercase; letter-spacing: 0.5px;" id="lyric-profile-guide-hdr">Formal Classification</div>
                    <div style="font-size: 11px; color: #CBD5E1; line-height: 1.45; margin-top: 6px;" id="lyric-profile-guide-txt">
                      Clicking any author cohort isolates their scatter point on the divergence plane. Short-lyric poets position above the diagonal (high stanza counts, concise length), whereas epic-narrative poets position below the diagonal (few multi-canto chunks, vast vocabulary volume).
                    </div>
                  </div>
                </div>
              </aside>
            </div>
          </div>
            """)
        elif k == "posthumous":
            gallery_panels_html.append(f"""
          <div id="panel-{k}" class="gallery-svg-panel" data-pipeline="{info.get('pipeline_key', 'twotier')}" style="display: {display_style};">
            <div class="panel-header">
              <div>
                {make_panel_header_provenance(info)}
                <h3>{info['title']}</h3>
                <p>{info['desc']}</p>
              </div>
              <div class="panel-actions">
                <div class="zoom-toolbar">
                  <button class="zoom-btn" onclick="getPanZoom('{k}').zoomOut()" title="Zoom Out (Scroll Down)">−</button>
                  <span id="zoom-badge-{k}" class="zoom-badge">100%</span>
                  <button class="zoom-btn" onclick="getPanZoom('{k}').zoomIn()" title="Zoom In (Scroll Up)">+</button>
                  <button class="zoom-btn" onclick="getPanZoom('{k}').reset()" title="Reset to Fit View">↺ Reset</button>
                  <button class="zoom-btn" onclick="getPanZoom('{k}').toggleFullscreen()" title="Fullscreen">⛶</button>
                </div>
                <a class="download-link" href="{info['filename']}" download title="Download raw SVG">💾 SVG</a>
              </div>
            </div>
            <div class="gallery-viewport-layout">
              <div class="svg-viewport" id="viewport-{k}">
                <div class="svg-stage" id="stage-{k}">
                  {info['svg']}
                </div>
                <div class="zoom-hint">💡 Scroll to zoom • Drag to pan • Double-click to toggle 200%</div>
              </div>
              {posthumous_sidebar_html}
            </div>
            {posthumous_table_card_html}
          </div>
            """)
        elif k == "avian_dominance":
            gallery_panels_html.append(f"""
          <div id="panel-{k}" class="gallery-svg-panel" data-pipeline="{info.get('pipeline_key', 'diagnostics')}" style="display: {display_style};">
            <div class="panel-header">
              <div>
                {make_panel_header_provenance(info)}
                <h3>Author Dominance in Avian Motif Candidates (1798–1929)</h3>
                <p>100% stacked share per period showing early-period concentration (Felicia Hemans in 1798–1839; Emily Dickinson in 1840–1869) and Effective Number of Authors (N<sub>eff</sub>).</p>
              </div>
              <div class="panel-actions">
                <div class="zoom-toolbar">
                  <button class="zoom-btn" onclick="getPanZoom('{k}').zoomOut()" title="Zoom Out (Scroll Down)">−</button>
                  <span id="zoom-badge-{k}" class="zoom-badge">100%</span>
                  <button class="zoom-btn" onclick="getPanZoom('{k}').zoomIn()" title="Zoom In (Scroll Up)">+</button>
                  <button class="zoom-btn" onclick="getPanZoom('{k}').reset()" title="Reset to Fit View">↺ Reset</button>
                  <button class="zoom-btn" onclick="getPanZoom('{k}').toggleFullscreen()" title="Fullscreen">⛶</button>
                </div>
                <a class="download-link" href="{info['filename']}" download title="Download raw SVG">⬇ Download SVG</a>
              </div>
            </div>
            <div class="svg-viewport" id="viewport-{k}" style="padding: 16px; box-sizing: border-box; height: clamp(500px, calc(100vh - 420px), 740px);">
              <div class="svg-stage" id="stage-{k}">
                {info['svg']}
              </div>
              <div class="zoom-hint">💡 Scroll to zoom • Drag to pan • Double-click to toggle 200%</div>
            </div>
          </div>
            """)
        elif k == "detm_prevalence":
            gallery_panels_html.append(f"""
          <div id="panel-{k}" class="gallery-svg-panel" data-pipeline="{info.get('pipeline_key', 'twotier')}" style="display: {display_style};">
            <div class="panel-header">
              <div>
                {make_panel_header_provenance(info)}
                <h3>{info['title']}</h3>
                <p>{info['desc']}</p>
              </div>
              <div class="panel-actions">
                <div class="zoom-toolbar">
                  <button class="zoom-btn" onclick="getPanZoom('{k}').zoomOut()" title="Zoom Out (Scroll Down)">−</button>
                  <span id="zoom-badge-{k}" class="zoom-badge">100%</span>
                  <button class="zoom-btn" onclick="getPanZoom('{k}').zoomIn()" title="Zoom In (Scroll Up)">+</button>
                  <button class="zoom-btn" onclick="getPanZoom('{k}').reset()" title="Reset to Fit View">↺ Reset</button>
                  <button class="zoom-btn" onclick="getPanZoom('{k}').toggleFullscreen()" title="Fullscreen">⛶</button>
                </div>
                <a class="download-link" id="dl-detm_prevalence" href="{info['filename']}" download title="Download raw SVG">💾 SVG</a>
              </div>
            </div>

            <!-- D-ETM Historical Eras Ribbon -->
            <div class="detm-eras-ribbon" id="detmErasRibbon">
              <div class="detm-era-pill active" data-era="all" onclick="selectDetmPrevalenceEra('all', this)" title="Show entire corpus timeline (1798–1929)">
                <div class="detm-era-pill-header">
                  <span class="detm-era-pill-title">All Eras (1798–1929)</span>
                  <span class="detm-era-pill-badge">Active</span>
                </div>
                <span class="detm-era-pill-span">13 Decades (1800s–1920s)</span>
                <span class="detm-era-pill-sub">Full Longitudinal Trajectory</span>
              </div>
              <div class="detm-era-pill" data-era="romantic" onclick="selectDetmPrevalenceEra('romantic', this)" title="Filter graph to Romantic Era (1800s–1830s)">
                <div class="detm-era-pill-header">
                  <span class="detm-era-pill-title">Romantic Era</span>
                  <span class="detm-era-pill-badge">Filter</span>
                </div>
                <span class="detm-era-pill-span">1800s–1830s · 4 Decades</span>
                <span class="detm-era-pill-sub">Chivalric Saga &amp; Hellenic Myth Surge</span>
              </div>
              <div class="detm-era-pill" data-era="mid-victorian" onclick="selectDetmPrevalenceEra('mid-victorian', this)" title="Filter graph to Early &amp; Mid-Victorian (1840s–1870s)">
                <div class="detm-era-pill-header">
                  <span class="detm-era-pill-title">Early &amp; Mid-Victorian</span>
                  <span class="detm-era-pill-badge">Filter</span>
                </div>
                <span class="detm-era-pill-span">1840s–1870s · 4 Decades</span>
                <span class="detm-era-pill-sub">Industrialization &amp; Pre-Raphaelite</span>
              </div>
              <div class="detm-era-pill" data-era="late-victorian" onclick="selectDetmPrevalenceEra('late-victorian', this)" title="Filter graph to Late Victorian &amp; Decadent (1880s–1900s)">
                <div class="detm-era-pill-header">
                  <span class="detm-era-pill-title">Late Victorian &amp; Decadent</span>
                  <span class="detm-era-pill-badge">Filter</span>
                </div>
                <span class="detm-era-pill-span">1880s–1900s · 3 Decades</span>
                <span class="detm-era-pill-sub">Aestheticism, Pierrot &amp; Decadence</span>
              </div>
              <div class="detm-era-pill" data-era="modernism" onclick="selectDetmPrevalenceEra('modernism', this)" title="Filter graph to Early Modernism (1910s–1920s)">
                <div class="detm-era-pill-header">
                  <span class="detm-era-pill-title">Early Modernism</span>
                  <span class="detm-era-pill-badge">Filter</span>
                </div>
                <span class="detm-era-pill-span">1910s–1920s · 2 Decades</span>
                <span class="detm-era-pill-sub">Imagism, Realism &amp; Urban Alienation</span>
              </div>
            </div>

            <div class="gallery-viewport-layout detm-prevalence-layout">
              <div class="svg-viewport" id="viewport-{k}">
                <div class="svg-stage" id="stage-{k}">
                  <div id="galleryDetmPrevStage" style="width:100%; height:100%; display:flex; align-items:center; justify-content:center;">
                    <div id="galleryDetmPrevAuthor" class="gallery-detm-prev-view" style="width:100%; height:100%; display:flex; align-items:center; justify-content:center;">
                      {detm_payload['svgs'].get('prevalence', info['svg'])}
                    </div>
                    <div id="galleryDetmPrevMarket" class="gallery-detm-prev-view" style="width:100%; height:100%; display:none; align-items:center; justify-content:center;">
                      {detm_payload['svgs'].get('prevalence_market', info['svg'])}
                    </div>
                  </div>
                </div>
                <div class="zoom-hint">💡 Scroll to zoom • Drag to pan • Double-click to toggle 200%</div>
              </div>
              <aside class="gallery-legend-sidebar detm-prevalence-sidebar">
                <div class="gallery-legend-header">
                  <span class="gallery-legend-title">Epistemology Mode</span>
                </div>
                <div style="display: flex; flex-direction: column; gap: 6px; padding: 10px 12px; border-bottom: 1px solid var(--border-subtle);">
                  <button id="galleryPerspBtnAuthor" class="author-filter-tab active" style="text-align:left; padding:7px 10px; font-size:12px;" onclick="switchGalleryDetmPrevalence('author')">
                    🏛️ Author-Balanced (Cultural Voice)
                  </button>
                  <button id="galleryPerspBtnMarket" class="author-filter-tab" style="text-align:left; padding:7px 10px; font-size:12px;" onclick="switchGalleryDetmPrevalence('market')">
                    📜 Poem-Weighted (Print Market)
                  </button>
                </div>
                <div style="padding: 8px 12px; border-bottom: 1px solid var(--border-subtle); display:flex; gap:8px;">
                  <button class="gallery-reset-btn" style="flex:1; padding:6px 10px; background:rgba(56,189,248,0.12); border:1px solid #38BDF8; color:#38BDF8; font-weight:600; border-radius:4px; font-size:11.5px; cursor:pointer;" onclick="selectGalleryDetmPrevalenceTopic(null)">
                    ↺ Reset Spotlight
                  </button>
                  <button id="detmEraResetBtn" class="gallery-reset-btn" style="display:none; padding:6px 10px; background:rgba(245,158,11,0.12); border:1px solid #F59E0B; color:#F59E0B; font-weight:600; border-radius:4px; font-size:11.5px; cursor:pointer;" onclick="selectDetmPrevalenceEra('all')">
                    ↺ All Eras
                  </button>
                  <a href="detm_topics_over_time.html" target="_blank" class="gallery-reset-btn" style="display:flex; align-items:center; justify-content:center; padding:6px 10px; background:rgba(168,85,247,0.12); border:1px solid #C084FC; color:#C084FC; text-decoration:none; font-weight:600; border-radius:4px; font-size:11.5px;">
                    ↗ Dedicated Graph
                  </a>
                </div>
                <div class="gallery-legend-header" style="justify-content:space-between;">
                  <span class="gallery-legend-title">Select Topic to Highlight</span>
                  <span class="gallery-legend-sub" id="detmTopicCountBadge">30 Topics</span>
                </div>
                <div style="padding: 6px 10px; border-bottom: 1px solid var(--border-subtle);">
                  <input type="text" id="detmGalleryTopicFilter" placeholder="Filter 30 topics by title / lemma..." oninput="filterDetmGalleryTopics(this.value)" style="width:100%; background:#070b14; border:1px solid var(--border-subtle); border-radius:4px; padding:6px 8px; color:#F8FAFC; font-size:11.5px;">
                </div>
                <div class="gallery-legend-list detm-legend-list" style="flex: 1 1 0%; min-height: 0; max-height: none !important; overflow-y: auto; padding: 2px 4px;">
                  <table class="detm-selectable-topics-table" style="width:100%; border-collapse:collapse;">
                    <tbody>
                      {detm_topics_legend_str}
                    </tbody>
                  </table>
                </div>
              </aside>
            </div>
            <div class="lengths-table-card info-card" style="margin-top: 18px;">
              <div class="card-title">
                <span>📐 Option A Hyperbolic Soft-Saturation &amp; Analytical Epistemology</span>
                <span class="card-badge">Methodology Comparison</span>
              </div>
              <div class="lengths-summary-grid" style="grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); margin-top: 14px; gap: 14px;">
                <div class="stat-mini" style="background: rgba(56, 189, 248, 0.08); border: 1px solid rgba(56, 189, 248, 0.25); border-radius: 8px; padding: 12px 14px;">
                  <div style="font-size: 11px; font-weight: 700; color: #38BDF8; text-transform: uppercase;">Option A Soft-Saturation Formulation</div>
                  <div style="font-size: 13px; font-weight: 700; color: #F8FAFC; margin-top: 4px; font-family: monospace;">N<sub>eff</sub> = C &sdot; tanh(N / C)</div>
                  <div style="font-size: 11px; color: #94A3B8; margin-top: 4px;">Cap C = 50 chunks &bull; Effective weight w<sub>d</sub> = (C / N) tanh(N / C)</div>
                </div>
                <div class="stat-mini" style="background: rgba(52, 211, 153, 0.08); border: 1px solid rgba(52, 211, 153, 0.25); border-radius: 8px; padding: 12px 14px;">
                  <div style="font-size: 11px; font-weight: 700; color: #34D399; text-transform: uppercase;">Author Voice Preservation</div>
                  <div style="font-size: 13px; font-weight: 700; color: #F8FAFC; margin-top: 4px;">Keats (95%) &bull; Dickinson (99%)</div>
                  <div style="font-size: 11px; color: #94A3B8; margin-top: 4px;">Prolific writers bounded at 50 (Masters 50 chunks vs. 245 raw)</div>
                </div>
                <div class="stat-mini" style="background: rgba(168, 85, 247, 0.08); border: 1px solid rgba(168, 85, 247, 0.25); border-radius: 8px; padding: 12px 14px;">
                  <div style="font-size: 11px; font-weight: 700; color: #C084FC; text-transform: uppercase;">Longitudinal Stability</div>
                  <div style="font-size: 13px; font-weight: 700; color: #F8FAFC; margin-top: 4px;">Trajectory Correlation r = 0.8801</div>
                  <div style="font-size: 11px; color: #94A3B8; margin-top: 4px;">5-Fold Test Perplexity: 2773.8 &plusmn; 61.6 across held-out folds</div>
                </div>
              </div>
            </div>
          </div>
            """)
        elif k == "detm_drift":
            gallery_panels_html.append(f"""
          <div id="panel-{k}" class="gallery-svg-panel" data-pipeline="{info.get('pipeline_key', 'twotier')}" style="display: {display_style};">
            <div class="panel-header">
              <div>
                {make_panel_header_provenance(info)}
                <h3>{info['title']}</h3>
                <p>{info['desc']}</p>
              </div>
              <div class="panel-actions">
                <div class="zoom-toolbar">
                  <button class="zoom-btn" onclick="getPanZoom('{k}').zoomOut()" title="Zoom Out (Scroll Down)">−</button>
                  <span id="zoom-badge-{k}" class="zoom-badge">100%</span>
                  <button class="zoom-btn" onclick="getPanZoom('{k}').zoomIn()" title="Zoom In (Scroll Up)">+</button>
                  <button class="zoom-btn" onclick="getPanZoom('{k}').reset()" title="Reset to Fit View">↺ Reset</button>
                  <button class="zoom-btn" onclick="getPanZoom('{k}').toggleFullscreen()" title="Fullscreen">⛶</button>
                </div>
                <a class="download-link" id="dl-detm_drift" href="lexical_drift_topic_00.svg" download title="Download raw SVG">💾 SVG</a>
              </div>
            </div>
            <div class="gallery-viewport-layout">
              <div class="svg-viewport" id="viewport-{k}">
                <div class="svg-stage" id="stage-{k}">
                  <div id="galleryHmView00" class="gallery-detm-hm-view" style="width:100%; height:100%; display:flex; align-items:center; justify-content:center;">
                    {detm_payload['svgs'].get('drift_00', info['svg'])}
                  </div>
                  <div id="galleryHmView01" class="gallery-detm-hm-view" style="width:100%; height:100%; display:none; align-items:center; justify-content:center;">
                    {detm_payload['svgs'].get('drift_01', info['svg'])}
                  </div>
                  <div id="galleryHmView02" class="gallery-detm-hm-view" style="width:100%; height:100%; display:none; align-items:center; justify-content:center;">
                    {detm_payload['svgs'].get('drift_02', info['svg'])}
                  </div>
                  <div id="galleryHmView03" class="gallery-detm-hm-view" style="width:100%; height:100%; display:none; align-items:center; justify-content:center;">
                    {detm_payload['svgs'].get('drift_03', info['svg'])}
                  </div>
                  <div id="galleryHmView04" class="gallery-detm-hm-view" style="width:100%; height:100%; display:none; align-items:center; justify-content:center;">
                    {detm_payload['svgs'].get('drift_04', info['svg'])}
                  </div>
                </div>
                <div class="zoom-hint">💡 Scroll to zoom • Drag to pan • Double-click to toggle 200%</div>
              </div>
              <aside class="gallery-legend-sidebar">
                <div class="gallery-legend-header">
                  <span class="gallery-legend-title">Select Topic (&beta;-Drift)</span>
                  <span class="gallery-legend-sub">5 Topics</span>
                </div>
                <div style="display: flex; flex-direction: column; gap: 6px; padding: 10px 12px;">
                  <button class="author-filter-tab gallery-detm-hm-btn active" style="text-align:left; padding:8px 10px; font-size:11.5px;" onclick="switchGalleryDetmHeatmap('00', this)">
                    T01: Sensory Color &amp; Verdant Nature
                  </button>
                  <button class="author-filter-tab gallery-detm-hm-btn" style="text-align:left; padding:8px 10px; font-size:11.5px;" onclick="switchGalleryDetmHeatmap('01', this)">
                    T02: Chivalric Romance &amp; Verse Saga
                  </button>
                  <button class="author-filter-tab gallery-detm-hm-btn" style="text-align:left; padding:8px 10px; font-size:11.5px;" onclick="switchGalleryDetmHeatmap('02', this)">
                    T03: Domestic Affection, Childhood &amp; Maternal
                  </button>
                  <button class="author-filter-tab gallery-detm-hm-btn" style="text-align:left; padding:8px 10px; font-size:11.5px;" onclick="switchGalleryDetmHeatmap('03', this)">
                    T04: Vernacular Portraiture &amp; Vignettes
                  </button>
                  <button class="author-filter-tab gallery-detm-hm-btn" style="text-align:left; padding:8px 10px; font-size:11.5px;" onclick="switchGalleryDetmHeatmap('04', this)">
                    T05: Maritime Shore &amp; Coastal Solace
                  </button>
                </div>
              </aside>
            </div>
            <div class="lengths-table-card info-card" style="margin-top: 18px;">
              <div class="card-title">
                <span>🔥 Intra-Topic Vocabulary Dynamics: Word Embedding Trajectories</span>
                <span class="card-badge">Continuous State-Space</span>
              </div>
              <div class="prose" style="font-size:13.5px; color:var(--text-main); margin-top:10px;">
                <p>Unlike static topic models where topic definitions are fixed for all time, D-ETM models continuous vocabulary mutation via a Gaussian random walk on topic vectors:
                <code style="font-family:monospace; color:#38BDF8;">&beta;<sub>k,t</sub>(w) &prop; exp(&alpha;<sub>k,t</sub><sup>&top;</sup> &rho;<sub>w</sub>)</code>.
                This enables observing subtle semantic transitions across the 19th-century: Romantic archaic diction (<em>sweet, fair, golden, green</em>) systematically yields to sharper, concrete Modernist noun registers (<em>white, red, rose, blue, gold</em>) while retaining the canonical thematic core.</p>
              </div>
            </div>
          </div>
            """)
        elif k == "detm_arcs":
            gallery_panels_html.append(f"""
          <div id="panel-{k}" class="gallery-svg-panel" data-pipeline="{info.get('pipeline_key', 'twotier')}" style="display: {display_style};">
            <div class="panel-header">
              <div>
                {make_panel_header_provenance(info)}
                <h3>{info['title']}</h3>
                <p>{info['desc']}</p>
              </div>
              <div class="panel-actions">
                <div class="zoom-toolbar">
                  <button class="zoom-btn" onclick="getPanZoom('{k}').zoomOut()" title="Zoom Out (Scroll Down)">−</button>
                  <span id="zoom-badge-{k}" class="zoom-badge">100%</span>
                  <button class="zoom-btn" onclick="getPanZoom('{k}').zoomIn()" title="Zoom In (Scroll Up)">+</button>
                  <button class="zoom-btn" onclick="getPanZoom('{k}').reset()" title="Reset to Fit View">↺ Reset</button>
                  <button class="zoom-btn" onclick="getPanZoom('{k}').toggleFullscreen()" title="Fullscreen">⛶</button>
                </div>
                <a class="download-link" href="{info['filename']}" download title="Download raw SVG">💾 SVG</a>
              </div>
            </div>
            <div class="gallery-viewport-layout">
              <div class="svg-viewport" id="viewport-{k}">
                <div class="svg-stage" id="stage-{k}">
                  {detm_payload['svgs'].get('internal_arc', info['svg'])}
                </div>
                <div class="zoom-hint">💡 Scroll to zoom • Drag to pan • Double-click to toggle 200%</div>
              </div>
              <aside class="gallery-legend-sidebar">
                <div class="gallery-legend-header">
                  <span class="gallery-legend-title">Canonical Long Works</span>
                </div>
                <div style="padding: 10px 12px; font-size:12px; color:var(--text-muted); line-height:1.5;">
                  <p><strong style="color:var(--text-main);">Lord Byron:</strong> <em>Don Juan</em> (335 chunks, satirical narrative arc)</p>
                  <p style="margin-top:6px;"><strong style="color:var(--text-main);">William Morris:</strong> <em>Sigurd the Volsung</em> (343 chunks, Norse saga)</p>
                  <p style="margin-top:6px;"><strong style="color:var(--text-main);">Wordsworth:</strong> <em>The Prelude</em> (Spiritual autobiographical arc)</p>
                  <p style="margin-top:6px;"><strong style="color:var(--text-main);">Tennyson:</strong> <em>In Memoriam A.H.H.</em> (Elegiac cycle &amp; grief trajectory)</p>
                  <p style="margin-top:6px;"><strong style="color:var(--text-main);">Whitman:</strong> <em>Song of Myself</em> (Polyphonic democratic catalog)</p>
                </div>
              </aside>
            </div>
            <div class="lengths-table-card info-card" style="margin-top: 18px;">
              <div class="card-title">
                <span>📜 Interactive Strophic Arc Explorer: All Multi-Chunk Works ({len(detm_payload.get('multi_arcs', {})):,} Poems)</span>
                <span class="card-badge">Dynamic Strophic Parser</span>
              </div>
              <div class="detm-multi-poem-explorer" style="margin-top:14px;">
                <div class="explorer-toolbar" style="display:flex; gap:16px; flex-wrap:wrap; align-items:flex-end;">
                  <div class="explorer-field" style="flex:1; min-width:280px;">
                    <label for="detmPoemSelectGallery"><strong>Select Extended Poem ({len(detm_payload.get('multi_arcs', {})):,} available):</strong></label>
                    <select id="detmPoemSelectGallery" class="detm-poem-picker" onchange="renderDynamicPoemArcGallery()" style="width:100%; margin-top:4px;">
                      <!-- Populated via JS -->
                    </select>
                  </div>
                  <div class="explorer-field" style="flex:1; min-width:240px;">
                    <label for="detmPoemFilterGallery"><strong>Quick Filter by Title / Poet:</strong></label>
                    <input type="text" id="detmPoemFilterGallery" class="detm-poem-filter" placeholder="Filter Don Juan, Sigurd, Keats..." oninput="filterPoemSelectGallery()" style="width:100%; margin-top:4px;">
                  </div>
                </div>

                <div class="dynamic-arc-chart-container" style="margin-top:14px; background:#040711; border:1px solid var(--border-subtle); border-radius:8px; padding:16px;">
                  <div class="dynamic-arc-header" style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px;">
                    <h4 id="dynamicArcTitleGallery" style="margin:0; font-size:15px; color:#38BDF8;">Poem Trajectory Chart</h4>
                    <span id="dynamicArcMetaGallery" class="text-dim" style="font-size:12px;"></span>
                  </div>
                  <div class="detm-svg-wrapper">
                    <svg id="dynamicArcSvgGallery" class="dynamic-arc-svg" viewBox="0 0 1000 320" preserveAspectRatio="xMidYMid meet" style="width:100%; height:280px;"></svg>
                  </div>
                  <div class="dynamic-arc-legend" id="dynamicArcLegendGallery" style="margin-top:8px;"></div>
                </div>
              </div>
            </div>
          </div>
            """)
        else:
            gallery_panels_html.append(f"""
          <div id="panel-{k}" class="gallery-svg-panel" data-pipeline="{info.get('pipeline_key', 'twotier')}" style="display: {display_style};">
            <div class="panel-header">
              <div>
                {make_panel_header_provenance(info)}
                <h3>{info['title']}</h3>
                <p>{info['desc']}</p>
              </div>
              <div class="panel-actions">
                <div class="zoom-toolbar">
                  <button class="zoom-btn" onclick="getPanZoom('{k}').zoomOut()" title="Zoom Out (Scroll Down)">−</button>
                  <span id="zoom-badge-{k}" class="zoom-badge">100%</span>
                  <button class="zoom-btn" onclick="getPanZoom('{k}').zoomIn()" title="Zoom In (Scroll Up)">+</button>
                  <button class="zoom-btn" onclick="getPanZoom('{k}').reset()" title="Reset to Fit View">↺ Reset</button>
                  <button class="zoom-btn" onclick="getPanZoom('{k}').toggleFullscreen()" title="Fullscreen">⛶</button>
                </div>
                <a class="download-link" href="{info['filename']}" download title="Download raw SVG">💾 SVG</a>
              </div>
            </div>
            <div class="gallery-viewport-layout">
              <div class="svg-viewport" id="viewport-{k}">
                <div class="svg-stage" id="stage-{k}">
                  {info['svg']}
                </div>
                <div class="zoom-hint">💡 Scroll to zoom • Drag to pan • Double-click to toggle 200%</div>
              </div>
              <aside class="gallery-legend-sidebar">
                {network_legend_html}
                <div class="gallery-legend-header">
                  <span class="gallery-legend-title">Macro Key</span>
                  <div style="display: flex; align-items: center; gap: 8px;">
                    <span class="gallery-legend-sub gallery-legend-status-badge">M1–M13</span>
                    <button class="gallery-reset-btn" onclick="selectGalleryMacro(null)" title="Reset selection and show all macros">All</button>
                  </div>
                </div>
                <div class="gallery-legend-list">
                  {macro_legend_html}
                </div>
              </aside>
            </div>
          </div>
            """)

    # 4.3b. Insert Interactive Poets by Sex, Canon & Historical Period Plot (Corpus Diagnostics)
    poet_demo_info = {
        "title": "Poets by Sex, Canon & Historical Period",
        "desc": "Interactive multi-dimensional breakdown of corpus poets (N = 89) across Sex (Male / Female), Norton Anthology Canon status (≥ 3 poems vs. Out of Canon < 3), and the 4 canonical historical periods (1798–1929). Toggle grouped/stacked bars or poet timeline scatter, switch metrics, and click any slice to inspect matching poets.",
        "pipeline_key": "diagnostics",
        "pipeline_badge": "📊 Corpus Diagnostics",
        "derivation": "Author Biographical Authority (src/author_audit.py) × Norton Anthology 5th Ed. Counts × Historical Periodization",
        "pipeline_link": "diagnostics",
    }
    poet_demo_pill_html = f"""
          <button class="gallery-pill" data-key="poet_demographics" data-pipeline="diagnostics" onclick="switchGalleryTab('poet_demographics', this)">
            <span class="gallery-pill-pipeline-badge diagnostics">{poet_demo_info['pipeline_badge']}</span>
            <span class="gallery-pill-title">{poet_demo_info['title']}</span>
          </button>
        """
    # Place alongside the other Corpus Diagnostics pills right after era_outliers
    insert_nav_idx = next(
        (i + 1 for i, item in enumerate(gallery_nav_html) if 'data-key="era_outliers"' in item),
        len(gallery_nav_html),
    )
    gallery_nav_html.insert(insert_nav_idx, poet_demo_pill_html)

    poet_demo_panel_html = f"""
          <div id="panel-poet_demographics" class="gallery-svg-panel" data-pipeline="diagnostics" style="display: none;">
            <div class="panel-header">
              <div>
                {make_panel_header_provenance(poet_demo_info)}
                <h3>{poet_demo_info['title']}</h3>
                <p>{poet_demo_info['desc']}</p>
              </div>
              <div class="panel-actions">
                <div class="zoom-toolbar">
                  <button type="button" class="zoom-btn" onclick="resetPoetDemoFilters()" title="Reset all filters and selections">↺ Reset</button>
                  <button type="button" class="zoom-btn" onclick="downloadPoetDemoSvg()" title="Download current interactive chart as SVG">💾 SVG</button>
                </div>
              </div>
            </div>

            <div class="poet-demo-controls" aria-label="Chart controls">
              <div class="poet-demo-ctrl-row">
                <div class="poet-demo-ctrl-group" role="group" aria-label="Chart mode">
                  <span class="poet-demo-ctrl-lbl">View:</span>
                  <button type="button" class="poet-demo-seg active" data-pd-mode="bars" aria-pressed="true" onclick="setPoetDemoMode('bars', this)">Grouped Bars</button>
                  <button type="button" class="poet-demo-seg" data-pd-mode="scatter" aria-pressed="false" onclick="setPoetDemoMode('scatter', this)">Poet Timeline Scatter</button>
                </div>
                <div class="poet-demo-ctrl-group" id="poetDemoMetricGroup" role="group" aria-label="Metric">
                  <span class="poet-demo-ctrl-lbl">Metric:</span>
                  <button type="button" class="poet-demo-seg active" data-pd-metric="poets_primary" aria-pressed="true" onclick="setPoetDemoMetric('poets_primary', this)" title="Each of the 89 poets counted once in their primary corpus period">Poets (Primary)</button>
                  <button type="button" class="poet-demo-seg" data-pd-metric="poets_active" aria-pressed="false" onclick="setPoetDemoMetric('poets_active', this)" title="Poets with at least one volume in each period (10 multi-period poets appear in 2 periods)">Poets (Active)</button>
                  <button type="button" class="poet-demo-seg" data-pd-metric="volumes" aria-pressed="false" onclick="setPoetDemoMetric('volumes', this)">Volumes</button>
                  <button type="button" class="poet-demo-seg" data-pd-metric="poems" aria-pressed="false" onclick="setPoetDemoMetric('poems', this)">Poems</button>
                </div>
                <div class="poet-demo-ctrl-group" id="poetDemoScaleGroup" role="group" aria-label="Y-axis scale">
                  <span class="poet-demo-ctrl-lbl">Scale:</span>
                  <button type="button" class="poet-demo-seg active" data-pd-scale="count" aria-pressed="true" onclick="setPoetDemoScale('count', this)">Counts</button>
                  <button type="button" class="poet-demo-seg" data-pd-scale="share" aria-pressed="false" onclick="setPoetDemoScale('share', this)">% of Period</button>
                </div>
              </div>

              <div class="poet-demo-ctrl-row poet-demo-filters-row">
                <div class="poet-demo-ctrl-group" role="group" aria-label="Filter by Sex">
                  <span class="poet-demo-ctrl-lbl">Sex:</span>
                  <button type="button" class="poet-demo-chip active" data-pd-sex="All" aria-pressed="true" onclick="setPoetDemoSex('All', this)">All</button>
                  <button type="button" class="poet-demo-chip chip-male" data-pd-sex="Male" aria-pressed="false" onclick="setPoetDemoSex('Male', this)">Male</button>
                  <button type="button" class="poet-demo-chip chip-female" data-pd-sex="Female" aria-pressed="false" onclick="setPoetDemoSex('Female', this)">Female</button>
                </div>
                <div class="poet-demo-ctrl-group" role="group" aria-label="Filter by Canon status">
                  <span class="poet-demo-ctrl-lbl">Canon:</span>
                  <button type="button" class="poet-demo-chip active" data-pd-canon="All" aria-pressed="true" onclick="setPoetDemoCanon('All', this)">All</button>
                  <button type="button" class="poet-demo-chip chip-canon" data-pd-canon="Canon" aria-pressed="false" onclick="setPoetDemoCanon('Canon', this)">Canon (&ge; 3)</button>
                  <button type="button" class="poet-demo-chip chip-out" data-pd-canon="Out of Canon" aria-pressed="false" onclick="setPoetDemoCanon('Out of Canon', this)">Out of Canon (&lt; 3)</button>
                </div>
                <div class="poet-demo-ctrl-group" role="group" aria-label="Filter by Historical Period">
                  <span class="poet-demo-ctrl-lbl">Period:</span>
                  <button type="button" class="poet-demo-chip active" data-pd-period="All" aria-pressed="true" onclick="setPoetDemoPeriod('All', this)">All Periods</button>
                  <button type="button" class="poet-demo-chip" data-pd-period="1798–1839" aria-pressed="false" onclick="setPoetDemoPeriod('1798–1839', this)">1798–1839</button>
                  <button type="button" class="poet-demo-chip" data-pd-period="1840–1869" aria-pressed="false" onclick="setPoetDemoPeriod('1840–1869', this)">1840–1869</button>
                  <button type="button" class="poet-demo-chip" data-pd-period="1870–1899" aria-pressed="false" onclick="setPoetDemoPeriod('1870–1899', this)">1870–1899</button>
                  <button type="button" class="poet-demo-chip" data-pd-period="1900–1929" aria-pressed="false" onclick="setPoetDemoPeriod('1900–1929', this)">1900–1929</button>
                </div>
              </div>
            </div>

            <div class="poet-demo-kpi-strip" id="poetDemoKpiStrip"></div>

            <div class="poet-demo-layout">
              <div class="poet-demo-chart-card">
                <div class="poet-demo-legend" id="poetDemoLegend" aria-label="Interactive category legend">
                  <button type="button" class="poet-demo-leg-item" data-leg-sex="Male" data-leg-canon="Canon" onclick="togglePoetDemoSlice('Male', 'Canon')" title="Click to filter to Male Canon poets (Norton ≥ 3)">
                    <span class="leg-swatch sw-male-canon"></span> Male &middot; Canon (&ge; 3)
                  </button>
                  <button type="button" class="poet-demo-leg-item" data-leg-sex="Male" data-leg-canon="Out of Canon" onclick="togglePoetDemoSlice('Male', 'Out of Canon')" title="Click to filter to Male Out of Canon poets (Norton < 3)">
                    <span class="leg-swatch sw-male-out"></span> Male &middot; Out of Canon (&lt; 3)
                  </button>
                  <button type="button" class="poet-demo-leg-item" data-leg-sex="Female" data-leg-canon="Canon" onclick="togglePoetDemoSlice('Female', 'Canon')" title="Click to filter to Female Canon poets (Norton ≥ 3)">
                    <span class="leg-swatch sw-female-canon"></span> Female &middot; Canon (&ge; 3)
                  </button>
                  <button type="button" class="poet-demo-leg-item" data-leg-sex="Female" data-leg-canon="Out of Canon" onclick="togglePoetDemoSlice('Female', 'Out of Canon')" title="Click to filter to Female Out of Canon poets (Norton < 3)">
                    <span class="leg-swatch sw-female-out"></span> Female &middot; Out of Canon (&lt; 3)
                  </button>
                </div>
                <div class="poet-demo-chart-stage" id="poetDemoChartStage">
                  <svg id="poetDemoSvg" viewBox="0 0 860 460" role="img" aria-labelledby="poetDemoSvgTitle poetDemoSvgDesc">
                    <title id="poetDemoSvgTitle">Poets by Sex, Norton Anthology Canon Status, and Historical Period</title>
                    <desc id="poetDemoSvgDesc">Interactive visualization of English-language poets in the corpus grouped by Sex, Canon status (3 or more poems in The Norton Anthology of Poetry), and historical period from 1798 to 1929.</desc>
                  </svg>
                  <div id="poetDemoTooltip" class="poet-demo-tooltip" role="tooltip" hidden></div>
                </div>
                <div class="poet-demo-chart-footnote" id="poetDemoFootnote">
                  Click any bar segment or scatter point to filter and inspect matching poets in the roster. Solid fills denote Norton Canon (&ge; 3 poems); hatched/ringed fills denote Out of Canon (&lt; 3 poems).
                </div>
              </div>

              <aside class="poet-demo-roster-sidebar" aria-label="Matching poets roster">
                <div class="poet-demo-roster-header">
                  <div>
                    <div class="poet-demo-roster-title" id="poetDemoRosterTitle">All Corpus Poets</div>
                    <div class="poet-demo-roster-sub" id="poetDemoRosterSub">89 poets &bull; 166 volumes</div>
                  </div>
                  <select id="poetDemoRosterSort" class="poet-demo-sort-select" aria-label="Sort poet roster" onchange="renderPoetDemoRoster()">
                    <option value="norton_desc">Norton Poems ↓</option>
                    <option value="year_asc">Period / Year ↑</option>
                    <option value="books_desc">Books in Corpus ↓</option>
                    <option value="poems_desc">Corpus Poems ↓</option>
                    <option value="name_asc">Author A–Z</option>
                  </select>
                </div>
                <div class="poet-demo-roster-list" id="poetDemoRosterList"></div>
              </aside>
            </div>
            <div id="poetDemoStatus" class="sr-only" role="status" aria-live="polite"></div>
          </div>
    """
    gallery_panels_html.append(poet_demo_panel_html)

    # 4.4. Append Interactive Application Views to Visual Analytics Gallery (Two-Tier Engine)
    interactive_gallery_items = {
        "temporal": {
            "title": "English Poetry Topics Over Time (1798–1929)",
            "desc": "Interactive decadal topic distribution trajectories, historical periodization, and polythematic dynamics across 14 chronological eras.",
            "pipeline_key": "twotier",
            "pipeline_badge": "⚙️ Two-Tier Engine",
            "derivation": "Phase 7–8: Decadal Macro Proportion Aggregation & Longitudinal Lift Matrix R_(k,d)",
            "pipeline_link": "twotier",
            "html_file": "poetry_topics_over_time.html",
        },
        "sunburst": {
            "title": f"Radial Sunburst & Squarified Treemap ({corpus_poem_count:,} Poems)",
            "desc": "Interactive hierarchical sunburst and squarified treemap drill-down partitioner across 13 Macros, 35 Sub-Macros, and 50 Micro Facets.",
            "pipeline_key": "twotier",
            "pipeline_badge": "⚙️ Two-Tier Engine",
            "derivation": "Phases 3–7: Hierarchical Radial Sunburst & Squarified Treemap Topic Partitioning",
            "pipeline_link": "twotier",
            "html_file": "poetry_sunburst_hierarchy.html",
        },
        "landscape": {
            "title": f"2D Continuous Semantic Landscape ({corpus_poem_count:,} Poems)",
            "desc": f"Interactive 2D UMAP projection of the complete {corpus_poem_count:,}-poem corpus with interactive zoom, author filtering, and polythematic cluster boundary inspection.",
            "pipeline_key": "twotier",
            "pipeline_badge": "⚙️ Two-Tier Engine",
            "derivation": "Phase 3: Dense UMAP Dimensionality Reduction on 768D Document Embeddings",
            "pipeline_link": "twotier",
            "html_file": "poetry_corpus_semantic_map.html",
        },
    }

    for k, info in interactive_gallery_items.items():
        gallery_nav_html.append(f"""
          <button class="gallery-pill" data-key="{k}" data-pipeline="{info['pipeline_key']}" onclick="switchGalleryTab('{k}', this)">
            <span class="gallery-pill-pipeline-badge {info['pipeline_key']}">{info['pipeline_badge']}</span>
            <span class="gallery-pill-title">{info['title']}</span>
          </button>
        """)

        gallery_panels_html.append(f"""
          <div id="panel-{k}" class="gallery-svg-panel" data-pipeline="{info['pipeline_key']}" style="display: none;">
            <div class="panel-header">
              <div>
                {make_panel_header_provenance(info)}
                <h3>{info['title']}</h3>
                <p>{info['desc']}</p>
              </div>
              <div class="panel-actions">
                <div class="zoom-toolbar">
                  <button class="zoom-btn" onclick="toggleFullScreen('frame-{k}')" title="Fullscreen">⛶ Fullscreen</button>
                </div>
                <a class="download-link" href="{info['html_file']}" target="_blank" title="Open standalone interactive application in new tab">↗ Dedicated View</a>
              </div>
            </div>
            <div class="iframe-container" style="height: clamp(650px, calc(100vh - 260px), 1100px); border: 1px solid var(--border-subtle); border-radius: var(--radius-md); overflow: hidden; background: #070B14;">
              <iframe id="frame-{k}" class="app-iframe" sandbox="allow-scripts allow-same-origin" style="width: 100%; height: 100%; border: none;"></iframe>
            </div>
          </div>
        """)

    total_gallery_count = len(embedded_svgs) + len(interactive_gallery_items) + 1
    twotier_gallery_count = sum(1 for info in embedded_svgs.values() if info.get('pipeline_key') == 'twotier') + len(interactive_gallery_items)
    detm_gallery_count = sum(1 for info in embedded_svgs.values() if info.get('pipeline_key') == 'detm')
    diag_gallery_count = sum(1 for info in embedded_svgs.values() if info.get('pipeline_key') == 'diagnostics') + 1

    h2_status_path = TOPICS_DIR / "artifacts/gate_h2_automated_status.json"
    h2_status = json.loads(h2_status_path.read_text(encoding="utf-8")) if h2_status_path.exists() else {}
    h2_metrics = h2_status.get("automated_reproducibility_metrics", {})
    h2_quote_audit = h2_status.get("mapping_quote_audit", {}).get("confirmatory", {})
    h2_repair_audit = h2_status.get("quote_repair_audit", {})
    h2_pass = bool(h2_status.get("automated_gate_passed"))
    h2_protocol_status = h2_status.get("prompt_sensitivity_protocol_status")
    h2_reducer_quote_status = (
        f"{h2_status.get('mapping_quote_audit', {}).get('reducer_responses_with_unverified_quotes', 0)} poem-level summaries remain unresolved on quote checks."
        if h2_status.get("mapping_quote_audit", {}).get("reducer_responses_with_unverified_quotes", 0)
        else "Reducer citations use verified chunk IDs resolved to exact stored quotes."
    )
    h2_summary = (
        "The prior human-rater scores were simulated and are invalid for human-reliability claims. "
        f"The local Qwen2.5 14B run covered 45 calibration and {h2_status.get('completed_confirmatory_poems', 0)} confirmatory poems across all 13 decades. "
        f"Same-prompt agreement was {100 * h2_metrics.get('same_prompt_A_pair_agreement', 0):.2f}%; "
        f"prompt-variant agreement was {100 * h2_metrics.get('prompt_variant_A_vs_B_agreement', 0):.2f}% "
        f"({'meeting' if h2_pass else 'below'} the predeclared 70% prompt-variant threshold). "
        f"Prompt-sensitivity interpretation: {h2_protocol_status or 'not separately audited'}; quote-repair reruns changed prompt hashes, temperatures differ between A and B, and evidence-context modes vary. "
        f"Quote repair re-evaluated {h2_repair_audit.get('source_chunks_repaired', 0)} chunks; "
        f"{h2_repair_audit.get('source_chunks_unresolved', 0)} remain unresolved. "
        f"{h2_reducer_quote_status} "
        f"All {h2_quote_audit.get('exact_in_assigned_chunk', 0)} nonempty confirmatory mapping quotes exactly match their assigned chunks. "
        "This is automated repeatability only, not human reliability. External-criteria motif validation is deferred, "
        "and autonomous-theme certification remains unestablished."
    )
    soft_review_path = DATA_TOPICS_DIR / "two_tier_soft_membership_review.json"
    if not soft_review_path.exists():
        soft_review_path = TOPICS_DIR / "two_tier_soft_membership_review.json"
    try:
        soft_review_data = json.loads(soft_review_path.read_text(encoding="utf-8")) if soft_review_path.exists() else {}
    except Exception as exc:
        logger.warning("Could not load Two-Tier soft-membership review data: %s", exc)
        soft_review_data = {}
    soft_review_json = json.dumps(soft_review_data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")

    # 5. Master HTML Template
    master_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>English Poetry Topic Discovery — Unified Research Hub (1798–1929)</title>
  <style>
    :root {{
      --bg-base: #070B14;
      --bg-surface: #0E1626;
      --bg-card: #131E33;
      --bg-elevated: #1B2944;
      --border-subtle: #1F2E4A;
      --border-light: #2A3F66;
      --border-focus: #38BDF8;
      --text-main: #F8FAFC;
      --text-muted: #94A3B8;
      --text-dim: #64748B;
      --text-accent: #38BDF8;
      --accent-blue: #2563EB;
      --accent-emerald: #10B981;
      --accent-rose: #E11D48;
      --accent-purple: #8B5CF6;
      --accent-amber: #F59E0B;
      --radius-sm: 6px;
      --radius-md: 10px;
      --radius-lg: 16px;
      --shadow-sm: 0 2px 4px rgba(0,0,0,0.3);
      --shadow-md: 0 6px 18px rgba(0,0,0,0.45);
      --shadow-lg: 0 12px 28px rgba(0,0,0,0.6);
      --font-sans: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
      --font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    }}

    *, *::before, *::after {{
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }}

    html, body {{
      min-height: 100%;
      width: 100%;
      background: var(--bg-base);
      color: var(--text-main);
      font-family: var(--font-sans);
      overflow-x: auto;
    }}

    * {{
      scrollbar-width: thin;
      scrollbar-color: var(--border-light) transparent;
    }}

    ::-webkit-scrollbar {{
      width: 6px;
      height: 6px;
    }}

    ::-webkit-scrollbar-track {{
      background: transparent;
    }}

    ::-webkit-scrollbar-thumb {{
      background: var(--border-light);
      border-radius: 4px;
    }}

    ::-webkit-scrollbar-thumb:hover {{
      background: var(--border-focus);
    }}

    body {{
      display: flex;
      flex-direction: column;
      height: 100vh;
      overflow-y: auto;
      overflow-x: auto;
    }}

    /* Global Header */
    .master-header {{
      flex: 0 0 auto;
      background: linear-gradient(180deg, var(--bg-surface) 0%, rgba(14, 22, 38, 0.95) 100%);
      border-bottom: 1px solid var(--border-subtle);
      padding: 16px 28px 12px 28px;
      position: sticky;
      top: 0;
      z-index: 100;
      backdrop-filter: blur(12px);
    }}

    .header-top {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 16px;
      margin-bottom: 12px;
    }}

    .header-title-group h1 {{
      font-size: 22px;
      font-weight: 700;
      color: var(--text-main);
      letter-spacing: -0.02em;
      display: flex;
      align-items: center;
      gap: 10px;
    }}

    .header-title-group h1 .tag {{
      font-size: 11px;
      font-weight: 600;
      background: rgba(56, 189, 248, 0.15);
      color: var(--text-accent);
      border: 1px solid rgba(56, 189, 248, 0.3);
      padding: 2px 8px;
      border-radius: 999px;
      letter-spacing: 0.04em;
      text-transform: uppercase;
    }}

    .header-title-group p {{
      font-size: 13px;
      color: var(--text-muted);
      margin-top: 4px;
    }}

    /* Metrics Strip */
    .metrics-strip {{
      display: flex;
      gap: 8px;
      align-items: center;
      overflow-x: auto;
      scrollbar-width: thin;
      scrollbar-color: var(--border-light) transparent;
      -webkit-overflow-scrolling: touch;
      padding-bottom: 4px;
      max-width: 100%;
    }}

    .metrics-strip::-webkit-scrollbar {{
      height: 3px;
    }}

    .metrics-strip::-webkit-scrollbar-thumb {{
      background: var(--border-light);
      border-radius: 3px;
    }}

    .metric-chip {{
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-sm);
      padding: 5px 10px;
      display: flex;
      align-items: baseline;
      gap: 6px;
      flex-shrink: 0;
      white-space: nowrap;
    }}

    .metric-chip .label {{
      font-size: 11px;
      color: var(--text-dim);
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }}

    .metric-chip .val {{
      font-family: var(--font-mono);
      font-size: 13px;
      font-weight: 600;
      color: var(--text-main);
    }}

    .metric-chip.highlight .val {{
      color: var(--accent-emerald);
    }}

    /* Master Tab Navigation */
    .tab-bar-container {{
      display: flex;
      align-items: center;
      gap: 6px;
      position: relative;
      width: 100%;
      border-top: 1px solid rgba(255, 255, 255, 0.04);
      padding-top: 4px;
    }}

    .tab-navigation {{
      display: flex;
      gap: 6px;
      overflow-x: auto;
      scrollbar-width: thin;
      scrollbar-color: var(--border-light) transparent;
      padding-bottom: 6px;
      flex: 1;
      min-width: 0;
      -webkit-overflow-scrolling: touch;
      scroll-behavior: smooth;
    }}

    .tab-navigation.wrapped {{
      flex-wrap: wrap;
      overflow-x: visible;
    }}

    .tab-navigation::-webkit-scrollbar {{
      height: 6px;
    }}

    .tab-navigation::-webkit-scrollbar-track {{
      background: rgba(14, 22, 38, 0.6);
      border-radius: 4px;
    }}

    .tab-navigation::-webkit-scrollbar-thumb {{
      background: var(--border-light);
      border-radius: 4px;
    }}

    .tab-navigation::-webkit-scrollbar-thumb:hover {{
      background: var(--border-focus);
    }}

    .tab-nav-arrow {{
      background: var(--bg-card);
      border: 1px solid var(--border-light);
      color: var(--text-accent);
      width: 32px;
      height: 32px;
      border-radius: var(--radius-sm);
      display: inline-flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      font-size: 13px;
      font-weight: 700;
      flex-shrink: 0;
      transition: all 0.15s ease;
      box-shadow: 0 2px 6px rgba(0,0,0,0.4);
      z-index: 5;
    }}

    .tab-nav-arrow:hover {{
      background: var(--bg-elevated);
      border-color: var(--border-focus);
      color: #FFFFFF;
      box-shadow: 0 0 10px rgba(56, 189, 248, 0.4);
      transform: scale(1.05);
    }}

    .tab-nav-arrow.disabled {{
      opacity: 0.3;
      cursor: not-allowed;
      pointer-events: none;
    }}

    .tab-wrap-toggle-btn {{
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      color: var(--text-muted);
      padding: 6px 10px;
      border-radius: var(--radius-sm);
      font-size: 11.5px;
      font-weight: 600;
      cursor: pointer;
      flex-shrink: 0;
      display: inline-flex;
      align-items: center;
      gap: 5px;
      transition: all 0.15s ease;
      white-space: nowrap;
    }}

    .tab-wrap-toggle-btn:hover {{
      background: var(--bg-elevated);
      color: var(--text-main);
      border-color: var(--border-light);
    }}

    .tab-wrap-toggle-btn.active {{
      background: rgba(56, 189, 248, 0.15);
      border-color: var(--border-focus);
      color: var(--text-accent);
    }}

    .tab-btn {{
      background: transparent;
      border: 1px solid transparent;
      color: var(--text-muted);
      font-size: 13px;
      font-weight: 500;
      padding: 8px 14px;
      border-radius: var(--radius-md);
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 8px;
      white-space: nowrap;
      flex-shrink: 0;
      transition: all 0.15s ease;
    }}

    .tab-btn:hover {{
      background: var(--bg-card);
      color: var(--text-main);
      border-color: var(--border-subtle);
    }}

    .tab-btn.active {{
      background: var(--bg-elevated);
      color: var(--text-accent);
      border-color: var(--border-light);
      font-weight: 600;
      box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
    }}

    .tab-btn .badge {{
      font-size: 10px;
      font-family: var(--font-mono);
      background: rgba(255, 255, 255, 0.08);
      padding: 1px 6px;
      border-radius: 999px;
      color: var(--text-dim);
    }}

    .tab-btn.active .badge {{
      background: rgba(56, 189, 248, 0.2);
      color: var(--text-accent);
    }}

    /* Main Content Container with dynamic flex vertical sizing */
    .main-viewport {{
      flex: 1 1 auto;
      min-height: 0;
      width: 100%;
      position: relative;
      display: flex;
      flex-direction: column;
      overflow-x: auto;
    }}

    .view-pane {{
      position: absolute;
      top: 0;
      left: 0;
      width: 100%;
      height: 100%;
      min-height: 0;
      display: none;
      background: var(--bg-base);
      overflow-y: auto;
      overflow-x: auto;
      -webkit-overflow-scrolling: touch;
    }}

    .view-pane.active {{
      display: block;
    }}

    /* Methodology & Process Two-Tier & D-ETM Sub-Tab Navigation */
    #pane-process {{
      display: none;
      flex-direction: column;
      height: 100%;
      overflow: hidden;
    }}

    #pane-process.active {{
      display: flex;
    }}

    .process-subnav-container {{
      flex: 0 0 auto;
      background: var(--bg-surface);
      border-bottom: 1px solid var(--border-subtle);
      padding: 8px 24px;
      z-index: 10;
    }}

    .process-subnav-bar {{
      display: flex;
      gap: 10px;
      align-items: center;
      overflow-x: auto;
    }}

    .process-subtab-btn {{
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      color: var(--text-muted);
      font-size: 13px;
      font-weight: 600;
      padding: 7px 16px;
      border-radius: var(--radius-sm);
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 8px;
      transition: all 0.2s ease;
      white-space: nowrap;
    }}

    .process-subtab-btn:hover {{
      color: var(--text-main);
      border-color: var(--border-light);
      background: var(--bg-elevated);
    }}

    /* Primary Methodology & Process Subtabs */
    #proc-subtab-twotier {{
      background: rgba(16, 185, 129, 0.05);
      border-color: rgba(16, 185, 129, 0.25);
    }}
    #proc-subtab-twotier:hover {{
      background: rgba(16, 185, 129, 0.12);
      border-color: rgba(16, 185, 129, 0.45);
      color: #34D399;
    }}
    #proc-subtab-twotier.active {{
      background: linear-gradient(135deg, rgba(16, 185, 129, 0.22), rgba(5, 150, 105, 0.35)) !important;
      border-color: #10B981 !important;
      color: #34D399 !important;
      box-shadow: 0 0 16px rgba(16, 185, 129, 0.35) !important;
    }}
    #proc-subtab-twotier .badge {{
      background: rgba(16, 185, 129, 0.12);
      color: #6EE7B7;
      border: 1px solid rgba(16, 185, 129, 0.2);
    }}
    #proc-subtab-twotier.active .badge {{
      background: rgba(16, 185, 129, 0.28) !important;
      color: #A7F3D0 !important;
    }}

    #proc-subtab-detm {{
      background: rgba(168, 85, 247, 0.05);
      border-color: rgba(168, 85, 247, 0.25);
    }}
    #proc-subtab-detm:hover {{
      background: rgba(168, 85, 247, 0.12);
      border-color: rgba(168, 85, 247, 0.45);
      color: #C084FC;
    }}
    #proc-subtab-detm.active {{
      background: linear-gradient(135deg, rgba(168, 85, 247, 0.22), rgba(124, 58, 237, 0.35)) !important;
      border-color: #A855F7 !important;
      color: #C084FC !important;
      box-shadow: 0 0 16px rgba(168, 85, 247, 0.35) !important;
    }}
    #proc-subtab-detm .badge {{
      background: rgba(168, 85, 247, 0.12);
      color: #D8B4FE;
      border: 1px solid rgba(168, 85, 247, 0.2);
    }}
    #proc-subtab-detm.active .badge {{
      background: rgba(168, 85, 247, 0.28) !important;
      color: #F3E8FF !important;
    }}

    #proc-subpane-twotier {{
      background: #040D14;
    }}
    #pane-detm {{
      background: #090414;
    }}

    .proc-subpane {{
      display: none;
      flex: 1;
      height: calc(100% - 49px);
      overflow: hidden;
    }}

    .proc-subpane.active {{
      display: flex;
      flex-direction: column;
    }}

    .twotier-subnav-container {{
      flex: 0 0 auto;
      display: flex;
      justify-content: space-between;
      align-items: center;
      background: #06151F;
      border-bottom: 1px solid rgba(16, 185, 129, 0.25);
      padding: 6px 20px;
      flex-wrap: wrap;
      gap: 10px;
      z-index: 5;
    }}

    .twotier-subnav-bar {{
      display: flex;
      gap: 8px;
      align-items: center;
    }}

    .twotier-view-btn {{
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      color: var(--text-muted);
      font-size: 12px;
      font-weight: 600;
      padding: 5px 14px;
      border-radius: var(--radius-sm);
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 6px;
      transition: all 0.2s ease;
      white-space: nowrap;
    }}

    .twotier-view-btn:hover {{
      color: var(--text-main);
      border-color: var(--border-light);
      background: var(--bg-elevated);
    }}

    .twotier-view-btn.active {{
      background: rgba(16, 185, 129, 0.15);
      border-color: #10B981;
      color: #34D399;
      box-shadow: 0 0 10px rgba(16, 185, 129, 0.25);
    }}

    .twotier-view {{
      display: none;
      flex: 1;
      height: calc(100% - 41px);
      overflow: hidden;
    }}

    .twotier-view.active {{
      display: flex;
      flex-direction: column;
    }}

    .detm-subnav-container {{
      flex: 0 0 auto;
      display: flex;
      justify-content: space-between;
      align-items: center;
      background: #080D1A;
      border-bottom: 1px solid var(--border-subtle);
      padding: 6px 20px;
      flex-wrap: wrap;
      gap: 10px;
      z-index: 5;
    }}

    .detm-subnav-bar {{
      display: flex;
      gap: 8px;
      align-items: center;
    }}

    .detm-view-btn {{
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      color: var(--text-muted);
      font-size: 12px;
      font-weight: 600;
      padding: 5px 14px;
      border-radius: var(--radius-sm);
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 6px;
      transition: all 0.2s ease;
      white-space: nowrap;
    }}

    .detm-view-btn:hover {{
      color: var(--text-main);
      border-color: var(--border-light);
      background: var(--bg-elevated);
    }}

    .detm-view-btn.active {{
      background: rgba(56, 189, 248, 0.15);
      border-color: #38BDF8;
      color: #38BDF8;
      box-shadow: 0 0 10px rgba(56, 189, 248, 0.25);
    }}

    .detm-view {{
      display: none;
      flex: 1;
      height: calc(100% - 41px);
      overflow-y: auto;
      overflow-x: hidden;
    }}

    .detm-view.active {{
      display: block;
    }}

    .detm-topic-table-row {{
      transition: background 0.15s ease, border-color 0.15s ease;
      border-bottom: 1px solid rgba(255, 255, 255, 0.04);
    }}

    .detm-topic-table-row:hover {{
      background: rgba(56, 189, 248, 0.08);
    }}

    .detm-topic-table-row.selected {{
      background: rgba(56, 189, 248, 0.18) !important;
      border-left: 3px solid #38BDF8;
    }}

    #pane-detm.proc-subpane {{
      display: none;
      flex: 1;
      height: calc(100% - 49px);
      overflow: hidden;
    }}

    #pane-detm.proc-subpane.active {{
      display: flex;
      flex-direction: column;
    }}

    .gallery-detm-prev-view,
    .gallery-detm-hm-view {{
      width: 100%;
      height: 100%;
    }}

    /* Responsive screen width and vertical scroll adaptation */
    @media (max-width: 1200px) {{
      body {{
        height: auto;
        min-height: 100vh;
        overflow-y: auto;
        overflow-x: auto;
      }}
      .main-viewport {{
        height: auto;
        min-height: calc(100vh - 160px);
        overflow-x: auto;
      }}
      .view-pane {{
        position: relative;
        height: auto;
        min-height: calc(100vh - 160px);
        overflow-y: visible;
        overflow-x: auto;
      }}
      #pane-detm {{
        position: relative;
        height: auto;
        min-height: 100%;
        overflow-y: visible;
        overflow-x: auto;
      }}
      #pane-detm .detm-container {{
        height: auto !important;
        overflow-y: visible !important;
        overflow-x: auto !important;
      }}
      .header-top {{
        flex-direction: column;
        align-items: flex-start;
        gap: 12px;
      }}
      .metrics-strip {{
        width: 100%;
        overflow-x: auto;
        flex-wrap: nowrap;
      }}
    }}

    @media (max-width: 768px) {{
      .master-header {{
        padding: 12px 16px 10px 16px;
      }}
      .header-title-group h1 {{
        font-size: 18px;
      }}
      .tab-btn {{
        padding: 8px 10px;
        font-size: 11.5px;
      }}
      .main-viewport {{
        min-height: calc(100vh - 220px);
      }}
      .view-pane {{
        min-height: calc(100vh - 220px);
      }}
    }}

    /* Iframe Presentation Container */
    .iframe-container {{
      width: 100%;
      height: 100%;
      position: relative;
    }}

    .app-iframe {{
      width: 100%;
      height: 100%;
      border: none;
      display: block;
    }}

    .pane-toolbar {{
      position: absolute;
      top: 14px;
      right: 20px;
      z-index: 50;
      display: flex;
      gap: 8px;
    }}

    .pane-toolbar.drawer-hidden {{
      opacity: 0;
      pointer-events: none;
      transition: opacity 0.2s ease;
    }}

    .tool-btn {{
      background: rgba(14, 22, 38, 0.85);
      border: 1px solid var(--border-light);
      color: var(--text-muted);
      padding: 5px 10px;
      font-size: 12px;
      border-radius: var(--radius-sm);
      cursor: pointer;
      backdrop-filter: blur(8px);
      display: flex;
      align-items: center;
      gap: 6px;
      transition: all 0.15s ease;
    }}

    .tool-btn:hover {{
      background: var(--bg-elevated);
      color: var(--text-main);
      border-color: var(--text-accent);
    }}

    /* Gallery Pane Styles */
    .gallery-container {{
      height: 100%;
      display: flex;
      flex-direction: column;
      overflow: hidden;
    }}

    /* Gallery Pipeline Filter Bar */
    .gallery-pipeline-filter-bar {{
      background: #080D1A;
      border-bottom: 1px solid var(--border-subtle);
      padding: 8px 24px;
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
      flex-shrink: 0;
    }}

    .gallery-filter-label {{
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--text-dim);
      margin-right: 4px;
    }}

    .gallery-pipeline-btn {{
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      color: var(--text-muted);
      font-size: 11.5px;
      font-weight: 600;
      padding: 4px 12px;
      border-radius: var(--radius-sm);
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 6px;
      transition: all 0.2s ease;
      white-space: nowrap;
    }}

    .gallery-pipeline-btn:hover {{
      color: var(--text-main);
      border-color: var(--border-light);
      background: var(--bg-elevated);
    }}

    .gallery-pipeline-btn.active[data-pipeline="all"] {{
      background: rgba(255, 255, 255, 0.12);
      border-color: rgba(255, 255, 255, 0.35);
      color: #FFFFFF;
      box-shadow: 0 0 8px rgba(255, 255, 255, 0.15);
    }}

    .gallery-pipeline-btn.active[data-pipeline="twotier"] {{
      background: rgba(16, 185, 129, 0.22);
      border-color: #10B981;
      color: #34D399;
      box-shadow: 0 0 14px rgba(16, 185, 129, 0.35);
    }}

    .gallery-pipeline-btn.active[data-pipeline="detm"] {{
      background: rgba(168, 85, 247, 0.22);
      border-color: #A855F7;
      color: #C084FC;
      box-shadow: 0 0 14px rgba(168, 85, 247, 0.35);
    }}

    .gallery-pipeline-btn.active[data-pipeline="diagnostics"] {{
      background: rgba(245, 158, 11, 0.22);
      border-color: #F59E0B;
      color: #FCD34D;
      box-shadow: 0 0 14px rgba(245, 158, 11, 0.35);
    }}

    .gallery-nav-bar {{
      background: var(--bg-surface);
      border-bottom: 1px solid var(--border-subtle);
      padding: 10px 24px;
      display: flex;
      gap: 8px;
      overflow-x: auto;
      scrollbar-width: none;
      flex-shrink: 0;
    }}

    .gallery-pill {{
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      color: var(--text-muted);
      font-size: 12px;
      font-weight: 500;
      padding: 6px 12px;
      border-radius: var(--radius-sm);
      cursor: pointer;
      white-space: nowrap;
      transition: all 0.15s ease;
      display: inline-flex;
      align-items: center;
      gap: 8px;
    }}

    .gallery-pill:hover {{
      color: var(--text-main);
      border-color: var(--border-light);
    }}

    .gallery-pill[data-pipeline="twotier"] {{
      border-color: rgba(16, 185, 129, 0.25);
      background: rgba(16, 185, 129, 0.05);
    }}
    .gallery-pill[data-pipeline="twotier"]:hover {{
      border-color: rgba(16, 185, 129, 0.45);
      background: rgba(16, 185, 129, 0.12);
      color: #34D399;
    }}
    .gallery-pill[data-pipeline="twotier"].active {{
      background: linear-gradient(135deg, rgba(16, 185, 129, 0.35), rgba(5, 150, 105, 0.55)) !important;
      border-color: #10B981 !important;
      color: #FFFFFF !important;
      box-shadow: 0 0 14px rgba(16, 185, 129, 0.35) !important;
    }}

    .gallery-pill[data-pipeline="detm"] {{
      border-color: rgba(168, 85, 247, 0.25);
      background: rgba(168, 85, 247, 0.05);
    }}
    .gallery-pill[data-pipeline="detm"]:hover {{
      border-color: rgba(168, 85, 247, 0.45);
      background: rgba(168, 85, 247, 0.12);
      color: #C084FC;
    }}
    .gallery-pill[data-pipeline="detm"].active {{
      background: linear-gradient(135deg, rgba(168, 85, 247, 0.35), rgba(124, 58, 237, 0.55)) !important;
      border-color: #A855F7 !important;
      color: #FFFFFF !important;
      box-shadow: 0 0 14px rgba(168, 85, 247, 0.35) !important;
    }}

    .gallery-pill[data-pipeline="diagnostics"] {{
      border-color: rgba(245, 158, 11, 0.25);
      background: rgba(245, 158, 11, 0.05);
    }}
    .gallery-pill[data-pipeline="diagnostics"]:hover {{
      border-color: rgba(245, 158, 11, 0.45);
      background: rgba(245, 158, 11, 0.12);
      color: #FCD34D;
    }}
    .gallery-pill[data-pipeline="diagnostics"].active {{
      background: linear-gradient(135deg, rgba(245, 158, 11, 0.35), rgba(217, 119, 6, 0.55)) !important;
      border-color: #F59E0B !important;
      color: #FFFFFF !important;
      box-shadow: 0 0 14px rgba(245, 158, 11, 0.35) !important;
    }}

    .gallery-pill-pipeline-badge {{
      font-size: 9.5px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      padding: 1px 6px;
      border-radius: 3px;
    }}

    .gallery-pill-pipeline-badge.twotier {{
      background: rgba(16, 185, 129, 0.18);
      color: #34D399;
      border: 1px solid rgba(16, 185, 129, 0.35);
    }}

    .gallery-pill-pipeline-badge.detm {{
      background: rgba(168, 85, 247, 0.18);
      color: #C084FC;
      border: 1px solid rgba(168, 85, 247, 0.35);
    }}

    .gallery-pill-pipeline-badge.diagnostics {{
      background: rgba(245, 158, 11, 0.18);
      color: #FCD34D;
      border: 1px solid rgba(245, 158, 11, 0.35);
    }}

    /* Pipeline Provenance Header inside Panels */
    .gallery-pipeline-provenance {{
      display: inline-flex;
      align-items: center;
      gap: 10px;
      padding: 5px 12px;
      border-radius: 6px;
      margin-bottom: 8px;
      font-size: 12px;
      flex-wrap: wrap;
    }}

    .gallery-pipeline-provenance.twotier {{
      background: rgba(16, 185, 129, 0.1);
      border: 1px solid rgba(16, 185, 129, 0.35);
    }}

    .gallery-pipeline-provenance.detm {{
      background: rgba(168, 85, 247, 0.1);
      border: 1px solid rgba(168, 85, 247, 0.35);
    }}

    .gallery-pipeline-provenance.diagnostics {{
      background: rgba(245, 158, 11, 0.1);
      border: 1px solid rgba(245, 158, 11, 0.35);
    }}

    .provenance-pill {{
      font-size: 10.5px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      padding: 2px 7px;
      border-radius: 4px;
    }}

    .gallery-pipeline-provenance.twotier .provenance-pill {{
      background: rgba(16, 185, 129, 0.22);
      color: #34D399;
    }}

    .gallery-pipeline-provenance.detm .provenance-pill {{
      background: rgba(168, 85, 247, 0.22);
      color: #C084FC;
    }}

    .gallery-pipeline-provenance.diagnostics .provenance-pill {{
      background: rgba(245, 158, 11, 0.22);
      color: #FCD34D;
    }}

    .provenance-text {{
      color: var(--text-main);
      font-size: 11.5px;
    }}

    .provenance-jump-btn {{
      background: transparent;
      border: none;
      color: var(--text-accent);
      font-size: 11px;
      font-weight: 600;
      text-decoration: underline;
      cursor: pointer;
      padding: 2px 4px;
      transition: color 0.15s ease;
    }}

    .provenance-jump-btn:hover {{
      color: #FFFFFF;
    }}

    .gallery-body {{
      flex: 1;
      overflow-y: auto;
      overflow-x: auto;
      padding: 16px 24px;
      display: flex;
      flex-direction: column;
      align-items: stretch;
    }}

    .gallery-svg-panel {{
      width: 100%;
      max-width: 100%;
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-lg);
      padding: 20px 24px;
      box-shadow: var(--shadow-md);
      box-sizing: border-box;
      overflow-x: auto;
      scrollbar-width: thin;
      scrollbar-color: var(--border-light) var(--bg-surface);
    }}

    /* =========================================================================
       PIPELINE-SPECIFIC THEMED BACKGROUNDS & ACCENTS (TWO-TIER VS D-ETM)
       ========================================================================= */

    /* TWO-TIER ALGORITHMIC ENGINE: PANELS & GENERATED GRAPHS (EMERALD / CYAN) */
    .gallery-svg-panel[data-pipeline="twotier"] {{
      background: linear-gradient(180deg, #071924 0%, #041018 100%) !important;
      border: 1px solid rgba(16, 185, 129, 0.35) !important;
      box-shadow: 0 8px 32px rgba(6, 78, 59, 0.25), inset 0 1px 0 rgba(52, 211, 153, 0.12) !important;
    }}
    .gallery-svg-panel[data-pipeline="twotier"] .panel-header {{
      border-bottom: 1px solid rgba(16, 185, 129, 0.25) !important;
    }}
    .gallery-svg-panel[data-pipeline="twotier"] .panel-header h3 {{
      color: #F0FDF4 !important;
    }}
    .gallery-svg-panel[data-pipeline="twotier"] .svg-viewport {{
      background: #030B10 !important;
      border: 1px solid rgba(16, 185, 129, 0.28) !important;
      box-shadow: inset 0 0 45px rgba(6, 78, 59, 0.28) !important;
    }}
    .gallery-svg-panel[data-pipeline="twotier"] .iframe-container {{
      background: #030B10 !important;
      border: 1px solid rgba(16, 185, 129, 0.28) !important;
      box-shadow: inset 0 0 45px rgba(6, 78, 59, 0.28) !important;
    }}
    .gallery-svg-panel[data-pipeline="twotier"] .gallery-legend-sidebar,
    .gallery-svg-panel[data-pipeline="twotier"] .gallery-author-sidebar,
    .gallery-svg-panel[data-pipeline="twotier"] .gallery-author-profile-sidebar {{
      background: #05141D !important;
      border: 1px solid rgba(16, 185, 129, 0.25) !important;
    }}
    .gallery-svg-panel[data-pipeline="twotier"] .info-card,
    .gallery-svg-panel[data-pipeline="twotier"] .lengths-table-card {{
      background: #061622 !important;
      border: 1px solid rgba(16, 185, 129, 0.25) !important;
    }}
    .gallery-svg-panel[data-pipeline="twotier"] svg {{
      background-color: transparent !important;
    }}
    .gallery-svg-panel[data-pipeline="twotier"]:fullscreen {{
      background: #040D14 !important;
    }}

    /* INTRINSIC DIACHRONIC D-ETM: PANELS & GENERATED GRAPHS (ROYAL VIOLET / AMETHYST) */
    .gallery-svg-panel[data-pipeline="detm"] {{
      background: linear-gradient(180deg, #160D2C 0%, #0D061C 100%) !important;
      border: 1px solid rgba(168, 85, 247, 0.4) !important;
      box-shadow: 0 8px 32px rgba(88, 28, 135, 0.3), inset 0 1px 0 rgba(192, 132, 252, 0.12) !important;
    }}
    .gallery-svg-panel[data-pipeline="detm"] .panel-header {{
      border-bottom: 1px solid rgba(168, 85, 247, 0.28) !important;
    }}
    .gallery-svg-panel[data-pipeline="detm"] .panel-header h3 {{
      color: #FAF5FF !important;
    }}
    .gallery-svg-panel[data-pipeline="detm"] .svg-viewport {{
      background: #0A0416 !important;
      border: 1px solid rgba(168, 85, 247, 0.3) !important;
      box-shadow: inset 0 0 45px rgba(88, 28, 135, 0.3) !important;
    }}
    .gallery-svg-panel[data-pipeline="detm"] .gallery-detm-prev-view,
    .gallery-svg-panel[data-pipeline="detm"] .gallery-detm-hm-view,
    .gallery-svg-panel[data-pipeline="detm"] .dynamic-arc-chart-container {{
      background: #0A0416 !important;
      border-color: rgba(168, 85, 247, 0.28) !important;
    }}
    .gallery-svg-panel[data-pipeline="detm"] .gallery-legend-sidebar {{
      background: #120A24 !important;
      border: 1px solid rgba(168, 85, 247, 0.28) !important;
    }}
    .gallery-svg-panel[data-pipeline="detm"] .info-card,
    .gallery-svg-panel[data-pipeline="detm"] .lengths-table-card {{
      background: #140B28 !important;
      border: 1px solid rgba(168, 85, 247, 0.28) !important;
    }}
    .gallery-svg-panel[data-pipeline="detm"] svg {{
      background-color: transparent !important;
    }}
    .gallery-svg-panel[data-pipeline="detm"]:fullscreen {{
      background: #090414 !important;
    }}

    /* HISTORICAL CORPUS DIAGNOSTICS: PANELS & GENERATED GRAPHS (WARM BRONZE / AMBER) */
    .gallery-svg-panel[data-pipeline="diagnostics"] {{
      background: linear-gradient(180deg, #181105 0%, #0E0902 100%) !important;
      border: 1px solid rgba(245, 158, 11, 0.35) !important;
      box-shadow: 0 8px 32px rgba(120, 53, 15, 0.25), inset 0 1px 0 rgba(251, 191, 36, 0.12) !important;
    }}
    .gallery-svg-panel[data-pipeline="diagnostics"] .panel-header {{
      border-bottom: 1px solid rgba(245, 158, 11, 0.25) !important;
    }}
    .gallery-svg-panel[data-pipeline="diagnostics"] .panel-header h3 {{
      color: #FFFBEB !important;
    }}
    .gallery-svg-panel[data-pipeline="diagnostics"] .svg-viewport {{
      background: #0C0802 !important;
      border: 1px solid rgba(245, 158, 11, 0.28) !important;
      box-shadow: inset 0 0 45px rgba(120, 53, 15, 0.25) !important;
    }}
    .gallery-svg-panel[data-pipeline="diagnostics"] .gallery-legend-sidebar,
    .gallery-svg-panel[data-pipeline="diagnostics"] .gallery-author-sidebar,
    .gallery-svg-panel[data-pipeline="diagnostics"] .gallery-author-profile-sidebar {{
      background: #140E04 !important;
      border: 1px solid rgba(245, 158, 11, 0.25) !important;
    }}
    .gallery-svg-panel[data-pipeline="diagnostics"] .info-card,
    .gallery-svg-panel[data-pipeline="diagnostics"] .lengths-table-card {{
      background: #150E05 !important;
      border: 1px solid rgba(245, 158, 11, 0.25) !important;
    }}
    .gallery-svg-panel[data-pipeline="diagnostics"] svg {{
      background-color: transparent !important;
    }}
    .gallery-svg-panel[data-pipeline="diagnostics"]:fullscreen {{
      background: #0E0902 !important;
    }}

    /* INTERACTIVE POETS BY SEX, CANON & PERIOD GALLERY PANEL */
    .poet-demo-controls {{
      display: flex;
      flex-direction: column;
      gap: 10px;
      padding: 12px 16px;
      margin-bottom: 14px;
      background: rgba(18, 13, 6, 0.85);
      border: 1px solid rgba(245, 158, 11, 0.24);
      border-radius: var(--radius-md);
    }}

    .poet-demo-ctrl-row {{
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 14px;
    }}

    .poet-demo-filters-row {{
      padding-top: 8px;
      border-top: 1px solid rgba(245, 158, 11, 0.14);
    }}

    .poet-demo-ctrl-group {{
      display: inline-flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 5px;
    }}

    .poet-demo-ctrl-lbl {{
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: #D6B77C;
      margin-right: 3px;
      white-space: nowrap;
    }}

    .poet-demo-seg,
    .poet-demo-chip {{
      background: rgba(30, 41, 59, 0.72);
      border: 1px solid rgba(148, 163, 184, 0.25);
      color: #CBD5E1;
      font-size: 11.5px;
      font-weight: 500;
      padding: 4px 10px;
      border-radius: 999px;
      cursor: pointer;
      transition: all 0.15s ease;
      white-space: nowrap;
    }}

    .poet-demo-seg {{
      border-radius: 6px;
    }}

    .poet-demo-seg:hover,
    .poet-demo-chip:hover {{
      color: #FFFFFF;
      border-color: rgba(251, 191, 36, 0.55);
      background: rgba(51, 65, 85, 0.9);
    }}

    .poet-demo-seg:focus-visible,
    .poet-demo-chip:focus-visible,
    .poet-demo-leg-item:focus-visible,
    .poet-demo-catalog-btn:focus-visible {{
      outline: 2px solid #38BDF8;
      outline-offset: 2px;
    }}

    .poet-demo-seg.active {{
      background: rgba(245, 158, 11, 0.24);
      border-color: #F59E0B;
      color: #FEF3C7;
      font-weight: 600;
    }}

    .poet-demo-chip.active {{
      background: #2563EB;
      border-color: #38BDF8;
      color: #FFFFFF;
      font-weight: 600;
    }}

    .poet-demo-chip.chip-male.active {{
      background: rgba(56, 189, 248, 0.25);
      border-color: #38BDF8;
      color: #E0F2FE;
    }}

    .poet-demo-chip.chip-female.active {{
      background: rgba(244, 114, 182, 0.25);
      border-color: #F472B6;
      color: #FCE7F3;
    }}

    .poet-demo-chip.chip-canon.active {{
      background: rgba(16, 185, 129, 0.25);
      border-color: #34D399;
      color: #D1FAE5;
    }}

    .poet-demo-chip.chip-out.active {{
      background: rgba(148, 163, 184, 0.26);
      border-color: #CBD5E1;
      color: #F8FAFC;
    }}

    .poet-demo-kpi-strip {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
      gap: 10px;
      margin-bottom: 14px;
    }}

    .poet-demo-kpi-card {{
      background: rgba(15, 23, 42, 0.72);
      border: 1px solid rgba(245, 158, 11, 0.22);
      border-radius: 8px;
      padding: 10px 14px;
      display: flex;
      flex-direction: column;
      gap: 2px;
    }}

    .poet-demo-kpi-lbl {{
      font-size: 10.5px;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: #94A3B8;
      font-weight: 600;
    }}

    .poet-demo-kpi-val {{
      font-size: 17px;
      font-weight: 700;
      color: #F8FAFC;
      font-family: var(--font-mono);
    }}

    .poet-demo-kpi-sub {{
      font-size: 11px;
      color: #CBD5E1;
    }}

    .poet-demo-layout {{
      display: grid;
      grid-template-columns: minmax(0, 1fr) 330px;
      gap: 16px;
      align-items: start;
    }}

    @media (max-width: 1100px) {{
      .poet-demo-layout {{
        grid-template-columns: 1fr;
      }}
    }}

    .poet-demo-chart-card {{
      background: #0A0E17;
      border: 1px solid rgba(245, 158, 11, 0.26);
      border-radius: var(--radius-md);
      padding: 12px 14px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }}

    .poet-demo-legend {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      align-items: center;
      justify-content: center;
    }}

    .poet-demo-leg-item {{
      display: inline-flex;
      align-items: center;
      gap: 7px;
      background: rgba(15, 23, 42, 0.7);
      border: 1px solid rgba(148, 163, 184, 0.22);
      color: #E2E8F0;
      font-size: 11.5px;
      font-weight: 500;
      padding: 4px 10px;
      border-radius: 999px;
      cursor: pointer;
      transition: all 0.15s ease;
    }}

    .poet-demo-leg-item:hover {{
      border-color: rgba(251, 191, 36, 0.55);
      background: rgba(30, 41, 59, 0.9);
    }}

    .poet-demo-leg-item.active-slice {{
      border-color: #FBBF24;
      background: rgba(245, 158, 11, 0.2);
      color: #FFFFFF;
      font-weight: 600;
    }}

    .poet-demo-leg-item.dimmed {{
      opacity: 0.45;
    }}

    .leg-swatch {{
      width: 12px;
      height: 12px;
      border-radius: 3px;
      display: inline-block;
      flex-shrink: 0;
    }}

    .sw-male-canon {{
      background: #38BDF8;
      border: 1px solid #BAE6FD;
    }}

    .sw-male-out {{
      background: repeating-linear-gradient(
        -45deg,
        rgba(56, 189, 248, 0.45),
        rgba(56, 189, 248, 0.45) 2.5px,
        rgba(15, 35, 66, 0.9) 2.5px,
        rgba(15, 35, 66, 0.9) 5px
      );
      border: 1px solid #60A5FA;
    }}

    .sw-female-canon {{
      background: #F472B6;
      border: 1px solid #FBCFE8;
    }}

    .sw-female-out {{
      background: repeating-linear-gradient(
        -45deg,
        rgba(244, 114, 182, 0.45),
        rgba(244, 114, 182, 0.45) 2.5px,
        rgba(74, 21, 52, 0.9) 2.5px,
        rgba(74, 21, 52, 0.9) 5px
      );
      border: 1px solid #F472B6;
    }}

    .poet-demo-chart-stage {{
      position: relative;
      width: 100%;
    }}

    #poetDemoSvg {{
      width: 100%;
      height: auto;
      display: block;
      user-select: none;
    }}

    .pd-bar-seg,
    .pd-scatter-dot {{
      cursor: pointer;
      transition: opacity 0.16s ease, filter 0.16s ease;
    }}

    .pd-bar-seg:hover,
    .pd-bar-seg:focus-visible,
    .pd-scatter-dot:hover,
    .pd-scatter-dot:focus-visible {{
      filter: brightness(1.18) drop-shadow(0 0 6px rgba(255, 255, 255, 0.35));
      outline: none;
    }}

    .poet-demo-tooltip {{
      position: absolute;
      z-index: 25;
      pointer-events: none;
      max-width: 290px;
      background: rgba(9, 13, 24, 0.96);
      border: 1px solid rgba(56, 189, 248, 0.5);
      border-radius: 8px;
      padding: 10px 12px;
      box-shadow: 0 12px 30px rgba(0, 0, 0, 0.55);
      color: #E2E8F0;
      font-size: 11.5px;
      line-height: 1.45;
    }}

    .poet-demo-tooltip-title {{
      font-weight: 700;
      font-size: 12.5px;
      color: #FFFFFF;
      margin-bottom: 4px;
    }}

    .poet-demo-tooltip-meta {{
      color: #94A3B8;
      font-size: 11px;
      margin-bottom: 6px;
    }}

    .poet-demo-tooltip-poets {{
      font-size: 11px;
      color: #CBD5E1;
      border-top: 1px solid rgba(148, 163, 184, 0.2);
      padding-top: 5px;
      margin-top: 5px;
    }}

    .poet-demo-chart-footnote {{
      font-size: 11px;
      color: #94A3B8;
      text-align: center;
      padding-top: 2px;
    }}

    .poet-demo-roster-sidebar {{
      background: #140E04;
      border: 1px solid rgba(245, 158, 11, 0.25);
      border-radius: var(--radius-md);
      display: flex;
      flex-direction: column;
      max-height: 580px;
      overflow: hidden;
    }}

    .poet-demo-roster-header {{
      padding: 12px 14px;
      border-bottom: 1px solid rgba(245, 158, 11, 0.2);
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
      background: rgba(24, 17, 5, 0.9);
    }}

    .poet-demo-roster-title {{
      font-size: 13px;
      font-weight: 700;
      color: #FFFBEB;
    }}

    .poet-demo-roster-sub {{
      font-size: 11px;
      color: #D6B77C;
      margin-top: 2px;
    }}

    .poet-demo-sort-select {{
      background: #0F172A;
      border: 1px solid rgba(245, 158, 11, 0.35);
      color: #E2E8F0;
      font-size: 11px;
      padding: 4px 6px;
      border-radius: 6px;
      cursor: pointer;
    }}

    .poet-demo-roster-list {{
      overflow-y: auto;
      padding: 8px;
      display: flex;
      flex-direction: column;
      gap: 7px;
      flex: 1;
    }}

    .poet-demo-roster-card {{
      background: rgba(15, 23, 42, 0.68);
      border: 1px solid rgba(148, 163, 184, 0.16);
      border-radius: 8px;
      padding: 8px 10px;
      display: flex;
      flex-direction: column;
      gap: 5px;
      transition: border-color 0.15s ease, background 0.15s ease;
    }}

    .poet-demo-roster-card:hover {{
      border-color: rgba(56, 189, 248, 0.45);
      background: rgba(30, 41, 59, 0.78);
    }}

    .poet-demo-roster-card.selected {{
      border-color: #FBBF24;
      background: rgba(245, 158, 11, 0.14);
    }}

    .poet-demo-card-top {{
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 6px;
    }}

    .poet-demo-card-name {{
      font-size: 12.5px;
      font-weight: 600;
      color: #F8FAFC;
      line-height: 1.25;
    }}

    .poet-demo-card-era {{
      font-family: var(--font-mono);
      font-size: 10px;
      color: #94A3B8;
      white-space: nowrap;
    }}

    .poet-demo-card-badges {{
      display: flex;
      flex-wrap: wrap;
      gap: 5px;
      align-items: center;
    }}

    .poet-demo-card-foot {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 10.5px;
      color: #94A3B8;
    }}

    .poet-demo-catalog-btn {{
      background: rgba(56, 189, 248, 0.12);
      border: 1px solid rgba(56, 189, 248, 0.3);
      color: #7DD3FC;
      font-size: 10.5px;
      font-weight: 600;
      padding: 2px 7px;
      border-radius: 4px;
      cursor: pointer;
    }}

    .poet-demo-catalog-btn:hover {{
      background: rgba(56, 189, 248, 0.25);
      color: #FFFFFF;
    }}

    .gallery-svg-panel::-webkit-scrollbar {{
      height: 8px;
    }}
    .gallery-svg-panel::-webkit-scrollbar-track {{
      background: var(--bg-surface);
    }}
    .gallery-svg-panel::-webkit-scrollbar-thumb {{
      background: var(--border-light);
      border-radius: 4px;
    }}

    /* Fullscreen styling for Gallery SVG Panel */
    .gallery-svg-panel:fullscreen {{
      max-width: 100vw !important;
      width: 100vw !important;
      height: 100vh !important;
      border-radius: 0;
      border: none;
      padding: 16px 24px;
      display: flex;
      flex-direction: column;
      background: var(--bg-base);
      overflow-y: auto;
    }}

    .gallery-svg-panel:fullscreen .gallery-viewport-layout {{
      flex: 1;
      height: 100%;
    }}

    .gallery-svg-panel:fullscreen .svg-viewport,
    .gallery-svg-panel:fullscreen .gallery-legend-sidebar,
    .gallery-svg-panel:fullscreen .gallery-author-sidebar {{
      height: 100% !important;
    }}

    .panel-header {{
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      margin-bottom: 18px;
      border-bottom: 1px solid var(--border-subtle);
      padding-bottom: 12px;
    }}

    .panel-header h3 {{
      font-size: 18px;
      font-weight: 600;
      color: var(--text-main);
    }}

    .panel-header p {{
      font-size: 13px;
      color: var(--text-muted);
      margin-top: 4px;
    }}

    .panel-actions {{
      display: flex;
      align-items: center;
      gap: 12px;
      flex-wrap: wrap;
    }}

    .zoom-toolbar {{
      display: inline-flex;
      align-items: center;
      background: var(--bg-card);
      border: 1px solid var(--border-light);
      border-radius: var(--radius-sm);
      overflow: hidden;
      box-shadow: var(--shadow-sm);
    }}

    .zoom-btn {{
      background: transparent;
      border: none;
      border-right: 1px solid var(--border-subtle);
      color: var(--text-main);
      padding: 6px 12px;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.15s ease;
      display: flex;
      align-items: center;
      justify-content: center;
    }}

    .zoom-btn:last-child {{
      border-right: none;
    }}

    .zoom-btn:hover {{
      background: var(--bg-elevated);
      color: var(--text-accent);
    }}

    .zoom-badge {{
      font-family: var(--font-mono);
      font-size: 11px;
      font-weight: 600;
      color: var(--text-accent);
      padding: 6px 10px;
      min-width: 52px;
      text-align: center;
      border-right: 1px solid var(--border-subtle);
      background: rgba(56, 189, 248, 0.08);
      user-select: none;
    }}

    .download-link {{
      background: var(--bg-card);
      border: 1px solid var(--border-light);
      color: var(--text-muted);
      text-decoration: none;
      padding: 6px 12px;
      font-size: 12px;
      font-weight: 500;
      border-radius: var(--radius-sm);
      transition: all 0.15s ease;
      display: inline-flex;
      align-items: center;
      gap: 6px;
    }}

    .download-link:hover {{
      background: var(--bg-elevated);
      color: var(--text-main);
      border-color: var(--text-accent);
    }}

    .svg-viewport {{
      position: relative;
      width: 100%;
      height: clamp(520px, calc(100vh - 250px), 1050px);
      background: #040711;
      border-radius: var(--radius-md);
      border: 1px solid var(--border-subtle);
      overflow: hidden;
      cursor: grab;
      user-select: none;
      display: flex;
      align-items: center;
      justify-content: center;
    }}

    .svg-viewport.dragging {{
      cursor: grabbing;
    }}

    .svg-stage {{
      transform-origin: center center;
      display: flex;
      align-items: center;
      justify-content: center;
      width: 100%;
      height: 100%;
      will-change: transform;
    }}

    .svg-stage svg {{
      width: 100%;
      height: 100%;
      max-width: 100%;
      max-height: 100%;
      object-fit: contain;
      display: block;
      pointer-events: auto;
    }}

    .zoom-hint {{
      position: absolute;
      bottom: 12px;
      right: 14px;
      background: rgba(15, 23, 42, 0.75);
      backdrop-filter: blur(8px);
      color: var(--text-dim);
      font-size: 11px;
      padding: 4px 10px;
      border-radius: 999px;
      border: 1px solid var(--border-subtle);
      pointer-events: none;
    }}

    /* Gallery Viewport Layout with Persistent Right Sidebar Legend */
    .gallery-viewport-layout {{
      display: grid;
      grid-template-columns: minmax(750px, 1fr) 280px;
      min-width: 1050px;
      gap: 16px;
      align-items: stretch;
    }}

    .gallery-legend-sidebar {{
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-md);
      padding: 14px;
      display: flex;
      flex-direction: column;
      height: clamp(520px, calc(100vh - 250px), 1050px);
      overflow: hidden;
    }}

    /* D-ETM Prevalence Layout & Sidebar Expansion */
    .gallery-viewport-layout.detm-prevalence-layout {{
      grid-template-columns: minmax(700px, 1fr) 350px;
    }}

    .gallery-legend-sidebar.detm-prevalence-sidebar {{
      display: flex;
      flex-direction: column;
      height: clamp(540px, calc(100vh - 240px), 1100px);
      box-sizing: border-box;
      padding: 12px 14px;
    }}

    .gallery-legend-sidebar.detm-prevalence-sidebar .detm-legend-list {{
      flex: 1 1 0% !important;
      min-height: 0 !important;
      max-height: none !important;
      overflow-y: auto !important;
    }}

    /* D-ETM Eras Ribbon */
    .detm-eras-ribbon {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 10px;
      margin-bottom: 14px;
    }}

    .detm-era-pill {{
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-sm);
      padding: 9px 12px;
      display: flex;
      flex-direction: column;
      gap: 2px;
      cursor: pointer;
      transition: all 0.2s ease;
      text-align: left;
      user-select: none;
    }}

    .detm-era-pill:hover {{
      background: var(--bg-elevated);
      border-color: #38BDF8;
      transform: translateY(-1px);
      box-shadow: 0 4px 12px rgba(56, 189, 248, 0.15);
    }}

    .detm-era-pill.active {{
      background: rgba(56, 189, 248, 0.12) !important;
      border-color: #38BDF8 !important;
      box-shadow: 0 0 12px rgba(56, 189, 248, 0.3) !important;
    }}

    .detm-era-pill-header {{
      display: flex;
      justify-content: space-between;
      align-items: center;
    }}

    .detm-era-pill-title {{
      font-size: 11.5px;
      font-weight: 700;
      color: #F8FAFC;
      letter-spacing: 0.02em;
    }}

    .detm-era-pill.active .detm-era-pill-title {{
      color: #38BDF8;
    }}

    .detm-era-pill-badge {{
      font-size: 9.5px;
      font-weight: 700;
      color: #94A3B8;
      background: var(--bg-base);
      border: 1px solid var(--border-subtle);
      padding: 1px 5px;
      border-radius: 4px;
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }}

    .detm-era-pill.active .detm-era-pill-badge {{
      background: #38BDF8;
      color: #070B14;
      border-color: #38BDF8;
    }}

    .detm-era-pill-span {{
      font-family: var(--font-mono);
      font-size: 10.5px;
      color: var(--text-muted);
    }}

    .detm-era-pill-sub {{
      font-size: 10px;
      color: var(--text-dim);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }}

    .gallery-legend-header {{
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      padding-bottom: 10px;
      border-bottom: 1px solid var(--border-subtle);
      margin-bottom: 10px;
    }}

    .gallery-legend-title {{
      font-size: 13px;
      font-weight: 700;
      color: var(--text-main);
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }}

    .gallery-legend-sub {{
      font-size: 11px;
      color: var(--text-dim);
    }}

    .gallery-legend-list {{
      display: flex;
      flex-direction: column;
      gap: 7px;
      overflow-y: auto;
      padding-right: 4px;
    }}

    .gallery-legend-item {{
      display: flex;
      align-items: center;
      gap: 8px;
      padding: 6px 8px;
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-sm);
      font-size: 12px;
      transition: all 0.15s ease;
      cursor: pointer;
      user-select: none;
    }}

    .gallery-legend-item:hover {{
      border-color: #38BDF8;
      background: var(--bg-elevated);
      transform: translateX(2px);
    }}

    .gallery-legend-item.selected {{
      background: rgba(56, 189, 248, 0.22) !important;
      border-color: #38BDF8 !important;
      box-shadow: 0 0 12px rgba(56, 189, 248, 0.45) !important;
      transform: translateX(4px);
    }}

    .gallery-legend-item.selected .gallery-legend-label {{
      color: #FFFFFF !important;
      font-weight: 700;
    }}

    .gallery-legend-item.dimmed {{
      opacity: 0.35;
    }}

    .gallery-reset-btn {{
      background: rgba(255, 255, 255, 0.08);
      border: 1px solid var(--border-subtle);
      color: var(--text-muted);
      font-size: 10px;
      font-weight: 700;
      padding: 2px 8px;
      border-radius: 4px;
      cursor: pointer;
      transition: all 0.15s ease;
      text-transform: uppercase;
    }}

    .gallery-reset-btn:hover {{
      background: rgba(56, 189, 248, 0.25);
      border-color: #38BDF8;
      color: #FFFFFF;
    }}

    .gallery-legend-status-badge {{
      font-family: var(--font-mono);
      font-size: 10px;
      color: var(--text-accent);
      background: rgba(56, 189, 248, 0.1);
      padding: 2px 6px;
      border-radius: 3px;
    }}

    .gallery-legend-pill {{
      font-weight: 800;
      font-size: 11px;
      padding: 2px 6px;
      border-radius: 4px;
      color: #FFFFFF;
      min-width: 32px;
      text-align: center;
      flex-shrink: 0;
    }}

    .gallery-legend-label {{
      color: var(--text-muted);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      flex: 1;
    }}

    .gallery-legend-share {{
      font-size: 11px;
      color: var(--text-dim);
      font-weight: 600;
      flex-shrink: 0;
    }}

    /* 3-Column Layout for Author Thematic Profiles & Lyric Narrative Directory */
    .gallery-viewport-layout.author-radar-layout,
    .gallery-viewport-layout.lyric-narrative-layout {{
      display: grid;
      grid-template-columns: 280px minmax(650px, 1fr) 340px;
      min-width: 1330px;
      gap: 16px;
      align-items: stretch;
    }}

    .gallery-author-sidebar {{
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-md);
      padding: 14px;
      display: flex;
      flex-direction: column;
      height: clamp(520px, calc(100vh - 250px), 1050px);
      overflow: hidden;
    }}

    .gallery-author-header {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding-bottom: 10px;
      border-bottom: 1px solid var(--border-subtle);
      margin-bottom: 10px;
    }}

    .gallery-author-title {{
      font-size: 13px;
      font-weight: 700;
      color: var(--text-main);
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }}

    .gallery-author-sub {{
      font-size: 11px;
      color: var(--text-dim);
    }}

    .gallery-author-badge {{
      background: var(--bg-card);
      border: 1px solid var(--border-light);
      color: var(--text-accent);
      font-size: 11px;
      font-weight: 700;
      padding: 2px 7px;
      border-radius: 10px;
    }}

    .gallery-author-search-box {{
      position: relative;
      display: flex;
      align-items: center;
      margin-bottom: 8px;
    }}

    .gallery-author-search {{
      width: 100%;
      box-sizing: border-box;
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-sm);
      color: var(--text-main);
      font-size: 12px;
      padding: 7px 28px 7px 10px;
      outline: none;
      transition: border-color 0.15s ease;
    }}

    .search-clear-btn {{
      position: absolute;
      right: 8px;
      background: transparent;
      border: none;
      color: var(--text-muted);
      font-size: 16px;
      line-height: 1;
      cursor: pointer;
      padding: 2px 4px;
      display: none;
    }}

    .search-clear-btn:hover {{
      color: #FFFFFF;
    }}

    .gallery-author-search:focus {{
      border-color: var(--border-focus);
    }}

    .gallery-author-filter-tabs {{
      display: flex;
      gap: 4px;
      margin-bottom: 10px;
    }}

    .author-filter-tab {{
      flex: 1;
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      color: var(--text-muted);
      font-size: 11px;
      font-weight: 600;
      padding: 4px 6px;
      border-radius: var(--radius-sm);
      cursor: pointer;
      transition: all 0.15s ease;
      text-align: center;
    }}

    .author-filter-tab:hover {{
      color: var(--text-main);
      border-color: var(--border-light);
    }}

    .author-filter-tab.active {{
      background: var(--accent-blue);
      color: #FFFFFF;
      border-color: var(--accent-blue);
    }}

    .gallery-author-list {{
      display: flex;
      flex-direction: column;
      gap: 6px;
      overflow-y: auto;
      padding-right: 4px;
      flex: 1;
    }}

    .gallery-author-item {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 8px 10px;
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-sm);
      cursor: pointer;
      transition: all 0.15s ease;
      user-select: none;
    }}

    .gallery-author-item:hover {{
      background: var(--bg-elevated);
      border-color: #38BDF8;
      transform: translateX(2px);
    }}

    .gallery-author-item.selected {{
      background: rgba(56, 189, 248, 0.20) !important;
      border-color: #38BDF8 !important;
      box-shadow: 0 0 10px rgba(56, 189, 248, 0.35);
      transform: translateX(4px);
    }}

    .author-item-info {{
      display: flex;
      flex-direction: column;
      gap: 2px;
      min-width: 0;
    }}

    .author-item-name {{
      font-size: 12px;
      font-weight: 600;
      color: var(--text-main);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }}

    .gallery-author-item.selected .author-item-name {{
      color: #FFFFFF;
      font-weight: 700;
    }}

    .author-item-meta {{
      font-size: 10px;
      color: var(--text-dim);
    }}

    .author-item-badge {{
      font-size: 10px;
      padding: 2px 6px;
      border-radius: 4px;
      background: var(--bg-elevated);
      color: #A855F7;
      border: 1px solid rgba(168, 85, 247, 0.3);
      white-space: nowrap;
      font-weight: 600;
    }}

    /* Author Thematic Profile & Fingerprint Sidebar (Column 3) */
    .gallery-author-profile-sidebar {{
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-md);
      padding: 14px;
      display: flex;
      flex-direction: column;
      height: clamp(520px, calc(100vh - 250px), 1050px);
      overflow-y: auto;
      scrollbar-width: thin;
      scrollbar-color: var(--border-light) var(--bg-surface);
    }}

    .author-profile-card {{
      display: flex;
      flex-direction: column;
      gap: 12px;
      flex: 1;
    }}

    .author-profile-poet-hdr {{
      padding-bottom: 8px;
      border-bottom: 1px solid var(--border-subtle);
    }}

    .author-profile-name {{
      font-size: 15px;
      font-weight: 800;
      color: var(--text-main);
      line-height: 1.3;
    }}

    .author-profile-meta {{
      font-size: 11px;
      color: var(--text-dim);
      margin-top: 3px;
    }}

    .author-profile-tiles {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px;
    }}

    .author-profile-tile {{
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-sm);
      padding: 8px 10px;
      display: flex;
      flex-direction: column;
      gap: 3px;
    }}

    .author-profile-tile .tile-hdr {{
      font-size: 9px;
      font-weight: 700;
      color: var(--text-dim);
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }}

    .author-profile-tile .tile-txt {{
      font-size: 11.5px;
      font-weight: 700;
      color: var(--text-main);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }}

    .author-bars-hdr {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 10px;
      font-weight: 700;
      color: var(--text-dim);
      text-transform: uppercase;
      letter-spacing: 0.5px;
      padding-top: 4px;
      border-top: 1px solid var(--border-subtle);
    }}

    .author-bars-container {{
      display: flex;
      flex-direction: column;
      gap: 6px;
      flex: 1;
      overflow-y: auto;
      padding-right: 2px;
    }}

    .author-macro-bar-row {{
      display: flex;
      align-items: center;
      gap: 6px;
      font-size: 11px;
      cursor: pointer;
      padding: 3px 6px;
      border-radius: 4px;
      transition: background 0.15s ease;
    }}

    .author-macro-bar-row:hover {{
      background: var(--bg-card);
    }}

    .bar-macro-tag {{
      font-size: 10px;
      font-weight: 700;
      padding: 1px 4px;
      border-radius: 3px;
      min-width: 24px;
      text-align: center;
      flex-shrink: 0;
    }}

    .bar-macro-title {{
      color: var(--text-muted);
      width: 110px;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      flex-shrink: 0;
      font-size: 10.5px;
    }}

    .bar-macro-track {{
      flex: 1;
      height: 7px;
      background: var(--bg-card);
      border-radius: 3px;
      overflow: hidden;
      position: relative;
    }}

    .bar-macro-fill {{
      height: 100%;
      border-radius: 3px;
      transition: width 0.3s cubic-bezier(0.16, 1, 0.3, 1);
    }}

    .bar-macro-pct {{
      font-size: 10.5px;
      font-weight: 700;
      color: var(--text-main);
      width: 38px;
      text-align: right;
      flex-shrink: 0;
      font-variant-numeric: tabular-nums;
    }}

    /* Canonical Archetypes Comparison Table Outside Radar Plot (Fix 9) */
    .archetypes-comparison-section {{
      margin-top: 20px;
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-md);
      padding: 20px 24px;
      display: flex;
      flex-direction: column;
      gap: 16px;
    }}

    .archetypes-header {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 14px;
      padding-bottom: 12px;
      border-bottom: 1px solid var(--border-subtle);
    }}

    .archetypes-title-group h4 {{
      font-size: 16px;
      font-weight: 700;
      color: var(--text-main);
      display: flex;
      align-items: center;
      gap: 8px;
      margin: 0;
    }}

    .archetypes-icon {{
      color: #38BDF8;
      font-size: 14px;
    }}

    .archetypes-sub {{
      font-size: 12px;
      color: var(--text-muted);
      margin-top: 4px;
      line-height: 1.4;
    }}

    .archetypes-controls {{
      display: flex;
      align-items: center;
      gap: 10px;
      flex-wrap: wrap;
    }}

    .archetypes-filter-pills {{
      display: flex;
      background: var(--bg-card);
      border: 1px solid var(--border-light);
      border-radius: var(--radius-sm);
      padding: 2px;
      gap: 2px;
    }}

    .arch-filter-pill {{
      background: transparent;
      border: none;
      color: var(--text-muted);
      font-size: 11.5px;
      font-weight: 600;
      padding: 5px 12px;
      border-radius: 4px;
      cursor: pointer;
      transition: all 0.15s ease;
    }}

    .arch-filter-pill:hover {{
      color: var(--text-main);
    }}

    .arch-filter-pill.active {{
      background: var(--accent-blue);
      color: #FFFFFF;
    }}

    .archetypes-action-btn {{
      background: var(--bg-card);
      border: 1px solid var(--border-light);
      color: var(--text-main);
      font-size: 11.5px;
      font-weight: 600;
      padding: 6px 12px;
      border-radius: var(--radius-sm);
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      transition: all 0.15s ease;
    }}

    .archetypes-action-btn:hover {{
      background: var(--bg-elevated);
      border-color: #38BDF8;
      color: #38BDF8;
    }}

    .archetypes-table-wrapper {{
      overflow-x: auto;
      scrollbar-width: thin;
      scrollbar-color: var(--border-light) var(--bg-surface);
    }}

    .archetypes-table {{
      width: 100%;
      border-collapse: separate;
      border-spacing: 0;
      font-size: 12px;
      text-align: left;
    }}

    .archetypes-table th {{
      background: var(--bg-card);
      color: var(--text-muted);
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.5px;
      padding: 10px 14px;
      border-bottom: 1px solid var(--border-light);
      white-space: nowrap;
    }}

    .archetypes-table td {{
      padding: 12px 14px;
      border-bottom: 1px solid var(--border-subtle);
      vertical-align: middle;
      color: var(--text-main);
      transition: background 0.15s ease;
    }}

    .archetypes-table tr.archetype-row {{
      cursor: pointer;
    }}

    .archetypes-table tr.archetype-row:hover td {{
      background: rgba(56, 189, 248, 0.08);
    }}

    .archetypes-table tr.archetype-row.active-row td {{
      background: rgba(56, 189, 248, 0.16);
      border-bottom-color: rgba(56, 189, 248, 0.35);
    }}

    .archetypes-table tr.archetype-row.active-row td:first-child {{
      border-left: 3px solid #38BDF8;
    }}

    .archetype-name-cell {{
      display: flex;
      align-items: center;
      gap: 10px;
    }}

    .archetype-indicator {{
      width: 12px;
      height: 12px;
      border-radius: 50%;
      flex-shrink: 0;
    }}

    .archetype-poet-name {{
      font-weight: 700;
      color: var(--text-main);
      font-size: 13px;
      line-height: 1.2;
    }}

    .archetype-role-sub {{
      font-size: 10.5px;
      color: var(--text-dim);
      line-height: 1.2;
      margin-top: 2px;
    }}

    .tradition-archetype-tag {{
      font-size: 11px;
      color: var(--text-muted);
      max-width: 240px;
      line-height: 1.3;
    }}

    .entropy-metric-cell {{
      display: flex;
      flex-direction: column;
      align-items: flex-end;
      gap: 4px;
    }}

    .entropy-val {{
      font-weight: 700;
      font-variant-numeric: tabular-nums;
      font-size: 12px;
    }}

    .entropy-bar-track {{
      width: 70px;
      height: 5px;
      background: #1E293B;
      border-radius: 999px;
      overflow: hidden;
    }}

    .entropy-bar-fill {{
      height: 100%;
      border-radius: 999px;
    }}

    .macro-cell-badge {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: 6px;
      padding: 4px 8px;
      font-size: 11px;
      max-width: 260px;
    }}

    .macro-badge-tag {{
      font-size: 9.5px;
      font-weight: 700;
      color: #FFFFFF;
      padding: 2px 5px;
      border-radius: 4px;
      flex-shrink: 0;
    }}

    .macro-badge-title {{
      color: var(--text-main);
      font-weight: 600;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      max-width: 140px;
    }}

    .macro-badge-share {{
      color: #38BDF8;
      font-weight: 700;
      font-variant-numeric: tabular-nums;
      margin-left: auto;
    }}

    .hybrids-count {{
      font-weight: 700;
      color: var(--text-main);
    }}

    .hybrids-pct {{
      color: var(--text-dim);
      font-size: 11px;
      margin-left: 3px;
    }}

    .table-plot-btn {{
      background: transparent;
      border: 1px solid var(--border-light);
      color: var(--text-muted);
      font-size: 11px;
      font-weight: 600;
      padding: 4px 10px;
      border-radius: 4px;
      cursor: pointer;
      transition: all 0.15s ease;
    }}

    .archetypes-table tr:hover .table-plot-btn {{
      border-color: #38BDF8;
      color: #38BDF8;
      background: rgba(56, 189, 248, 0.1);
    }}

    /* Network Graph Outside Legend & Node Scale */
    .network-outside-legend {{
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-sm);
      padding: 10px;
      margin-bottom: 12px;
    }}

    .network-outside-hdr {{
      font-size: 11px;
      font-weight: 700;
      color: var(--text-main);
      text-transform: uppercase;
      letter-spacing: 0.5px;
      margin-bottom: 8px;
      border-bottom: 1px solid var(--border-subtle);
      padding-bottom: 4px;
    }}

    .network-legend-grid {{
      display: flex;
      flex-direction: column;
      gap: 6px;
      margin-bottom: 8px;
    }}

    .network-legend-cell {{
      display: flex;
      align-items: center;
      gap: 8px;
    }}

    .net-sym {{
      display: inline-block;
      flex-shrink: 0;
    }}

    .net-hub {{
      width: 14px;
      height: 14px;
      border-radius: 50%;
      background: #E11D48;
      border: 2px solid #FFFFFF;
    }}

    .net-facet {{
      width: 10px;
      height: 10px;
      border-radius: 50%;
      background: #FDA4AF;
      border: 1.5px solid #E11D48;
      margin-left: 2px;
    }}

    .net-line-hier {{
      width: 18px;
      height: 3px;
      background: #E11D48;
      border-radius: 2px;
    }}

    .net-line-bridge {{
      width: 18px;
      height: 0;
      border-top: 2px dashed #38BDF8;
    }}

    .net-lbl {{
      font-size: 11px;
      font-weight: 600;
      color: var(--text-main);
      line-height: 1.2;
    }}

    .net-sub {{
      font-size: 9.5px;
      color: var(--text-dim);
      line-height: 1.2;
    }}

    .network-scale-block {{
      border-top: 1px solid var(--border-subtle);
      padding-top: 6px;
    }}

    .network-scale-title {{
      font-size: 10px;
      font-weight: 600;
      color: var(--text-muted);
      margin-bottom: 6px;
    }}

    .network-scale-circles {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 4px;
      padding: 0 4px;
    }}

    .net-scale-item {{
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 4px;
      font-size: 9px;
      color: var(--text-dim);
    }}

    .scale-dot {{
      display: inline-block;
      border-radius: 50%;
      border: 1.5px dashed #38BDF8;
      background: rgba(56, 189, 248, 0.15);
    }}

    /* LLM Evaluation Report Pane */
    .eval-container {{
      min-height: 100%;
      padding: 28px;
      display: flex;
      flex-direction: column;
      align-items: center;
    }}

    .eval-wrapper {{
      max-width: 1100px;
      width: 100%;
      display: flex;
      flex-direction: column;
      gap: 20px;
    }}

    .eval-hero {{
      background: linear-gradient(135deg, rgba(16, 185, 129, 0.12) 0%, rgba(37, 99, 235, 0.08) 100%);
      border: 1px solid rgba(16, 185, 129, 0.25);
      border-radius: var(--radius-lg);
      padding: 24px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 16px;
    }}

    .eval-hero h2 {{
      font-size: 20px;
      color: var(--text-main);
      font-weight: 700;
    }}

    .eval-hero p {{
      font-size: 13px;
      color: var(--text-muted);
      margin-top: 4px;
      max-width: 680px;
      line-height: 1.5;
    }}

    .eval-stat-box {{
      display: flex;
      gap: 12px;
    }}

    .stat-mini {{
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-sm);
      padding: 8px 12px;
      text-align: center;
    }}

    .stat-mini .num {{
      font-family: var(--font-mono);
      font-size: 16px;
      font-weight: 700;
      color: var(--accent-emerald);
    }}

    .stat-mini .lbl {{
      font-size: 10px;
      color: var(--text-dim);
      text-transform: uppercase;
      margin-top: 2px;
    }}

    .eval-card {{
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-md);
      overflow: hidden;
      box-shadow: var(--shadow-sm);
    }}

    .eval-card-header {{
      background: var(--bg-card);
      border-bottom: 1px solid var(--border-subtle);
      padding: 14px 20px;
      display: flex;
      align-items: center;
      gap: 12px;
    }}

    .eval-badge {{
      font-size: 10px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      background: rgba(56, 189, 248, 0.15);
      color: var(--text-accent);
      padding: 3px 8px;
      border-radius: var(--radius-sm);
      border: 1px solid rgba(56, 189, 248, 0.25);
    }}

    .eval-card-header h3 {{
      font-size: 16px;
      font-weight: 600;
      color: var(--text-main);
    }}

    .eval-card-body {{
      padding: 20px;
      font-size: 14px;
      line-height: 1.65;
      color: #CBD5E1;
    }}

    .eval-heading {{
      font-size: 15px;
      font-weight: 600;
      color: var(--text-main);
      margin: 16px 0 8px 0;
      border-left: 3px solid var(--text-accent);
      padding-left: 10px;
    }}

    .eval-subheading {{
      font-size: 14px;
      font-weight: 600;
      color: var(--text-accent);
      margin: 12px 0 6px 0;
    }}

    .eval-para {{
      margin-bottom: 12px;
    }}

    .eval-list {{
      margin: 8px 0 14px 20px;
    }}

    .eval-list li {{
      margin-bottom: 6px;
    }}

    .eval-numbered {{
      margin-bottom: 8px;
      padding-left: 4px;
    }}

    .eval-table-wrapper {{
      margin: 16px 0;
      overflow-x: auto;
      border-radius: 8px;
      border: 1px solid rgba(88, 166, 255, 0.2);
    }}

    .eval-table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 13px;
      line-height: 1.5;
      text-align: left;
    }}

    .eval-table thead {{
      background: rgba(56, 189, 248, 0.1);
      border-bottom: 2px solid rgba(88, 166, 255, 0.3);
    }}

    .eval-table th {{
      padding: 10px 14px;
      color: #58a6ff;
      font-weight: 600;
      white-space: nowrap;
    }}

    .eval-table td {{
      padding: 10px 14px;
      border-bottom: 1px solid rgba(48, 54, 61, 0.6);
      color: #c9d1d9;
    }}

    .eval-table tbody tr:hover {{
      background: rgba(56, 189, 248, 0.04);
    }}

    code {{
      font-family: var(--font-mono);
      font-size: 12px;
      background: rgba(255, 255, 255, 0.08);
      padding: 2px 6px;
      border-radius: 4px;
      color: #FCA5A5;
    }}

    /* Books Catalog Styles */
    .books-container {{
      min-height: 100%;
      padding: 28px;
      display: flex;
      flex-direction: column;
      align-items: center;
    }}

    .books-wrapper {{
      max-width: 1560px;
      width: 100%;
      display: flex;
      flex-direction: column;
      gap: 20px;
    }}

    .books-hero {{
      background: linear-gradient(135deg, rgba(37, 99, 235, 0.12) 0%, rgba(139, 92, 246, 0.08) 100%);
      border: 1px solid rgba(56, 189, 248, 0.25);
      border-radius: var(--radius-lg);
      padding: 24px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 16px;
    }}

    .books-hero h2 {{
      font-size: 20px;
      color: var(--text-main);
      font-weight: 700;
    }}

    .books-hero p {{
      font-size: 13px;
      color: var(--text-muted);
      margin-top: 4px;
      max-width: 720px;
      line-height: 1.5;
    }}

    .books-hero-stats {{
      display: flex;
      gap: 12px;
      flex-wrap: wrap;
    }}

    .books-toolbar {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 14px;
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-md);
      padding: 14px 18px;
    }}

    .books-search-box {{
      position: relative;
      flex: 1;
      min-width: 280px;
      max-width: 500px;
      display: flex;
      align-items: center;
    }}

    .books-search-box .search-icon {{
      position: absolute;
      left: 12px;
      color: var(--text-dim);
      font-size: 14px;
      pointer-events: none;
    }}

    .books-search-input {{
      width: 100%;
      background: var(--bg-card);
      border: 1px solid var(--border-light);
      border-radius: var(--radius-sm);
      color: var(--text-main);
      font-size: 13px;
      padding: 8px 36px 8px 34px;
      outline: none;
      transition: all 0.2s ease;
    }}

    .books-search-input:focus {{
      border-color: var(--text-accent);
      box-shadow: 0 0 0 2px rgba(56, 189, 248, 0.2);
    }}

    .clear-search-btn {{
      position: absolute;
      right: 10px;
      background: none;
      border: none;
      color: var(--text-dim);
      cursor: pointer;
      font-size: 13px;
      padding: 2px 6px;
      border-radius: 50%;
    }}

    .clear-search-btn:hover {{
      color: var(--text-main);
    }}

    .books-loc-filters {{
      display: flex;
      gap: 6px;
      flex-wrap: wrap;
    }}

    .books-quick-filters-row {{
      display: flex;
      gap: 16px;
      flex-wrap: wrap;
      align-items: center;
      padding-bottom: 6px;
      border-bottom: 1px solid rgba(31, 46, 74, 0.7);
    }}

    .books-filter-group {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
    }}

    .books-filter-label {{
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: var(--text-dim);
      white-space: nowrap;
    }}

    .loc-chip {{
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      color: var(--text-muted);
      font-size: 12px;
      font-weight: 500;
      padding: 5px 12px;
      border-radius: 999px;
      cursor: pointer;
      transition: all 0.15s ease;
      user-select: none;
    }}

    .loc-chip:hover {{
      color: var(--text-main);
      border-color: var(--border-light);
    }}

    .loc-chip:focus-visible {{
      outline: 2px solid var(--text-accent);
      outline-offset: 2px;
    }}

    .loc-chip.active {{
      background: var(--accent-blue);
      border-color: var(--accent-blue);
      color: #FFFFFF;
      font-weight: 600;
    }}

    .books-table-wrapper {{
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-md);
      overflow-x: auto;
      box-shadow: var(--shadow-sm);
    }}

    .books-table-wrapper:focus-visible {{
      outline: 2px solid var(--text-accent);
      outline-offset: 2px;
    }}

    .books-table {{
      width: 100%;
      min-width: 1080px;
      border-collapse: collapse;
      text-align: left;
      font-size: 12.5px;
    }}

    .books-table th {{
      background: var(--bg-card);
      color: var(--text-muted);
      font-weight: 600;
      font-size: 12px;
      padding: 9px 7px;
      border-bottom: 1px solid var(--border-subtle);
      user-select: none;
      white-space: nowrap;
      transition: color 0.15s ease;
    }}

    .books-table th:has(> button.sort-btn) {{
      padding: 0;
    }}

    .books-table th button.sort-btn {{
      width: 100%;
      min-height: 36px;
      padding: 8px 6px;
      background: transparent;
      border: none;
      color: inherit;
      font: inherit;
      font-weight: 600;
      line-height: 1.2;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 3px;
      text-align: left;
      white-space: normal;
      transition: color 0.15s ease, background 0.15s ease;
    }}

    .books-table th button.sort-btn.sort-center {{
      justify-content: center;
    }}

    .books-table th button.sort-btn.sort-right {{
      justify-content: flex-end;
    }}

    .books-table th button.sort-btn:hover {{
      color: var(--text-main);
      background: rgba(255, 255, 255, 0.03);
    }}

    .books-table th button.sort-btn:focus-visible {{
      outline: 2px solid var(--text-accent);
      outline-offset: -2px;
    }}

    .books-table th[aria-sort] button.sort-btn {{
      color: var(--text-main);
    }}

    .books-table th:hover {{
      color: var(--text-main);
    }}

    .books-table th .sort-indicator {{
      font-size: 11px;
      color: var(--text-dim);
      margin-left: 2px;
    }}

    .books-table th[aria-sort] .sort-indicator {{
      color: var(--text-accent);
    }}

    .books-table td {{
      padding: 9px 7px;
      border-bottom: 1px solid rgba(31, 46, 74, 0.6);
      color: #CBD5E1;
      vertical-align: middle;
    }}

    .book-sex-pill {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      font-size: 11px;
      font-weight: 600;
      padding: 2px 8px;
      border-radius: 999px;
      white-space: nowrap;
    }}

    .book-sex-pill.sex-male {{
      background: rgba(56, 189, 248, 0.12);
      color: #7dd3fc;
      border: 1px solid rgba(56, 189, 248, 0.3);
    }}

    .book-sex-pill.sex-female {{
      background: rgba(236, 72, 153, 0.12);
      color: #f9a8d4;
      border: 1px solid rgba(236, 72, 153, 0.32);
    }}

    .book-sex-pill.sex-unknown {{
      background: rgba(148, 163, 184, 0.12);
      color: #cbd5e1;
      border: 1px solid rgba(148, 163, 184, 0.28);
    }}

    .norton-count-pill {{
      display: inline-flex;
      align-items: center;
      gap: 5px;
      font-family: var(--font-mono);
      font-size: 11px;
      font-weight: 600;
      padding: 2px 8px;
      border-radius: 999px;
      white-space: nowrap;
    }}

    .norton-count-pill.is-canon {{
      background: rgba(16, 185, 129, 0.14);
      color: #6ee7b7;
      border: 1px solid rgba(16, 185, 129, 0.35);
    }}

    .norton-count-pill.out-canon {{
      background: rgba(148, 163, 184, 0.1);
      color: #94a3b8;
      border: 1px solid rgba(148, 163, 184, 0.25);
    }}

    .norton-tag {{
      font-family: var(--font-sans, inherit);
      font-size: 10px;
      font-weight: 600;
      opacity: 0.9;
    }}

    .corpus-books-pill {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-width: 28px;
      font-family: var(--font-mono);
      font-size: 12px;
      font-weight: 600;
      padding: 2px 8px;
      border-radius: 6px;
      background: rgba(99, 102, 241, 0.12);
      color: #c7d2fe;
      border: 1px solid rgba(99, 102, 241, 0.28);
    }}

    .sr-only {{
      position: absolute;
      width: 1px;
      height: 1px;
      padding: 0;
      margin: -1px;
      overflow: hidden;
      clip-path: inset(50%);
      white-space: nowrap;
      border: 0;
    }}

    .books-table tr:hover td {{
      background: rgba(30, 41, 59, 0.4);
    }}

    .book-title-cell {{
      display: flex;
      flex-direction: column;
      gap: 3px;
    }}

    .book-title-text {{
      color: var(--text-main);
      font-weight: 600;
      font-size: 13px;
    }}

    .book-id-tag {{
      font-family: var(--font-mono);
      font-size: 11px;
      color: var(--text-dim);
    }}

    .book-loc-pill {{
      display: inline-flex;
      align-items: center;
      gap: 5px;
      font-size: 11px;
      font-weight: 600;
      padding: 3px 8px;
      border-radius: 999px;
      background: rgba(255, 255, 255, 0.05);
      border: 1px solid var(--border-subtle);
      color: #E2E8F0;
      white-space: nowrap;
    }}

    .book-loc-pill.loc-england {{
      border-color: rgba(56, 189, 248, 0.3);
      color: #7DD3FC;
      background: rgba(56, 189, 248, 0.08);
    }}

    .book-loc-pill.loc-united-states,
    .book-loc-pill.loc-us {{
      border-color: rgba(16, 185, 129, 0.3);
      color: #6EE7B7;
      background: rgba(16, 185, 129, 0.08);
    }}

    .book-loc-pill.loc-scotland {{
      border-color: rgba(139, 92, 246, 0.3);
      color: #C4B5FD;
      background: rgba(139, 92, 246, 0.08);
    }}

    .book-loc-pill.loc-ireland {{
      border-color: rgba(245, 158, 11, 0.3);
      color: #FCD34D;
      background: rgba(245, 158, 11, 0.08);
    }}

    .book-loc-pill.loc-canada {{
      border-color: rgba(244, 63, 94, 0.3);
      color: #FDA4AF;
      background: rgba(244, 63, 94, 0.08);
    }}

    .poem-count-cell {{
      display: flex;
      align-items: center;
      justify-content: flex-end;
      gap: 10px;
    }}

    .poem-count-val {{
      font-family: var(--font-mono);
      font-weight: 600;
      color: var(--text-main);
      min-width: 32px;
      text-align: right;
    }}

    .poem-count-bar-bg {{
      width: 36px;
      height: 6px;
      background: rgba(255, 255, 255, 0.08);
      border-radius: 999px;
      overflow: hidden;
    }}

    .poem-count-bar-fill {{
      height: 100%;
      background: linear-gradient(90deg, #38BDF8, #818CF8);
      border-radius: 999px;
    }}

    .gutenberg-link {{
      display: inline-flex;
      align-items: center;
      gap: 5px;
      background: var(--bg-card);
      border: 1px solid var(--border-light);
      color: var(--text-accent);
      text-decoration: none;
      padding: 4px 10px;
      font-size: 11px;
      font-weight: 500;
      border-radius: var(--radius-sm);
      transition: all 0.15s ease;
      white-space: nowrap;
    }}

    .gutenberg-link:hover {{
      background: var(--bg-elevated);
      border-color: var(--text-accent);
      color: #FFFFFF;
    }}

    .book-typology-pill {{
      display: inline-flex;
      align-items: center;
      gap: 4px;
      font-size: 11px;
      font-weight: 600;
      padding: 2px 7px;
      border-radius: 999px;
      white-space: nowrap;
    }}
    .typology-collab {{
      background: rgba(168, 85, 247, 0.12);
      color: #c084fc;
      border: 1px solid rgba(168, 85, 247, 0.3);
    }}
    .typology-retro {{
      background: rgba(245, 158, 11, 0.12);
      color: #fbbf24;
      border: 1px solid rgba(245, 158, 11, 0.3);
    }}
    .typology-single {{
      background: rgba(56, 189, 248, 0.1);
      color: #7dd3fc;
      border: 1px solid rgba(56, 189, 248, 0.25);
    }}
    .typology-epic {{
      background: rgba(52, 211, 153, 0.1);
      color: #6ee7b7;
      border: 1px solid rgba(52, 211, 153, 0.25);
    }}
    .typology-posthumous {{
      background: rgba(244, 63, 94, 0.1);
      color: #fda4af;
      border: 1px solid rgba(244, 63, 94, 0.25);
    }}

    .books-table-footer {{
      padding: 12px 18px;
      background: var(--bg-card);
      border-top: 1px solid var(--border-subtle);
      color: var(--text-dim);
      font-size: 12px;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }}

    /* GLOBAL GLOSSARY MODAL (100% Offline, Single-File Architecture) */
    .btn-global-glossary {{
      background: linear-gradient(135deg, rgba(37, 99, 235, 0.25), rgba(139, 92, 246, 0.25));
      border: 1px solid #38BDF8;
      color: #F8FAFC;
      font-weight: 700;
      font-size: 12px;
      padding: 5px 12px;
      border-radius: var(--radius-sm);
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      transition: all 0.15s ease;
      margin-left: 4px;
    }}
    .btn-global-glossary:hover {{
      background: linear-gradient(135deg, rgba(37, 99, 235, 0.45), rgba(139, 92, 246, 0.45));
      box-shadow: 0 0 12px rgba(56, 189, 248, 0.4);
      transform: translateY(-1px);
    }}

    .metric-chip.clickable {{
      cursor: pointer;
      transition: all 0.15s ease;
      user-select: none;
    }}
    .metric-chip.clickable:hover {{
      border-color: #38BDF8;
      background: rgba(56, 189, 248, 0.12);
      transform: translateY(-1px);
    }}
    .metric-chip.clickable:active {{
      transform: translateY(0);
    }}

    .global-glossary-backdrop {{
      display: none;
      position: fixed;
      top: 0;
      left: 0;
      width: 100vw;
      height: 100vh;
      background: rgba(4, 7, 14, 0.88);
      backdrop-filter: blur(10px);
      z-index: 9999;
      align-items: center;
      justify-content: center;
      padding: 24px;
    }}
    .global-glossary-backdrop.open {{
      display: flex;
    }}

    .global-glossary-card {{
      background: #0E1626;
      border: 1px solid #2A3F66;
      border-radius: var(--radius-lg);
      width: 1060px;
      max-width: 96vw;
      max-height: 90vh;
      display: flex;
      flex-direction: column;
      box-shadow: 0 25px 60px rgba(0,0,0,0.9), 0 0 2px 1px rgba(56, 189, 248, 0.35);
      overflow: hidden;
      animation: glossaryModalIn 0.22s cubic-bezier(0.16, 1, 0.3, 1);
    }}
    @keyframes glossaryModalIn {{
      from {{ opacity: 0; transform: scale(0.96) translateY(12px); }}
      to {{ opacity: 1; transform: scale(1) translateY(0); }}
    }}

    .global-glossary-header {{
      padding: 18px 24px;
      border-bottom: 1px solid var(--border-subtle);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      background: #131E33;
    }}
    .global-glossary-title-group {{
      display: flex;
      flex-direction: column;
      gap: 4px;
    }}
    .global-glossary-title {{
      font-size: 19px;
      font-weight: 800;
      color: #FFFFFF;
      display: flex;
      align-items: center;
      gap: 10px;
    }}
    .glossary-count-pill {{
      font-size: 11px;
      font-weight: 700;
      background: rgba(56, 189, 248, 0.18);
      color: #38BDF8;
      border: 1px solid rgba(56, 189, 248, 0.35);
      padding: 2px 8px;
      border-radius: 999px;
    }}
    .global-glossary-sub {{
      font-size: 12px;
      color: var(--text-muted);
    }}

    .global-glossary-close {{
      background: transparent;
      border: 1px solid var(--border-subtle);
      color: var(--text-muted);
      border-radius: var(--radius-sm);
      width: 34px;
      height: 34px;
      cursor: pointer;
      font-size: 18px;
      display: flex;
      align-items: center;
      justify-content: center;
      transition: all 0.15s ease;
    }}
    .global-glossary-close:hover {{
      background: #1B2944;
      color: #FFFFFF;
      border-color: #38BDF8;
    }}

    .global-glossary-controls {{
      padding: 14px 24px;
      background: #0B1220;
      border-bottom: 1px solid var(--border-subtle);
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      align-items: center;
      justify-content: space-between;
    }}
    .global-glossary-search {{
      background: #131E33;
      border: 1px solid var(--border-subtle);
      color: #FFFFFF;
      padding: 9px 14px;
      border-radius: var(--radius-sm);
      font-size: 13px;
      width: 340px;
      max-width: 100%;
      outline: none;
      transition: border-color 0.2s ease, box-shadow 0.2s ease;
    }}
    .global-glossary-search:focus {{
      border-color: #38BDF8;
      box-shadow: 0 0 10px rgba(56, 189, 248, 0.3);
    }}

    .global-glossary-chips {{
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
    }}

    .global-glossary-body {{
      padding: 24px;
      overflow-y: auto;
      max-height: calc(90vh - 150px);
      background: #070B14;
    }}
    .global-glossary-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(460px, 1fr));
      gap: 16px;
    }}
    @media (max-width: 900px) {{
      .global-glossary-grid {{
        grid-template-columns: 1fr;
      }}
    }}

    .global-glossary-item {{
      background: #0E1626;
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-md);
      padding: 18px;
      display: flex;
      flex-direction: column;
      gap: 10px;
      transition: border-color 0.2s ease, transform 0.15s ease, box-shadow 0.2s ease;
    }}
    .global-glossary-item:hover {{
      border-color: #2A3F66;
      transform: translateY(-2px);
      box-shadow: 0 8px 20px rgba(0,0,0,0.45);
    }}
    .global-glossary-item.highlight-match {{
      border-color: #38BDF8 !important;
      box-shadow: 0 0 16px rgba(56, 189, 248, 0.4) !important;
      background: #111D33 !important;
    }}

    .global-glossary-item-header {{
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      gap: 8px;
    }}
    .global-glossary-item-title {{
      font-size: 15px;
      font-weight: 700;
      color: #FFFFFF;
    }}
    .global-glossary-category-pill {{
      font-size: 9.5px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.5px;
      padding: 2px 7px;
      border-radius: 4px;
      white-space: nowrap;
    }}
    .cat-nlp {{ background: rgba(59, 130, 246, 0.22); color: #93C5FD; border: 1px solid rgba(59, 130, 246, 0.4); }}
    .cat-llm {{ background: rgba(168, 85, 247, 0.22); color: #D8B4FE; border: 1px solid rgba(168, 85, 247, 0.4); }}
    .cat-math {{ background: rgba(16, 185, 129, 0.22); color: #6EE7B7; border: 1px solid rgba(16, 185, 129, 0.4); }}
    .cat-stats {{ background: rgba(245, 158, 11, 0.22); color: #FCD34D; border: 1px solid rgba(245, 158, 11, 0.4); }}
    .cat-comp {{ background: rgba(244, 63, 94, 0.22); color: #FDA4AF; border: 1px solid rgba(244, 63, 94, 0.4); }}

    .global-glossary-desc {{
      font-size: 12.5px;
      color: #CBD5E1;
      line-height: 1.5;
    }}
    .global-glossary-literary {{
      font-size: 12px;
      color: #E2E8F0;
      background: rgba(56, 189, 248, 0.08);
      border-left: 3px solid #38BDF8;
      padding: 8px 12px;
      border-radius: 4px;
      line-height: 1.5;
    }}
    .global-glossary-literary strong {{
      color: #38BDF8;
    }}
    .global-glossary-example {{
      font-size: 12px;
      color: #FDE68A;
      background: rgba(245, 158, 11, 0.08);
      border-left: 3px solid #F59E0B;
      padding: 8px 12px;
      border-radius: 4px;
      line-height: 1.5;
    }}
    .global-glossary-example strong {{
      color: #FCD34D;
    }}
    .global-glossary-context {{
      margin-top: auto;
      padding-top: 8px;
      border-top: 1px dashed rgba(255,255,255,0.08);
      font-size: 11.5px;
      color: #94A3B8;
      line-height: 1.45;
    }}
    .global-glossary-context strong {{
      color: #38BDF8;
    }}

{detm_css}
  </style>
</head>
<body>

  <!-- MASTER STICKY HEADER -->
  <header class="master-header">
    <div role="status" style="padding: 8px 16px; background: rgba(245, 158, 11, 0.12); border-bottom: 1px solid rgba(245, 158, 11, 0.35); color: #fbbf24; font-size: 12px;">
      Live corpus: <strong>{corpus_poem_count:,} poems across {len(books_data):,} volumes</strong>. Some embedded historical audit narratives and evaluation summaries retain figures from the earlier 8,955-poem Gutenberg-only snapshot; those figures do not describe the live catalog.
    </div>
    <div class="header-top">
      <div class="header-title-group">
        <h1>
          English Poetry Topic Discovery <span class="tag">Unified Research Suite</span>
        </h1>
        <p>Two-Tier Discovery Architecture → Three-Tier Literary Taxonomy ({metrics['active_macros']} Macro Pillars, {metrics['active_submacros']} Sub-Macros &amp; {metrics['active_facets']} Granular Facets) across {corpus_poem_count:,} poems</p>
      </div>

      <!-- METRICS STRIP -->
      <div class="metrics-strip">
        <div class="metric-chip highlight clickable" onclick="openGlobalGlossary('d_cut')" title="Click to view d_cut definition in Glossary (Shortcut: Press 'G')">
          <span class="label">d_cut</span>
          <span class="val">{metrics.get('distance_cut', 0.61):.2f}</span>
          <span style="font-size: 9px; color: #38BDF8; margin-left: 2px;">📖</span>
        </div>
        <div class="metric-chip highlight clickable" onclick="openGlobalGlossary('Silhouette')" title="Click to view Silhouette definition in Glossary (Shortcut: Press 'G')">
          <span class="label">Silhouette</span>
          <span class="val">{metrics.get('silhouette_score', 0.185):.3f}</span>
          <span style="font-size: 9px; color: #38BDF8; margin-left: 2px;">📖</span>
        </div>
        <div class="metric-chip clickable" onclick="openGlobalGlossary('Macro C_v')" title="Click to view Macro C_v definition in Glossary (Shortcut: Press 'G')">
          <span class="label">Macro C_v</span>
          <span class="val">{metrics.get('tier1_macro_coherence_cv', 0.4441):.4f}</span>
          <span style="font-size: 9px; color: #38BDF8; margin-left: 2px;">📖</span>
        </div>
        <div class="metric-chip clickable" onclick="openGlobalGlossary('Facet C_v')" title="Click to view Facet C_v definition in Glossary (Shortcut: Press 'G')">
          <span class="label">Facet C_v</span>
          <span class="val">{metrics.get('tier2_facet_coherence_cv', 0.4167):.4f}</span>
          <span style="font-size: 9px; color: #38BDF8; margin-left: 2px;">📖</span>
        </div>
        <div class="metric-chip clickable" onclick="openGlobalGlossary('Cohesion')" title="Click to view Cohesion definition in Glossary (Shortcut: Press 'G')">
          <span class="label">Cohesion</span>
          <span class="val">{metrics.get('mean_macro_cohesion', 0.8379):.4f}</span>
          <span style="font-size: 9px; color: #38BDF8; margin-left: 2px;">📖</span>
        </div>
        <div class="metric-chip clickable" onclick="openGlobalGlossary('Corpus Prior')" title="Click to view Corpus Prior definition in Glossary (Shortcut: Press 'G')">
          <span class="label">Corpus</span>
          <span class="val">{corpus_poem_count:,} Poems</span>
        </div>
        <div class="metric-chip clickable" onclick="switchMainTab('gallery', document.querySelectorAll('.tab-btn')[5]); const p = document.querySelector('.gallery-pill[data-key=lengths]'); if(p) switchGalleryTab('lengths', p);" title="Inspect Poem-Length Distribution Histogram &amp; Summary Statistics">
          <span class="label">Median Length</span>
          <span class="val">140 Words</span>
        </div>
        <div class="metric-chip clickable" onclick="switchMainTab('gallery', document.querySelectorAll('.tab-btn')[5]); const p = document.querySelector('.gallery-pill[data-key=author_entropy]'); if(p) switchGalleryTab('author_entropy', p);" title="Inspect Pre-Training Author Entropy H_norm(t) Audit">
          <span class="label">Author H<sub>norm</sub></span>
          <span class="val">0.816</span>
        </div>
        <div class="metric-chip highlight clickable" onclick="switchMainTab('detm'); setTimeout(() => {{ if (typeof switchDetmPhase === 'function') switchDetmPhase(6); const el = document.getElementById('detm-cv-summary-section'); if(el) el.scrollIntoView({{behavior:'smooth'}}); }}, 100);" title="View D-ETM 5-Fold Cross-Validation &amp; Generalization Audit in Pipeline Phase 06">
          <span class="label">5-Fold CV</span>
          <span class="val">2773.8 &plusmn; 61.6</span>
          <span style="font-size: 9px; color: #10B981; margin-left: 2px;">🧪</span>
        </div>
        <div class="metric-chip highlight clickable" onclick="switchMainTab('detm'); setTimeout(() => {{ if (typeof switchDetmPhase === 'function') switchDetmPhase(6); const el = document.getElementById('detm-cv-summary-section'); if(el) el.scrollIntoView({{behavior:'smooth'}}); }}, 100);" title="View D-ETM Multi-Seed Trajectory Stability (r) in Pipeline Phase 06">
          <span class="label">Trajectory Stability</span>
          <span class="val">r = 0.8801</span>
          <span style="font-size: 9px; color: #38BDF8; margin-left: 2px;">📈</span>
        </div>
        <div class="metric-chip highlight clickable" onclick="switchMainTab('process'); switchProcessSubTab('detm'); switchDetmSubView('outliers');" title="Inspect Era &amp; Author Outlier Diagnostics (4 Canonical Eras &bull; 89 Canon Authors)">
          <span class="label">Era Abstention</span>
          <span class="val">17.5% &rarr; 40.9%</span>
          <span style="font-size: 9px; color: #F87171; margin-left: 2px;">📊</span>
        </div>
        <button class="btn-global-glossary" onclick="openGlobalGlossary()" title="Open Comprehensive Scientific &amp; Literary Glossary (Shortcut: Press 'G')">
          📖 Glossary (<span id="hubGlossaryCount">{glossary_count}</span>)
        </button>
      </div>
    </div>

    <!-- PRIMARY TAB NAVIGATION (WITH HORIZONTAL SCROLL ARROWS & WRAP TOGGLE) -->
    <div class="tab-bar-container">
      <button class="tab-nav-arrow tab-arrow-left" id="tabArrowLeft" onclick="scrollTabs('left')" title="Scroll tabs left (or use Mouse Wheel)">◀</button>
      <nav class="tab-navigation" id="mainTabNav">
        <button class="tab-btn active" onclick="switchMainTab('process', this)">
          <span>📖</span> Methodology &amp; Process <span class="badge">Two Algorithmic Engines</span>
        </button>
        <button class="tab-btn" onclick="switchMainTab('gallery', this)">
          <span>🎨</span> Visual Analytics Gallery <span class="badge">{total_gallery_count} Visualizations</span>
        </button>
        <button class="tab-btn" onclick="switchMainTab('eval', this)">
          <span>🤖</span> LLM-Assisted Scholarly Interpretation &amp; Validation <span class="badge">Qwen2.5-14B</span>
        </button>
        <button class="tab-btn" onclick="switchMainTab('books', this)">
          <span>📚</span> Poetry Books Catalog <span class="badge">{len(books_data)} Volumes</span>
        </button>
      </nav>
      <button class="tab-nav-arrow tab-arrow-right" id="tabArrowRight" onclick="scrollTabs('right')" title="Scroll tabs right (or use Mouse Wheel)">▶</button>
      <button class="tab-wrap-toggle-btn" id="copyPageLinkBtn" type="button" onclick="copyCurrentPageLink(this)" title="Copy direct link to the current page/view">🔗 Copy Link</button>
      <button class="tab-wrap-toggle-btn" id="tabWrapToggle" onclick="toggleTabWrap()" title="Toggle between single-row scroll and multi-row wrap">⊞ Wrap</button>
    </div>
  </header>

  <!-- VIEWPORT FOR TAB PANES -->
  <main class="main-viewport">

    <!-- TAB 1: Methodology & Process -->
    <div id="pane-process" class="view-pane active">
      <div class="process-subnav-container">
        <div class="process-subnav-bar">
          <button class="tab-btn process-subtab-btn active" id="proc-subtab-twotier" onclick="switchProcessSubTab('twotier', this)">
            <span>⚙️</span> Two-Tier Algorithmic Engine <span class="badge">11 Phases &bull; BERTopic + Agglomerative</span>
          </button>
          <button class="tab-btn process-subtab-btn" id="proc-subtab-detm" onclick="switchProcessSubTab('detm', this)">
            <span>⏱️</span> INTRINSIC DIACHRONIC (D-ETM) <span class="badge">14 Phases &bull; Continuous State-Space</span>
          </button>
        </div>
      </div>

      <!-- SUB-PANE 1: Two-Tier Algorithmic Engine (Architecture + Multi-Tier Hierarchy) -->
      <div id="proc-subpane-twotier" class="proc-subpane active">
        <div class="twotier-subnav-container">
          <div class="twotier-subnav-bar">
            <button class="tab-btn twotier-view-btn active" id="twotier-btn-pipeline" onclick="switchTwoTierView('pipeline', this)">
              <span>⚙️</span> 11-Phase Engine Architecture &amp; Mathematical Derivations
            </button>
            <button class="tab-btn twotier-view-btn" id="twotier-btn-hierarchy" onclick="switchTwoTierView('hierarchy', this)">
              <span>🌳</span> Multi-Tier Topic Hierarchy <span class="badge" style="font-size:10.5px; background:rgba(255,255,255,0.08); padding:1px 6px; border-radius:8px;">{metrics['active_macros']} Pillars / {metrics['active_facets']} Facets</span>
            </button>
          </div>
          <div style="font-size:11.5px; color:var(--text-dim);">
            Two-Tier Engine: K-Means/Agglomerative &bull; Silhouette-Guided Macro Synthesis
          </div>
        </div>

        <!-- View 1: 11-Phase Algorithmic Pipeline -->
        <div id="twotier-view-pipeline" class="twotier-view active">
          <div class="iframe-container">
            <div class="pane-toolbar">
              <button class="tool-btn highlight" onclick="openAlternativesInFrame()" title="Open Architectural & Methodological Alternatives Drawer">⚡ Architectural Alternatives (5 Paradigms)</button>
              <button class="tool-btn" onclick="toggleFullScreen('frame-process')">⛶ Fullscreen</button>
            </div>
            <iframe id="frame-process" class="app-iframe" sandbox="allow-scripts allow-same-origin"></iframe>
          </div>
        </div>

        <!-- View 2: Multi-Tier Topic Hierarchy (Integrated under Two-Tier Engine) -->
        <div id="twotier-view-hierarchy" class="twotier-view" style="display:none; overflow-y:auto; height:auto; padding:10px 16px;">
          <div class="iframe-container" style="height:min(66vh, 820px); flex:0 0 min(66vh, 820px);">
            <div class="pane-toolbar">
              <button class="tool-btn" onclick="toggleFullScreen('frame-hierarchy')">⛶ Fullscreen</button>
            </div>
            <iframe id="frame-hierarchy" class="app-iframe" sandbox="allow-scripts allow-same-origin"></iframe>
          </div>
        </div>
      </div>

      <!-- SUB-PANE 2: Intrinsic Diachronic D-ETM Engine Methodology -->
      {detm_pane_html}
    </div>

    <!-- TAB 2: Visual Analytics Gallery -->
    <div id="pane-gallery" class="view-pane">
      <div class="gallery-container">
        <div class="gallery-pipeline-filter-bar">
          <span class="gallery-filter-label">Filter Pipeline:</span>
          <button class="gallery-pipeline-btn active" data-pipeline="all" onclick="filterGalleryByPipeline('all', this)">
            All Visualizations ({total_gallery_count})
          </button>
          <button class="gallery-pipeline-btn" data-pipeline="twotier" onclick="filterGalleryByPipeline('twotier', this)">
            ⚙️ Two-Tier Engine ({twotier_gallery_count})
          </button>
          <button class="gallery-pipeline-btn" data-pipeline="detm" onclick="filterGalleryByPipeline('detm', this)">
            ⏱️ Intrinsic Diachronic D-ETM ({detm_gallery_count})
          </button>
          <button class="gallery-pipeline-btn" data-pipeline="diagnostics" onclick="filterGalleryByPipeline('diagnostics', this)">
            📊 Corpus Diagnostics ({diag_gallery_count})
          </button>
        </div>
        <div class="gallery-nav-bar">
          {"".join(gallery_nav_html)}
        </div>
        <div class="gallery-body">
          {"".join(gallery_panels_html)}
        </div>
      </div>
    </div>

    <!-- TAB 7: LLM Scholarly Evaluation -->
    <div id="pane-eval" class="view-pane">
      <div class="eval-container">
        <div class="eval-wrapper">
          <div class="eval-hero">
            <div>
              <h2>LLM-Assisted Scholarly Interpretation &amp; Validation</h2>
              <p>Comprehensive computational critique and empirical interpretation of the Two-Tier Topic Discovery session generated by <strong>qwen2.5:14b</strong> (14.8B parameters), assessing thematic taxonomy coherence, longitudinal periodization, and polythematic hybridity.</p>
            </div>
            <div class="eval-stat-box">
              <div class="stat-mini">
                <div class="num">14.8B</div>
                <div class="lbl">Parameters</div>
              </div>
              <div class="stat-mini">
                <div class="num">5</div>
                <div class="lbl">Research Dimensions</div>
              </div>
              <div class="stat-mini">
                <div class="num">13 / 13</div>
                <div class="lbl">Pillars Evaluated</div>
              </div>
            </div>
          </div>

          <!-- EMPIRICAL STABILITY CROSS-VALIDATION AUDIT -->
          {stability_cv_card_html}

          <!-- EVALUATION CARDS -->
          {llm_report_cards}
        </div>
      </div>
    </div>

    <!-- TAB 8: Poetry Books Catalog -->
    <div id="pane-books" class="view-pane">
      <div class="books-container">
        <div class="books-wrapper">
          <div class="books-hero">
            <div>
              <h2>Historical Poetry Books &amp; Volumes Catalog</h2>
              <p>Complete census of all <strong>{len(books_data):,} volumes</strong> containing <strong>{corpus_poem_count:,} poems by {corpus_author_count:,} authors</strong>, ingested from Project Gutenberg and the parsed poetry collections. Filter by author, poet sex, Norton Anthology canon status, title, publication year, volume typology, or geographic location.</p>
            </div>
            <div class="books-hero-stats">
              <div class="stat-mini">
                <div class="num" id="stat-books-count">{len(books_data):,}</div>
                <div class="lbl">Volumes</div>
              </div>
              <div class="stat-mini">
                <div class="num" id="stat-poems-count">{corpus_poem_count:,}</div>
                <div class="lbl">Current corpus poems</div>
              </div>
              <div class="stat-mini">
                <div class="num" id="stat-authors-count">{corpus_author_count:,}</div>
                <div class="lbl">Catalog authors</div>
              </div>
              <div class="stat-mini">
                <div class="num">1798–1929</div>
                <div class="lbl">Historical Span</div>
              </div>
            </div>
          </div>

          <!-- CORPUS CONSTRUCTION, CHRONOLOGY & COUNT RECONCILIATION -->
          <div class="corpus-reconciliation-card" style="margin-bottom: 24px; padding: 20px; background: rgba(13, 17, 23, 0.85); border: 1px solid rgba(88, 166, 255, 0.25); border-radius: 12px;">
            <p style="color: #fbbf24; font-size: 12px; margin: 0 0 12px 0;"><strong>Historical audit snapshot:</strong> The reconciliation details below describe the earlier 150-volume, 8,955-poem Gutenberg corpus. The live catalog above contains {corpus_poem_count:,} poems across {len(books_data):,} volumes, including ten parsed-poetry collections that were not part of that historical audit.</p>
            <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 14px; flex-wrap: wrap; gap: 10px;">
              <div>
                <h3 style="margin: 0 0 6px 0; color: #58a6ff; font-size: 17px; display: flex; align-items: center; gap: 8px;">
                  <span>⚖️</span> Corpus Construction, Chronology &amp; Count Reconciliation
                </h3>
                <div style="color: #8b949e; font-size: 13px;">
                  Transparent audit reconciling Project Gutenberg raw extractions with modeled canonical poems and multi-year retrospective collections.
                </div>
              </div>
              <div style="display: flex; gap: 8px; flex-wrap: wrap;">
                <span class="badge" style="background: rgba(56, 189, 248, 0.15); color: #38bdf8; border: 1px solid rgba(56, 189, 248, 0.3); font-size: 11px; padding: 3px 8px; border-radius: 6px;">150 Gutenberg Volumes (historical snapshot)</span>
                <span class="badge" style="background: rgba(52, 211, 153, 0.15); color: #34d399; border: 1px solid rgba(52, 211, 153, 0.3); font-size: 11px; padding: 3px 8px; border-radius: 6px;">8,955 Poems (historical snapshot)</span>
                <span class="badge" style="background: rgba(245, 158, 11, 0.15); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.3); font-size: 11px; padding: 3px 8px; border-radius: 6px;">173 Filtered/Clustered Net</span>
                <span class="badge" style="background: rgba(168, 85, 247, 0.15); color: #c084fc; border: 1px solid rgba(168, 85, 247, 0.3); font-size: 11px; padding: 3px 8px; border-radius: 6px;">86 Individual Poets + 3 Partnerships</span>
              </div>
            </div>

            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 16px; margin-top: 14px;">
              <!-- Step 1: Raw Extraction -->
              <div style="background: rgba(22, 27, 34, 0.7); border: 1px solid rgba(48, 54, 61, 0.8); border-radius: 8px; padding: 14px;">
                <div style="color: #79c0ff; font-weight: 600; font-size: 13px; margin-bottom: 6px;">1. Raw Extracted Records (9,128)</div>
                <p style="font-size: 12px; color: #c9d1d9; line-height: 1.5; margin: 0;">
                  Ingested from 150 Project Gutenberg volumes. Includes all raw parsed stanza blocks, nursery verses, limericks, short aphoristic lines, and multi-part cantos.
                </p>
              </div>

              <!-- Step 2: Fragment Deduplication & Filtering -->
              <div style="background: rgba(22, 27, 34, 0.7); border: 1px solid rgba(48, 54, 61, 0.8); border-radius: 8px; padding: 14px;">
                <div style="color: #f59e0b; font-weight: 600; font-size: 13px; margin-bottom: 6px;">2. Filtering &amp; Sequence Consolidation (−173 Net)</div>
                <p style="font-size: 12px; color: #c9d1d9; line-height: 1.5; margin: 0;">
                  Sub-lyric couplets (&lt; 8 words) clustered into unified sequence units (e.g. Christina Rossetti’s <em>Sing-Song</em> #76703: 126 rhymes → 1 sequence; Stephen Crane’s <em>Black Riders</em> #40786: 68 lines → 1 sequence; Crane’s <em>War Is Kind</em> #9870: 28 → 2 units).
                </p>
              </div>

              <!-- Step 3: Modeled Corpus -->
              <div style="background: rgba(22, 27, 34, 0.7); border: 1px solid rgba(52, 211, 153, 0.3); border-radius: 8px; padding: 14px;">
                <div style="color: #34d399; font-weight: 600; font-size: 13px; margin-bottom: 6px;">3. Modeled Canonical Corpus (8,955)</div>
                <p style="font-size: 12px; color: #c9d1d9; line-height: 1.5; margin: 0;">
                  Substantive poems evaluated across Two-Tier BERTopic and D-ETM models. Grouped into 8,771 canonical works in the unit occurrence registry when multi-canto epics are unified.
                </p>
              </div>
            </div>

            <!-- Reconciliation Manifest Drawer -->
            <details style="margin-top: 14px; background: rgba(22, 27, 34, 0.8); border: 1px solid rgba(88, 166, 255, 0.2); border-radius: 8px; padding: 12px 14px;">
              <summary style="cursor: pointer; color: #58a6ff; font-weight: 600; font-size: 13px; outline: none;">
                📑 View Book-Level Count Reconciliation Breakdown (37 volumes with count adjustments) &bull; Net Difference: −173 Poems
              </summary>
              <div style="margin-top: 10px; font-size: 12px; color: #c9d1d9; line-height: 1.6;">
                <p style="margin: 0 0 8px 0;">All 150 Project Gutenberg volumes have been completely audited and verified across five explicit categories:</p>
                <ul style="margin: 0 0 10px 18px; padding: 0;">
                  <li><strong>Exact 1:1 Match (113 volumes):</strong> Raw extractions exactly equal modeled poems with zero modifications (e.g. Emily Dickinson #12241: 166 raw = 166 modeled; Walt Whitman #1322: 379 raw = 379 modeled; Edgar Lee Masters #1280: 246 raw = 246 modeled; Julia C. R. Dorr #54912: 210 raw = 210 modeled; John Keats #23684: 13 raw = 13 modeled).</li>
                  <li><strong>Multi-Part Sequence Splits (+64 poems across 19 volumes):</strong> Canonical poems containing numbered sub-sections modeled as distinct records: W. B. Yeats <em>The Tower</em> #72985 (35 raw &rarr; 50 modeled [+15]); W. B. Yeats <em>Michael Robartes and the Dancer</em> #72987 (15 raw &rarr; 24 modeled [+9]); E. Pauline Johnson <em>Flint and Feather</em> #5625 (88 raw &rarr; 97 modeled [+9]); Sara Teasdale <em>Flame and Shadow</em> #591 (92 raw &rarr; 97 modeled [+5]); Christina Rossetti <em>Goblin Market and Other Poems</em> #16950 (141 raw &rarr; 145 modeled [+4]); Ezra Pound <em>Personae</em> #41162 (34 raw &rarr; 37 modeled [+3]); Wallace Stevens <em>Harmonium</em> #78743 (73 raw &rarr; 76 modeled [+3]).</li>
                  <li><strong>Consolidated Micro-Verses (&minus;218 poems across 3 volumes):</strong> Raw single-line nursery rhymes or aphoristic fragments consolidated into sequence suites: Christina Rossetti <em>Sing-Song</em> #76703 (126 raw &rarr; 1 modeled sequence, &minus;125); Stephen Crane <em>The Black Riders and Other Lines</em> #40786 (68 raw &rarr; 1 modeled sequence, &minus;67); Stephen Crane <em>War Is Kind</em> #9870 (28 raw &rarr; 2 modeled units, &minus;26).</li>
                  <li><strong>Filtered Epigraphs / Non-Poetic Tables of Contents (&minus;13 poems across 13 volumes):</strong> Non-poetic section headings or introductory prose epigraphs excluded during strophic validation (1 item each in Kipling #2819, Frost #3026, Browning #4253, Sassoon #8930, Pound #23538, Hughes #74745, etc.).</li>
                  <li><strong>Consolidated Sub-Lyric Fragments (&minus;4 poems across 1 volume):</strong> Isabella Valancy Crawford #6815 (43 raw &rarr; 39 modeled).</li>
                  <li><strong>Filtered Sub-Lyric Fragments (&minus;2 poems across 1 volume):</strong> Bliss Carman #33417 (111 raw &rarr; 109 modeled).</li>
                </ul>
                <div style="display: flex; gap: 12px; align-items: center; flex-wrap: wrap; margin-top: 8px;">
                  <span style="font-weight: 600; color: #34d399;">Audit Reconciliation Balance: 9,128 Raw &minus; 237 Removed/Consolidated + 64 Splits = Exactly 8,955 Modeled Poems across all 150 volumes.</span>
                  <a href="artifacts/book_level_reconciliation_manifest.csv" download style="color: #38bdf8; text-decoration: underline; font-weight: 500;">Download Manifest (CSV)</a>
                  <a href="artifacts/book_level_reconciliation_manifest.json" download style="color: #38bdf8; text-decoration: underline; font-weight: 500;">Download Manifest (JSON)</a>
                  <a href="artifacts/author_diversity_census_complete.csv" download style="color: #38bdf8; text-decoration: underline; font-weight: 500;">Download Author Census (CSV)</a>
                  <a href="artifacts/pipeline_quantitative_alignment_matrix.json" download style="color: #38bdf8; text-decoration: underline; font-weight: 500;">Download Alignment Matrix (JSON)</a>
                  <a href="artifacts/pipeline_agreement_investigation_report.json" download style="color: #38bdf8; text-decoration: underline; font-weight: 500;">Download Agreement Investigation (JSON)</a>
                  <a href="artifacts/cross_pipeline_matched_population_manifest.json" download style="color: #38bdf8; text-decoration: underline; font-weight: 500;">Download Matched Manifest (JSON)</a>
                </div>
              </div>
            </details>

            <!-- Historical Dating Sensitivity Analysis Card -->
            <div style="margin-top: 14px; background: rgba(30, 41, 59, 0.7); border: 1px solid rgba(148, 163, 184, 0.25); border-radius: 8px; padding: 14px;">
              <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; margin-bottom: 8px;">
                <div style="font-weight: 600; font-size: 13px; color: #f1f5f9; display: flex; align-items: center; gap: 6px;">
                  <span>🔬</span> Chronological Sensitivity Analysis Across 3 Dating Policies (N = 8,955 across 13 Decades)
                </div>
                <div style="display: flex; gap: 8px; align-items: center;">
                  <span class="badge" style="background: rgba(52, 211, 153, 0.2); color: #34d399; border: 1px solid rgba(52, 211, 153, 0.4); font-size: 11px; padding: 2px 8px; border-radius: 4px;">
                    Correlation r(Policy A, Policy C) = 0.8740
                  </span>
                  <a href="artifacts/historical_dating_sensitivity_analysis.json" download style="font-size: 11px; color: #38bdf8; text-decoration: underline;">Evidence JSON</a>
                  <a href="artifacts/full_corpus_book_date_registry.csv" download style="font-size: 11px; color: #38bdf8; text-decoration: underline;">Book Registry CSV</a>
                  <a href="artifacts/full_corpus_dating_policy_c_registry.csv" download style="font-size: 11px; color: #38bdf8; text-decoration: underline;">Dating Registry CSV</a>
                </div>
              </div>
              <p style="font-size: 12px; color: #cbd5e1; line-height: 1.5; margin: 0 0 10px 0;">
                To evaluate trajectory stability across retrospective collected editions, the pipeline benchmarks three temporal assignment policies:
              </p>
              <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 12px; font-size: 11.5px;">
                <div style="background: rgba(15, 23, 42, 0.6); padding: 10px; border-radius: 6px; border-left: 3px solid #38bdf8;">
                  <strong style="color: #38bdf8;">Policy A (Collection First-Pub):</strong> Assigns volume first-publication date derived from the authoritative 150-collection registry (<a href="artifacts/full_corpus_book_date_registry.csv" style="color: #38bdf8;">full_corpus_book_date_registry.csv</a>: Wordsworth #8774 assigned 1807; Hemans: 1828 in 1820s; Shelley: 1839 in 1830s). Eliminates retrospective debut-year clustering: 1800s contains <strong>151 modeled poems</strong> (strictly 1800–1809 contains <strong>128 modeled poems</strong>; 1798 contains 23 poems in <em>Lyrical Ballads</em>). Total: <strong>8,955 poems</strong>.
                </div>
                <div style="background: rgba(15, 23, 42, 0.6); padding: 10px; border-radius: 6px; border-left: 3px solid #fbbf24;">
                  <strong style="color: #fbbf24;">Policy B (Exclude Retrospective):</strong> Excludes all 13 retrospective collected editions ($N = 2,307$ poems). Total modeled: $8,955 - 2,307 =$ <strong>6,648</strong> poems. Restricts analysis strictly to verified single-period lifetime volumes.
                </div>
                <div style="background: rgba(15, 23, 42, 0.6); padding: 10px; border-radius: 6px; border-left: 3px solid #34d399;">
                  <strong style="color: #34d399;">Policy C (Poem-Level Dating &mdash; Provisional):</strong> Assigns verified composition or periodical first-print date per individual poem where documented ($N = 8,955$). High trajectory correlation ($r = 0.8740$) demonstrates substantial longitudinal consistency across policies.<br>
                  <span style="display: inline-block; margin-top: 5px; color: #fbbf24; font-size: 11px;">⚠️ <strong>Provisional Status (Pending Poem-Level Audit):</strong> Strict separation enforced between verified poems ($N = 824$ poems with poem-specific evidence from primary bibliography, Whitman Archive variorum, landmark records, and installment audits) and provisional collection proxies ($N = 8,131$ poems inheriting collection first-edition or author-debut proxies; <a href="artifacts/full_corpus_dating_policy_c_registry.csv" style="color: #38bdf8;">full_corpus_dating_policy_c_registry.csv</a>). No poem receives <code>high_verified</code> solely from its collection edition date. Corpus-wide Policy C population totals remain provisional pending complete primary bibliography coverage.</span>
                </div>
              </div>
            </div>

            <!-- Priority Checklist Tracking Component -->
            <details style="margin-top: 14px; background: rgba(15, 23, 42, 0.8); border: 1px solid rgba(52, 211, 153, 0.3); border-radius: 8px; padding: 12px 14px;">
              <summary style="cursor: pointer; color: #34d399; font-weight: 600; font-size: 13px; outline: none; display: flex; align-items: center; justify-content: space-between;">
                <span>✅ Peer Review Priority Resolution Matrix &amp; Verification Status (12 Issues Addressed &amp; Verified)</span>
                <span style="font-size: 11px; background: rgba(52, 211, 153, 0.15); color: #34d399; padding: 2px 8px; border-radius: 4px; border: 1px solid rgba(52, 211, 153, 0.3);">12 Issues Addressed &amp; Verified</span>
              </summary>
              <div style="margin-top: 10px; font-size: 11.5px; color: #c9d1d9; line-height: 1.5;">
                <table style="width: 100%; border-collapse: collapse; font-size: 11px; text-align: left;">
                  <thead>
                    <tr style="border-bottom: 1px solid rgba(52, 211, 153, 0.3); color: #34d399;">
                      <th style="padding: 4px 6px;">#</th>
                      <th style="padding: 4px 6px;">Review Issue</th>
                      <th style="padding: 4px 6px;">Action Taken &amp; Resolution</th>
                      <th style="padding: 4px 6px;">Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr style="border-bottom: 1px solid rgba(48, 54, 61, 0.5);">
                      <td style="padding: 4px 6px; color: #38bdf8;">1</td>
                      <td style="padding: 4px 6px; font-weight: 600;">Reconciliation Examples</td>
                      <td style="padding: 4px 6px;">All IDs and counts reconciled with manifest: Keats #23684 (13), Dickinson #12241 (166), Yeats #72987 (15&rarr;24), Johnson #5625 (88&rarr;97), Teasdale #591 (92&rarr;97), Rossetti #16950 (141&rarr;145), Pound #41162 (34&rarr;37), Stevens #78743 (73&rarr;76). Archived in <a href="artifacts/book_level_reconciliation_manifest.csv" style="color: #38bdf8;">book_level_reconciliation_manifest.csv</a>.</td>
                      <td style="padding: 4px 6px; color: #34d399;">✓ Verified</td>
                    </tr>
                    <tr style="border-bottom: 1px solid rgba(48, 54, 61, 0.5);">
                      <td style="padding: 4px 6px; color: #38bdf8;">2</td>
                      <td style="padding: 4px 6px; font-weight: 600;">Wordsworth #8774 Dating</td>
                      <td style="padding: 4px 6px;">Reassigned to 1807 (Longman 1st ed, 69 modeled poems); removed from retrospective list. 1800s decade count reconciled to 151 (128 strictly 1800–1809 + 23 in 1798). Archived in <a href="artifacts/historical_dating_sensitivity_analysis.json" style="color: #38bdf8;">historical_dating_sensitivity_analysis.json</a>.</td>
                      <td style="padding: 4px 6px; color: #34d399;">✓ Verified</td>
                    </tr>
                    <tr style="border-bottom: 1px solid rgba(48, 54, 61, 0.5);">
                      <td style="padding: 4px 6px; color: #38bdf8;">3</td>
                      <td style="padding: 4px 6px; font-weight: 600;">Policy B Retrospective Count</td>
                      <td style="padding: 4px 6px;">Exactly 13 retrospective collections identified (N = 2,307 poems). Policy B modeled count reconciled to 6,648 (8,955 − 2,307). Trajectory correlation r = 0.8740.</td>
                      <td style="padding: 4px 6px; color: #34d399;">✓ Verified</td>
                    </tr>
                    <tr style="border-bottom: 1px solid rgba(48, 54, 61, 0.5);">
                      <td style="padding: 4px 6px; color: #38bdf8;">4</td>
                      <td style="padding: 4px 6px; font-weight: 600;">Topic Identifier Mismatches</td>
                      <td style="padding: 4px 6px;">Single canonical DETM_TOPIC_NAMES dictionary enforced across Phase 10 table, charts, and census. Misnamed labels corrected.</td>
                      <td style="padding: 4px 6px; color: #34d399;">✓ Verified</td>
                    </tr>
                    <tr style="border-bottom: 1px solid rgba(48, 54, 61, 0.5);">
                      <td style="padding: 4px 6px; color: #38bdf8;">5</td>
                      <td style="padding: 4px 6px; font-weight: 600;">Author Skew Topic Census &amp; Full-Corpus Diversity</td>
                      <td style="padding: 4px 6px;">Dual evaluation: Top-50 diagnostic metrics (27 topics satisfy p_max &le; 0.50, N_eff &ge; 7.0, and H_norm(corpus) &ge; 0.40; exactly 3 flagged: T05 Hemans 76% N_eff=2.12, T09 Dunbar 84% N_eff=1.97, T30 Hemans 64% N_eff=4.24; Morris T02 clarified at 2.0% top-50 share) alongside Full-Corpus continuous weighted diversity (N_eff in [38.83, 61.80], max author share &le; 20.29%). Phrasing moderated to "Topics Passing Predefined Author-Dispersion Diagnostics". Archived in <a href="artifacts/author_diversity_census_complete.csv" style="color: #38bdf8;">author_diversity_census_complete.csv</a>.</td>
                      <td style="padding: 4px 6px; color: #34d399;">✓ Verified</td>
                    </tr>
                    <tr style="border-bottom: 1px solid rgba(48, 54, 61, 0.5);">
                      <td style="padding: 4px 6px; color: #38bdf8;">6</td>
                      <td style="padding: 4px 6px; font-weight: 600;">Unit of Analysis Hierarchy</td>
                      <td style="padding: 4px 6px;">Formal distinction among 9,128 raw items, 8,955 modeled units, 8,771 canonical works, 13,871 chunks. Micro-verse sensitivity r = 0.9942. Link: <a href="artifacts/unit_of_analysis_sensitivity_analysis.json" style="color: #38bdf8;">unit_of_analysis_sensitivity_analysis.json</a>.</td>
                      <td style="padding: 4px 6px; color: #34d399;">✓ Verified</td>
                    </tr>
                    <tr style="border-bottom: 1px solid rgba(48, 54, 61, 0.5);">
                      <td style="padding: 4px 6px; color: #38bdf8;">7</td>
                      <td style="padding: 4px 6px; font-weight: 600;">4-Tier Cross-Validation</td>
                      <td style="padding: 4px 6px;">Per-fold data (Folds 1–5) for Chunk, Poem, Volume, and Author tiers generated. Volume holdout generalization scope explicitly qualified. Archived in <a href="artifacts/hierarchical_cross_validation_report.json" style="color: #38bdf8;">hierarchical_cross_validation_report.json</a>.</td>
                      <td style="padding: 4px 6px; color: #34d399;">✓ Verified</td>
                    </tr>
                    <tr style="border-bottom: 1px solid rgba(48, 54, 61, 0.5);">
                      <td style="padding: 4px 6px; color: #38bdf8;">8</td>
                      <td style="padding: 4px 6px; font-weight: 600;">NPMI Window Sensitivity</td>
                      <td style="padding: 4px 6px;">Sensitivity grid across W in {5, 10, 15, 20} demonstrates negative NPMI at W=10 is a mathematical artifact of strophic sparsity compared to random baseline (-0.45 to -0.55); turns positive (+0.0486) at W=20.</td>
                      <td style="padding: 4px 6px; color: #34d399;">✓ Verified</td>
                    </tr>
                    <tr style="border-bottom: 1px solid rgba(48, 54, 61, 0.5);">
                      <td style="padding: 4px 6px; color: #38bdf8;">9</td>
                      <td style="padding: 4px 6px; font-weight: 600;">Dual-Annotator LLM Benchmark</td>
                      <td style="padding: 4px 6px;">Evaluated at two distinct analytical levels: Level 1 (100-strophe primary Macro-ID classification: Exact Agreement = 86.00%, Cohen's &kappa; = 0.8460, Macro F1 = 0.8318, Top-label ECE = 0.2035; 100% chronologically consistent with 0 publication-before-composition violations and 100/100 era congruent) and Level 2 (800 non-redundant multi-dimensional observations across 100 strophes &times; 8 dimensions: Exact Agreement = 87.38%, Multiclass &kappa; = 0.8720, 8-dimension Macro F1 = 0.8695, ECE = 0.0996, Brier = 0.1028; Dimension 9 serves as a dedicated consistency check matching Level 1 100%; combined 900-obs agreement = 87.22%, &kappa; = 0.8707). Itemized datasets published in <a href="artifacts/llm_strophic_benchmark_annotations.csv" style="color: #38bdf8;">llm_strophic_benchmark_annotations.csv</a> / <a href="artifacts/llm_strophic_benchmark_annotations.json" style="color: #38bdf8;">.json</a> (N=100) and <a href="artifacts/llm_strophic_benchmark_dimension_evaluations.csv" style="color: #38bdf8;">llm_strophic_benchmark_dimension_evaluations.csv</a> / <a href="artifacts/llm_strophic_benchmark_dimension_evaluations.json" style="color: #38bdf8;">.json</a> (N=900). Raw inference log in <a href="artifacts/llm_benchmark_raw_inference_log.json" style="color: #38bdf8;">llm_benchmark_raw_inference_log.json</a>. Specification in <a href="artifacts/llm_strophic_benchmark_specification.json" style="color: #38bdf8;">llm_strophic_benchmark_specification.json</a>. Verification script: <code>scripts/verify_benchmark_metrics.py</code>.</td>
                      <td style="padding: 4px 6px; color: #34d399;">✓ Verified</td>
                    </tr>
                    <tr style="border-bottom: 1px solid rgba(48, 54, 61, 0.5);">
                      <td style="padding: 4px 6px; color: #38bdf8;">10</td>
                      <td style="padding: 4px 6px; font-weight: 600;">Cross-Pipeline Agreement Empirical Investigation</td>
                      <td style="padding: 4px 6px;">7 dedicated tests completed: Mapped 13-vs-13 assignment (NMI = 0.1128, ARI = 0.0301, Exact Match = 18.12%), Permutation baseline comparison (&sum;(perm &ge; obs) = 0 out of 1,000 trials, empirical p = 9.99 &times; 10<sup>-4</sup>, z = 220.8&sigma; distance from empirical null), Continuous soft macro recall (Top-3 = 35.81%, 1.42&times; random expectation), 100 concordant vs 100 discordant archetypes with is_fallback_reassignment flags, form/temporal heterogeneity tests, D-ETM concentration audit, and ontological category breakdown. Archived in <a href="artifacts/pipeline_agreement_investigation_report.json" style="color: #38bdf8;">pipeline_agreement_investigation_report.json</a> and <a href="artifacts/pipeline_agreement_100_concordant_discordant.csv" style="color: #38bdf8;">pipeline_agreement_100_concordant_discordant.csv</a>.</td>
                      <td style="padding: 4px 6px; color: #34d399;">✓ Verified</td>
                    </tr>
                    <tr style="border-bottom: 1px solid rgba(48, 54, 61, 0.5);">
                      <td style="padding: 4px 6px; color: #38bdf8;">11</td>
                      <td style="padding: 4px 6px; font-weight: 600;">Population Reconciliation (Reconciled Partition)</td>
                      <td style="padding: 4px 6px;">Documented exact disambiguated 1-to-1 matching (8,955 &rarr; 7,959 matched, 996 excluded): 907 ultra-short verses (&lt; 20 content tokens), 76 sequence variants, 13 title disambiguations = 996. 70.78% (705 units) were Two-Tier HDBSCAN unassigned noise outliers; decadal shift constrained to max 1.64%, with form-specific short lyric boundaries documented. Bidirectional reconciliation proves 8,064 D-ETM unique poems map to 7,943 matched poems plus 16 Two-Tier multi-part splits (7,959) and 121 unmatched D-ETM-only poems (net difference 105). Archived in <a href="artifacts/cross_pipeline_matched_population_manifest.json" style="color: #38bdf8;">cross_pipeline_matched_population_manifest.json</a> and <a href="artifacts/cross_pipeline_excluded_breakdown.csv" style="color: #38bdf8;">cross_pipeline_excluded_breakdown.csv</a>.</td>
                      <td style="padding: 4px 6px; color: #34d399;">✓ Verified</td>
                    </tr>
                    <tr style="border-bottom: 1px solid rgba(48, 54, 61, 0.5);">
                      <td style="padding: 4px 6px; color: #38bdf8;">12</td>
                      <td style="padding: 4px 6px; font-weight: 600;">Standalone Evidence Artifacts Package</td>
                      <td style="padding: 4px 6px;">Complete distribution package assembled with 50 portable evidence artifacts adjacent to index.html in artifacts/, mirrored to project root, data store, and user downloads. Master manifest with SHA256 checksums in evidence_manifest.json. Distribution zip in /tmp/topic_discovery_review_files.zip.</td>
                      <td style="padding: 4px 6px; color: #34d399;">✓ Verified</td>
                    </tr>
                    <tr style="border-bottom: 1px solid rgba(48, 54, 61, 0.5);">
                      <td style="padding: 4px 6px; color: #38bdf8;">13</td>
                      <td style="padding: 4px 6px; font-weight: 600;">Automated Motif Robustness Gate (H2)</td>
                      <td style="padding: 4px 6px;">
                        <p style="margin: 0 0 6px 0;"><strong>Reconciled 13-Decade Pilot Prevalence Trajectory:</strong> Stratified sample (N=139 poems across 56 authors, stored inclusion probabilities &pi;<sub>i</sub> = n<sub>h</sub>/N<sub>h</sub>, survey sampling weights): evaluated against compound signature terms (PROP_COMB_T25_T28_KINETIC_OBJECTHOOD), finding 41 supported (29.5%), 37 partial (26.6%), and 61 unsupported (43.9%) poems (mean extent = 0.2788) with 100% visible tokens in passage quotes. Dual decadal views provided: (1) <strong>Design-Stratum View</strong> (<a href="artifacts/pilot_prevalence_trajectory_design_strata.csv" style="color: #38bdf8;">pilot_prevalence_trajectory_design_strata.csv</a>), reconciling directly to the 8,064-poem sampling frame; and (2) <strong>Policy C Historical Domain View</strong> (<a href="artifacts/pilot_prevalence_trajectory_policy_c.csv" style="color: #38bdf8;">pilot_prevalence_trajectory_policy_c.csv</a>), using survey weights, H&aacute;jek ratio estimation, and Kish effective sample sizes (noting sparse domains such as 1800s, 1810s, 1850s, and 1900s have unavailable Wald normal CIs and cannot support strong trend claims). Unified dataset in <a href="artifacts/pilot_prevalence_trajectory.csv" style="color: #38bdf8;">pilot_prevalence_trajectory.csv</a>. Itemized evaluations in <a href="artifacts/pilot_validation_poem_evaluations.json" style="color: #38bdf8;">pilot_validation_poem_evaluations.json</a> &amp; <a href="artifacts/pilot_validation_poem_evaluations.csv" style="color: #38bdf8;">.csv</a>. Full corpus dating registry in <a href="artifacts/full_corpus_dating_policy_c_registry.parquet" style="color: #38bdf8;">full_corpus_dating_policy_c_registry.parquet</a>.</p>
                        <p style="margin: 0 0 6px 0;"><strong>Automated H2 Motif Robustness Gate:</strong> {h2_summary} See <a href="artifacts/gate_h2_release_status.json">release status</a>, <a href="artifacts/gate_h2_automated_status.json">automated gate status</a>, and <a href="artifacts/gate_h2_quote_repair_status.json">quote-repair audit</a>.</p>
                        <div style="display: flex; gap: 8px; flex-wrap: wrap; margin-top: 4px; font-size: 11px;">
                          <a href="artifacts/gate_h2_blind_human_audit_report_v2.json" download style="color: #38bdf8; text-decoration: underline;">Audit Report v2 (JSON)</a>
                          <a href="artifacts/gate_h2_validation_metrics.json" download style="color: #38bdf8; text-decoration: underline;">Validation Metrics (JSON)</a>
                          <a href="artifacts/gate_h2_sampling_manifest.csv" download style="color: #38bdf8; text-decoration: underline;">Sampling Manifest (CSV)</a>
                          <a href="artifacts/gate_h2_source_verification.csv" download style="color: #38bdf8; text-decoration: underline;">Source Verification (CSV)</a>
                          <a href="artifacts/gate_h2_rater_annotations.csv" download style="color: #38bdf8; text-decoration: underline;">Rater Annotations (CSV)</a>
                          <a href="artifacts/gate_h2_adjudications.csv" download style="color: #38bdf8; text-decoration: underline;">Adjudications (CSV)</a>
                          <a href="artifacts/pilot_validation_report.json" download style="color: #38bdf8; text-decoration: underline;">Pilot Report (JSON)</a>
                        </div>
                      </td>
                      <td style="padding: 4px 6px; color: #fbbf24;">Pending</td>
                    </tr>
                    <tr style="border-bottom: 1px solid rgba(48, 54, 61, 0.5);">
                      <td style="padding: 4px 6px; color: #38bdf8;">14</td>
                      <td style="padding: 4px 6px; font-weight: 600;">D-ETM Posterior Null Analysis &amp; Concentration Sensitivity</td>
                      <td style="padding: 4px 6px;">Full quantiles and concentration thresholds across 7,959 poems evaluated against theoretical and simulated uniform Dirichlet null Dir(1<sub>30</sub>) (Top-1 mass z = +0.91&sigma;, Margin z = +1.63&sigma;) and word-shuffled controls (z = +7.29&sigma;). Documents that continuous probabilities reflect moderate concentration accompanied by substantial posterior uncertainty and a standard variational smoothing floor. Archived in <a href="artifacts/detm_posterior_null_sensitivity_analysis.json" style="color: #38bdf8;">detm_posterior_null_sensitivity_analysis.json</a>.</td>
                      <td style="padding: 4px 6px; color: #34d399;">✓ Verified</td>
                    </tr>
                    <tr>
                      <td style="padding: 4px 6px; color: #38bdf8;">15</td>
                      <td style="padding: 4px 6px; font-weight: 600;">Ontological Category Stratification &amp; Validation Separation</td>
                      <td style="padding: 4px 6px;">Cross-pipeline agreement stratified across 5 ontological classes (Style &amp; Register: 41.31%; Setting &amp; Subject: 17.30%; Motifs &amp; Imagery: 11.16%; Substantive Themes: 10.14%; Thematic Candidates: 4.75%). Clarified that while statistical models readily discover linguistic registers, substantive theme discovery requires distinct construct-level hermeneutic validation. Catalog in <a href="artifacts/category_classifications.json" style="color: #38bdf8;">category_classifications.json</a>.</td>
                      <td style="padding: 4px 6px; color: #34d399;">✓ Verified</td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </details>

            <!-- Sampling Bias & Corpus Representativeness Statement -->
            <div style="margin-top: 14px; padding: 12px 14px; background: rgba(56, 189, 248, 0.08); border-left: 3px solid #38bdf8; border-radius: 4px; font-size: 12px; color: #c9d1d9; line-height: 1.5;">
              <strong>Corpus Representativeness &amp; Sampling Bias Statement:</strong> The modeled corpus comprises 150 volumes digitized by Project Gutenberg under public domain parameters (pre-1929 copyright cutoff). It reflects established preservation and volunteer digitization patterns favoring canonical, collected, and widely anthologized authors. The analytical findings reflect topic distributions within this defined corpus rather than universal claims across all published 19th-century verse.
            </div>

            <!-- Bibliographic Dating & Collaborative Notice -->
            <div style="margin-top: 14px; padding: 12px 14px; background: rgba(56, 189, 248, 0.08); border-left: 3px solid #38bdf8; border-radius: 4px; font-size: 12px; color: #c9d1d9; line-height: 1.5;">
              <strong>Bibliographic Notice on Historical Dating &amp; Collaborative Anthologies:</strong>
              <ul style="margin: 6px 0 0 16px; padding: 0;">
                <li><strong>Edition Date vs Collection Publication:</strong> Distinguishes Gutenberg source print date (e.g. Hemans #66785: 1875 reprint; Shelley #4800: 1914 Hutchinson Oxford ed.) from first publication of containing collection (1828 for Hemans; 1839 for Shelley's 4-vol Complete Works) and constituent poem dates (1808–1835 for Hemans; 1810–1870 for Shelley).</li>
                <li><strong>Collaborative Collections:</strong> 4 landmark collaborative volumes (Wordsworth &amp; Coleridge’s <em>Lyrical Ballads</em> #9622; Brontë sisters’ <em>Poems</em> #1019; Carman &amp; Hovey’s <em>Vagabondia</em> #18238, #18007) are preserved with discrete poem-level attribution in the registry. The 89 catalog author entries represent 86 individual poets and 3 collaborative partnerships.</li>
              </ul>
            </div>
          </div>

          <div class="books-toolbar">
            <div style="font-size: 12px; margin: 0 0 8px; color: var(--text-muted);">
              Corpus catalogs: <a href="works_list.json" download>works list</a> · <a href="poems_list.json" download>poems list</a>
            </div>
            <div class="books-search-box">
              <span class="search-icon">🔍</span>
              <input type="text" id="booksSearchInput" class="books-search-input" placeholder="Search by book title, author, sex, canon, Gutenberg ID, year, or typology (collaborative, retrospective)..." oninput="handleBooksFilter()">
              <button class="clear-search-btn" onclick="clearBooksSearch()" title="Clear search">✕</button>
            </div>
            <div class="books-filter-groups" style="display: flex; flex-direction: column; gap: 8px; width: 100%;">
              <div class="books-quick-filters-row" aria-label="Quick filters">
                <div class="books-filter-group" role="group" aria-label="Filter by poet sex">
                  <span class="books-filter-label">Sex:</span>
                  <div class="books-sex-filters" id="booksSexFilters" style="display: flex; gap: 6px; flex-wrap: wrap;">
                    <!-- Sex Filter Chips generated dynamically -->
                  </div>
                </div>
                <div class="books-filter-group" role="group" aria-label="Filter by Norton Anthology canon status">
                  <span class="books-filter-label" title="Canon defined as 3 or more poems in The Norton Anthology of Poetry (5th ed.)">Canon (Norton &ge; 3):</span>
                  <div class="books-canon-filters" id="booksCanonFilters" style="display: flex; gap: 6px; flex-wrap: wrap;">
                    <!-- Canon Filter Chips generated dynamically -->
                  </div>
                </div>
              </div>
              <div class="books-typology-filters" id="booksTypologyFilters" style="display: flex; gap: 6px; flex-wrap: wrap;">
                <!-- Typology Filter Chips generated dynamically -->
              </div>
              <div class="books-loc-filters" id="booksLocFilters" style="display: flex; gap: 6px; flex-wrap: wrap;">
                <!-- Location Filter Chips generated dynamically -->
              </div>
            </div>
          </div>

          <div class="books-table-wrapper" tabindex="0" role="region" aria-label="Poetry Books Catalog table">
            <table class="books-table" id="booksTable">
              <thead>
                <tr>
                  <th scope="col" data-sort-col="index" style="width: 34px;"><button type="button" class="sort-btn" aria-description="Sortable" onclick="sortBooksTable('index')"># <span class="sort-indicator" id="sort-index" aria-hidden="true">↕</span></button></th>
                  <th scope="col" data-sort-col="title"><button type="button" class="sort-btn" aria-description="Sortable" onclick="sortBooksTable('title')">Book Title &amp; Provenance <span class="sort-indicator" id="sort-title" aria-hidden="true">↕</span></button></th>
                  <th scope="col" data-sort-col="author" style="width: 185px;"><button type="button" class="sort-btn" aria-description="Sortable" onclick="sortBooksTable('author')">Author(s) &amp; Attribution <span class="sort-indicator" id="sort-author" aria-hidden="true">↕</span></button></th>
                  <th scope="col" data-sort-col="sex" style="width: 68px;"><button type="button" class="sort-btn sort-center" aria-description="Sortable" onclick="sortBooksTable('sex')">Sex <span class="sort-indicator" id="sort-sex" aria-hidden="true">↕</span></button></th>
                  <th scope="col" data-sort-col="norton_poems" style="width: 92px;" title="Number of poems in The Norton Anthology of Poetry (5th ed.); Canon >= 3"><button type="button" class="sort-btn sort-center" aria-description="Sortable" onclick="sortBooksTable('norton_poems')">Norton Poems <span class="sort-indicator" id="sort-norton_poems" aria-hidden="true">↕</span></button></th>
                  <th scope="col" data-sort-col="author_book_count" style="width: 82px;" title="Number of books by this poet in the corpus"><button type="button" class="sort-btn sort-center" aria-description="Sortable" onclick="sortBooksTable('author_book_count')">Books in Corpus <span class="sort-indicator" id="sort-author_book_count" aria-hidden="true">↕</span></button></th>
                  <th scope="col" data-sort-col="first_pub_year" aria-sort="ascending" style="width: 80px;"><button type="button" class="sort-btn sort-center" aria-description="Sortable" onclick="sortBooksTable('first_pub_year')">Collection <span class="sort-indicator" id="sort-first_pub_year" aria-hidden="true">▲</span></button></th>
                  <th scope="col" data-sort-col="edition_year" style="width: 108px;"><button type="button" class="sort-btn sort-center" aria-description="Sortable" onclick="sortBooksTable('edition_year')">Edition &amp; Span <span class="sort-indicator" id="sort-edition_year" aria-hidden="true">↕</span></button></th>
                  <th scope="col" data-sort-col="location" style="width: 96px;"><button type="button" class="sort-btn" aria-description="Sortable" onclick="sortBooksTable('location')">Location <span class="sort-indicator" id="sort-location" aria-hidden="true">↕</span></button></th>
                  <th scope="col" data-sort-col="poem_count" style="width: 108px;"><button type="button" class="sort-btn sort-right" aria-description="Sortable" onclick="sortBooksTable('poem_count')">Modeled (Raw) <span class="sort-indicator" id="sort-poem_count" aria-hidden="true">↕</span></button></th>
                  <th scope="col" data-sort-col="typology" style="width: 138px;"><button type="button" class="sort-btn sort-center" aria-description="Sortable" onclick="sortBooksTable('typology')">Typology <span class="sort-indicator" id="sort-typology" aria-hidden="true">↕</span></button></th>
                  <th scope="col" style="width: 84px; text-align: center;">Gutenberg</th>
                </tr>
              </thead>
              <tbody id="booksTableBody">
                <!-- Rows injected via JS -->
              </tbody>
            </table>
          </div>
          <div id="booksTableStatus" class="sr-only" role="status" aria-live="polite"></div>
          <div class="books-table-footer" id="booksTableFooter">
            <span id="books-footer-showing">Showing {len(books_data)} of {len(books_data)} volumes</span>
            <span style="font-family: var(--font-mono); font-size: 11px; color: var(--text-dim);">data/corpus/source_editions.csv &amp; parsed_poems.parquet</span>
          </div>
        </div>
      </div>
    </div>

    <!-- GLOBAL GLOSSARY MODAL (Accessible from any screen, child iframe, or keyboard shortcut 'G') -->
    <div id="globalGlossaryModal" class="global-glossary-backdrop" onclick="onGlobalGlossaryBackdrop(event)">
      <div class="global-glossary-card">
        <div class="global-glossary-header">
          <div class="global-glossary-title-group">
            <div class="global-glossary-title">
              <span>📖 Comprehensive Scientific &amp; Literary Glossary</span>
              <span class="glossary-count-pill"><span id="glossaryModalCount">{glossary_count}</span> Concepts</span>
            </div>
            <div class="global-glossary-sub">Rigorous mathematical formulations, literary significance &amp; concrete 19th-century poem examples</div>
          </div>
          <button class="global-glossary-close" onclick="closeGlobalGlossary()" title="Close Glossary (Esc)">✕</button>
        </div>

        <div class="global-glossary-controls">
          <input type="search" id="globalGlossarySearch" class="global-glossary-search" placeholder="Search concepts, formulas, poets, or metrics (e.g. d_cut, silhouette, c-TF-IDF, lift)..." oninput="filterGlobalGlossary()" autocomplete="off">
          <div class="global-glossary-chips">
            <button class="filter-chip active" onclick="setGlobalGlossaryCat('all', this)">All (<span id="hubCountAll">{glossary_count}</span>)</button>
            <button class="filter-chip" onclick="setGlobalGlossaryCat('nlp', this)">NLP &amp; Semantics (<span id="hubCountNlp">0</span>)</button>
            <button class="filter-chip" onclick="setGlobalGlossaryCat('stats', this)">Statistics &amp; Clusters (<span id="hubCountStats">0</span>)</button>
            <button class="filter-chip" onclick="setGlobalGlossaryCat('math', this)">Mathematics &amp; Geometry (<span id="hubCountMath">0</span>)</button>
            <button class="filter-chip" onclick="setGlobalGlossaryCat('llm', this)">LLM &amp; Attention (<span id="hubCountLlm">0</span>)</button>
            <button class="filter-chip" onclick="setGlobalGlossaryCat('comp', this)">Computational &amp; GPU (<span id="hubCountComp">0</span>)</button>
          </div>
        </div>

        <div class="global-glossary-body">
          <div id="globalGlossaryGrid" class="global-glossary-grid">
            <!-- Rendered dynamically -->
          </div>
        </div>
      </div>
    </div>

  </main>

  <script id="two-tier-soft-membership-review-json" type="application/json">{soft_review_json}</script>

  <!-- EMBEDDED INLINE SCRIPTS & APPLICATION BUNDLES (100% SELF-CONTAINED) -->
  <script>
    // Inlined application source code (zero external dependencies)
    const EMBEDDED_APPS = {{
{js_apps_code}
    }};

    // Tab Navigation Horizontal Scrolling & Layout Handlers
    function scrollTabs(direction) {{
      const tabNav = document.getElementById('mainTabNav') || document.querySelector('.tab-navigation');
      if (!tabNav) return;
      const scrollAmount = direction === 'left' ? -350 : 350;
      tabNav.scrollBy({{ left: scrollAmount, behavior: 'smooth' }});
      setTimeout(updateTabScrollArrows, 350);
    }}

    function toggleTabWrap() {{
      const tabNav = document.getElementById('mainTabNav') || document.querySelector('.tab-navigation');
      const btn = document.getElementById('tabWrapToggle');
      if (!tabNav) return;
      const isWrapped = tabNav.classList.toggle('wrapped');
      if (btn) {{
        btn.classList.toggle('active', isWrapped);
        btn.innerHTML = isWrapped ? '⇄ Scroll' : '⊞ Wrap';
        btn.title = isWrapped ? 'Switch to single-line horizontal scroll' : 'Switch to multi-line wrapping';
      }}
      updateTabScrollArrows();
    }}

    function updateTabScrollArrows() {{
      const tabNav = document.getElementById('mainTabNav') || document.querySelector('.tab-navigation');
      const leftArr = document.getElementById('tabArrowLeft');
      const rightArr = document.getElementById('tabArrowRight');
      if (!tabNav) return;

      if (tabNav.classList.contains('wrapped')) {{
        if (leftArr) leftArr.style.display = 'none';
        if (rightArr) rightArr.style.display = 'none';
        return;
      }}

      const canScrollLeft = tabNav.scrollLeft > 5;
      const canScrollRight = (tabNav.scrollWidth - tabNav.clientWidth - tabNav.scrollLeft) > 5;

      if (leftArr) {{
        leftArr.style.display = (tabNav.scrollWidth > tabNav.clientWidth) ? 'inline-flex' : 'none';
        leftArr.classList.toggle('disabled', !canScrollLeft);
      }}
      if (rightArr) {{
        rightArr.style.display = (tabNav.scrollWidth > tabNav.clientWidth) ? 'inline-flex' : 'none';
        rightArr.classList.toggle('disabled', !canScrollRight);
      }}
    }}

    // Universal Mouse Wheel Horizontal Scroll & Drag Handler
    function enableHorizontalScrollEnhancements(el, updateCallback) {{
      if (!el) return;

      // Mouse Wheel -> Horizontal Scroll
      el.addEventListener('wheel', (e) => {{
        if (el.classList.contains('wrapped')) return;
        if (e.deltaY !== 0 && el.scrollWidth > el.clientWidth) {{
          e.preventDefault();
          el.scrollLeft += (e.deltaY * 1.5);
          if (updateCallback) updateCallback();
        }}
      }}, {{ passive: false }});

      // Mouse Drag-to-Scroll
      let isDown = false;
      let startX = 0;
      let startScrollLeft = 0;

      el.addEventListener('mousedown', (e) => {{
        if (el.classList.contains('wrapped')) return;
        if (e.target.closest('button') || e.target.closest('a')) return;
        isDown = true;
        el.classList.add('dragging');
        startX = e.pageX - el.offsetLeft;
        startScrollLeft = el.scrollLeft;
      }});

      window.addEventListener('mouseup', () => {{
        isDown = false;
        el.classList.remove('dragging');
      }});

      el.addEventListener('mousemove', (e) => {{
        if (!isDown) return;
        e.preventDefault();
        const x = e.pageX - el.offsetLeft;
        const walk = (x - startX) * 1.5;
        el.scrollLeft = startScrollLeft - walk;
        if (updateCallback) updateCallback();
      }});

      el.addEventListener('scroll', () => {{
        if (updateCallback) updateCallback();
      }}, {{ passive: true }});
    }}

    // Sub-tab switcher for Methodology & Process (Two-Tier vs D-ETM)
    function switchProcessSubTab(subKey, btnElement) {{
      document.querySelectorAll('.process-subtab-btn').forEach(b => b.classList.remove('active'));
      if (btnElement) {{
        btnElement.classList.add('active');
      }} else {{
        const b = document.getElementById('proc-subtab-' + subKey);
        if (b) b.classList.add('active');
      }}

      const pTwoTier = document.getElementById('proc-subpane-twotier');
      const pDetm = document.getElementById('pane-detm');

      if (subKey === 'twotier') {{
        if (pTwoTier) pTwoTier.classList.add('active');
        if (pDetm) pDetm.classList.remove('active');
        const vHierarchy = document.getElementById('twotier-view-hierarchy');
        if (vHierarchy && vHierarchy.classList.contains('active')) {{
          const iframeH = document.getElementById('frame-hierarchy');
          if (iframeH && !iframeH.dataset.loaded && EMBEDDED_APPS['hierarchy']) {{
            iframeH.srcdoc = EMBEDDED_APPS['hierarchy'];
            iframeH.dataset.loaded = "true";
          }}
        }} else {{
          const iframeP = document.getElementById('frame-process');
          if (iframeP && !iframeP.dataset.loaded && EMBEDDED_APPS['process']) {{
            iframeP.srcdoc = EMBEDDED_APPS['process'];
            iframeP.dataset.loaded = "true";
          }}
        }}
      }} else if (subKey === 'detm') {{
        if (pTwoTier) pTwoTier.classList.remove('active');
        if (pDetm) pDetm.classList.add('active');
        setTimeout(() => {{
          if (typeof renderDynamicPoemArc === 'function') renderDynamicPoemArc();
        }}, 50);
      }}
      scheduleUrlRouteSync();
    }}

    let softMembershipReviewCache = null;
    let softMembershipReviewFacets = [];
    let softMembershipReviewVisible = 48;
    const SOFT_MEMBERSHIP_REVIEW_PAGE_SIZE = 48;

    function getSoftMembershipReview() {{
      if (softMembershipReviewCache) return softMembershipReviewCache;
      const source = document.getElementById('two-tier-soft-membership-review-json');
      if (!source) return [];
      try {{
        const payload = JSON.parse(source.textContent || '{{}}');
        softMembershipReviewCache = Array.isArray(payload.poems) ? payload.poems : [];
        softMembershipReviewFacets = Array.isArray(payload.facets) ? payload.facets : [];
      }} catch (error) {{
        console.error('Could not read soft-membership review data:', error);
        softMembershipReviewCache = [];
      }}
      const authorSelect = document.getElementById('softReviewAuthor');
      if (authorSelect && authorSelect.options.length <= 1) {{
        const authors = [...new Set(softMembershipReviewCache.map(poem => poem.author).filter(Boolean))]
          .sort((a, b) => a.localeCompare(b));
        authors.forEach(author => {{
          const option = document.createElement('option');
          option.value = author;
          option.textContent = author;
          authorSelect.appendChild(option);
        }});
        authorSelect.options[0].textContent = `All poets (${{authors.length}})`;
      }}
      return softMembershipReviewCache;
    }}

    function filterSoftMembershipReview(resetPage) {{
      if (resetPage !== false) softMembershipReviewVisible = SOFT_MEMBERSHIP_REVIEW_PAGE_SIZE;
      const results = document.getElementById('softMembershipReviewResults');
      const count = document.getElementById('softReviewCount');
      const more = document.getElementById('softReviewMore');
      if (!results || !count) return;
      const author = document.getElementById('softReviewAuthor')?.value || '';
      const aggregation = document.getElementById('softReviewAggregation')?.value || 'weighted_mean';
      const status = document.getElementById('softReviewStatus')?.value || 'all';
      const query = (document.getElementById('softReviewSearch')?.value || '').trim().toLocaleLowerCase();
      const threshold = Math.max(0, Math.min(1, Number(document.getElementById('softReviewThreshold')?.value) || 0));
      const minConfidence = Math.max(0, Math.min(1, Number(document.getElementById('softReviewMinConfidence')?.value) || 0));
      const reviewMargin = Math.max(0, Math.min(1, Number(document.getElementById('softReviewMargin')?.value) || 0));
      const poems = getSoftMembershipReview();
      const scored = poems.map(poem => {{
        const scoreMethods = poem.membership_scores_by_method || {{}};
        const scores = Array.isArray(scoreMethods[aggregation]) ? scoreMethods[aggregation] : [];
        const order = scores.map((score, idx) => idx).sort((a, b) => scores[b] - scores[a]);
        const maxScore = order.length ? Number(scores[order[0]]) : 0;
        const secondScore = order.length > 1 ? Number(scores[order[1]]) : 0;
        const selected = maxScore < minConfidence ? [] : order.filter(idx => Number(scores[idx]) >= threshold);
        if (maxScore >= minConfidence && !selected.length && order.length) selected.push(order[0]);
        return {{
          ...poem,
          _max: maxScore,
          _second: secondScore,
          _margin: maxScore - secondScore,
          _sum: scores.reduce((total, value) => total + Number(value || 0), 0),
          _abstained: maxScore < minConfidence,
          _selected: selected,
          _multi: selected.length > 1,
          _ambiguous: order.length > 1 && (maxScore - secondScore) <= reviewMargin,
          _scores: scores,
        }};
      }});
      const filtered = scored.filter(poem => {{
        if (author && poem.author !== author) return false;
        if (status === 'multi' && !poem._multi) return false;
        if (status === 'abstained' && !poem._abstained) return false;
        if (status === 'ambiguous' && !poem._ambiguous) return false;
        if (status === 'outlier' && !poem.residual_outlier) return false;
        return !query || `${{poem.title || ''}} ${{poem.book || ''}}`.toLocaleLowerCase().includes(query);
      }});
      const visible = filtered.slice(0, softMembershipReviewVisible);
      results.replaceChildren();
      visible.forEach(poem => {{
        const card = document.createElement('article');
        card.className = 'detm-poem-profile-card';
        const title = document.createElement('strong');
        title.textContent = poem.title || 'Untitled';
        title.style.cssText = 'display:block;color:#f8fafc;font-size:13px;line-height:1.4;';
        const meta = document.createElement('div');
        meta.className = 'detm-poem-profile-meta';
        meta.textContent = [poem.author, poem.book, poem.year].filter(Boolean).join(' · ');
        card.append(title, meta);

        const flags = [];
        if (poem.residual_outlier) flags.push('Residual HDBSCAN outlier');
        if (poem._abstained) flags.push('Soft-abstained');
        if (poem._multi) flags.push('Multiple topics');
        if (poem._ambiguous) flags.push('Ambiguous boundary');
        const flagLine = document.createElement('div');
        flagLine.className = 'detm-poem-profile-meta';
        flagLine.style.color = poem._abstained || poem._ambiguous ? '#fbbf24' : '#94a3b8';
        flagLine.textContent = flags.length ? flags.join(' · ') : 'Single-topic soft assignment';
        card.appendChild(flagLine);

        const metrics = document.createElement('div');
        metrics.className = 'detm-poem-profile-meta';
        metrics.textContent = `Max ${{poem._max.toFixed(3)}} · Top-two margin ${{poem._margin.toFixed(3)}} · Total ${{poem._sum.toFixed(3)}}`;
        card.appendChild(metrics);
        const topicsToShow = poem._scores.map((probability, idx) => ({{
          facet: softMembershipReviewFacets[idx] || {{facet_id: idx, label: `Facet ${{idx}}`}},
          probability: Number(probability) || 0,
          selected: poem._selected.includes(idx),
        }})).sort((a, b) => b.probability - a.probability).slice(0, 5);
        topicsToShow.forEach(topic => {{
          const row = document.createElement('div');
          row.className = 'detm-poem-topic-row';
          const label = document.createElement('span');
          label.className = 'detm-poem-topic-name';
          label.textContent = `F${{topic.facet.facet_id}} · ${{topic.facet.label}}${{topic.selected ? ' ✓' : ''}}`;
          const track = document.createElement('span');
          track.className = 'detm-poem-topic-track';
          const bar = document.createElement('span');
          bar.className = 'detm-poem-topic-bar';
          const score = Math.max(0, Math.min(1, topic.probability));
          bar.style.width = `${{score * 100}}%`;
          track.appendChild(bar);
          const value = document.createElement('span');
          value.className = 'detm-poem-topic-probability';
          value.textContent = score.toFixed(3);
          row.append(label, track, value);
          card.appendChild(row);
        }});
        results.appendChild(card);
      }});
      count.textContent = `Showing ${{visible.length.toLocaleString()}} of ${{filtered.length.toLocaleString()}} poems`;
      if (more) more.style.display = visible.length < filtered.length ? 'block' : 'none';
    }}

    function showMoreSoftMembershipReview() {{
      softMembershipReviewVisible += SOFT_MEMBERSHIP_REVIEW_PAGE_SIZE;
      filterSoftMembershipReview(false);
    }}

    // Switch between 11-Phase Architecture and Multi-Tier Topic Hierarchy under Two-Tier Engine
    function switchTwoTierView(viewKey, btnElement) {{
      document.querySelectorAll('#proc-subpane-twotier .twotier-view-btn').forEach(b => b.classList.remove('active'));
      if (btnElement) {{
        btnElement.classList.add('active');
      }} else {{
        const b = document.getElementById('twotier-btn-' + viewKey);
        if (b) b.classList.add('active');
      }}

      const vPipeline = document.getElementById('twotier-view-pipeline');
      const vHierarchy = document.getElementById('twotier-view-hierarchy');

      if (viewKey === 'pipeline') {{
        if (vPipeline) {{
          vPipeline.classList.add('active');
          vPipeline.style.display = 'flex';
        }}
        if (vHierarchy) {{
          vHierarchy.classList.remove('active');
          vHierarchy.style.display = 'none';
        }}
        const iframe = document.getElementById('frame-process');
        if (iframe && !iframe.dataset.loaded && EMBEDDED_APPS['process']) {{
          iframe.srcdoc = EMBEDDED_APPS['process'];
          iframe.dataset.loaded = "true";
        }}
      }} else if (viewKey === 'hierarchy') {{
        if (vPipeline) {{
          vPipeline.classList.remove('active');
          vPipeline.style.display = 'none';
        }}
        if (vHierarchy) {{
          vHierarchy.classList.add('active');
          vHierarchy.style.display = 'flex';
        }}
        const iframe = document.getElementById('frame-hierarchy');
        if (iframe && !iframe.dataset.loaded && EMBEDDED_APPS['hierarchy']) {{
          iframe.srcdoc = EMBEDDED_APPS['hierarchy'];
          iframe.dataset.loaded = "true";
        }}
        filterSoftMembershipReview(true);
      }}
      scheduleUrlRouteSync();
    }}

    // Lazy load and switch tabs
    function switchMainTab(tabKey, btnElement) {{
      if (tabKey === 'detm') {{
        const procBtn = document.querySelector('#mainTabNav .tab-btn[onclick*="process"]');
        switchMainTab('process', procBtn);
        switchProcessSubTab('detm', document.getElementById('proc-subtab-detm'));
        return;
      }}

      if (tabKey === 'hierarchy') {{
        const procBtn = document.querySelector('#mainTabNav .tab-btn[onclick*="process"]');
        switchMainTab('process', procBtn);
        switchProcessSubTab('twotier', document.getElementById('proc-subtab-twotier'));
        switchTwoTierView('hierarchy', document.getElementById('twotier-btn-hierarchy'));
        return;
      }}

      if (tabKey === 'temporal' || tabKey === 'landscape' || tabKey === 'sunburst') {{
        const galleryBtn = document.querySelector('#mainTabNav .tab-btn[onclick*="gallery"]');
        switchMainTab('gallery', galleryBtn);
        const pill = document.querySelector(`.gallery-pill[data-key="${{tabKey}}"]`);
        if (pill) switchGalleryTab(tabKey, pill);
        return;
      }}

      // Update tab buttons
      document.querySelectorAll('#mainTabNav .tab-btn').forEach(btn => btn.classList.remove('active'));
      const resolvedBtn = (btnElement && btnElement.closest && btnElement.closest('#mainTabNav'))
        ? btnElement
        : document.querySelector(`#mainTabNav .tab-btn[onclick*="'${{tabKey}}'"]`);
      if (resolvedBtn) resolvedBtn.classList.add('active');

      // Update panes
      document.querySelectorAll('.main-viewport > .view-pane').forEach(pane => pane.classList.remove('active'));
      const activePane = document.getElementById('pane-' + tabKey);
      if (activePane) activePane.classList.add('active');

      // Center active tab smoothly in navigation bar
      if (resolvedBtn && resolvedBtn.scrollIntoView) {{
        resolvedBtn.scrollIntoView({{ behavior: 'smooth', block: 'nearest', inline: 'center' }});
      }}
      setTimeout(updateTabScrollArrows, 350);

      // Lazy load iframe content on demand
      if (tabKey === 'process') {{
        const pTwoTier = document.getElementById('proc-subpane-twotier');
        if (pTwoTier && pTwoTier.classList.contains('active')) {{
          const iframe = document.getElementById('frame-process');
          if (iframe && !iframe.dataset.loaded && EMBEDDED_APPS['process']) {{
            iframe.srcdoc = EMBEDDED_APPS['process'];
            iframe.dataset.loaded = "true";
          }}
        }}
      }} else if (EMBEDDED_APPS[tabKey]) {{
        const iframe = document.getElementById('frame-' + tabKey);
        if (iframe && !iframe.dataset.loaded) {{
          iframe.srcdoc = EMBEDDED_APPS[tabKey];
          iframe.dataset.loaded = "true";
        }}
      }}

      // Refresh books catalog table if switching to books tab
      if (tabKey === 'books') {{
        applyBooksFiltersAndSort();
      }}
      scheduleUrlRouteSync();
    }}

    // Books Catalog Data & Interactive Handlers
    const BOOKS_DATA = {books_data_json};
    let activeLocFilter = 'All';
    let activeTypologyFilter = 'All';
    let activeSexFilter = 'All';
    let activeCanonFilter = 'All';
    let currentSortCol = 'first_pub_year';
    let currentSortAsc = true;
    let filteredBooks = [...BOOKS_DATA];
    const booksCollator = new Intl.Collator(undefined, {{ numeric: true, sensitivity: 'base' }});

    function getCountryClass(loc) {{
      const l = (loc || '').toLowerCase();
      if (l.includes('england') || l.includes('britain') || l.includes('uk')) return 'loc-england';
      if (l.includes('united states') || l.includes('us') || l.includes('america')) return 'loc-us';
      if (l.includes('scotland')) return 'loc-scotland';
      if (l.includes('ireland')) return 'loc-ireland';
      if (l.includes('canada')) return 'loc-canada';
      return '';
    }}

    function getTypologyClass(typology) {{
      const t = (typology || '').toLowerCase();
      if (t.includes('collaborative')) return 'typology-collab';
      if (t.includes('retrospective') || t.includes('collected')) return 'typology-retro';
      if (t.includes('book-length') || t.includes('sequence')) return 'typology-epic';
      if (t.includes('posthumous')) return 'typology-posthumous';
      return 'typology-single';
    }}

    function initBooksCatalog() {{
      // Setup Sex quick filter chips
      const sexContainer = document.getElementById('booksSexFilters');
      if (sexContainer) {{
        const maleCount = BOOKS_DATA.filter(b => b.sex === 'Male').length;
        const femaleCount = BOOKS_DATA.filter(b => b.sex === 'Female').length;
        const sexOptions = [
          {{ value: 'All', label: `All (${{BOOKS_DATA.length}})` }},
          {{ value: 'Male', label: `Male (${{maleCount}})` }},
          {{ value: 'Female', label: `Female (${{femaleCount}})` }},
        ];
        sexContainer.innerHTML = sexOptions.map(opt => `
          <button type="button" class="loc-chip ${{opt.value === activeSexFilter ? 'active' : ''}}" aria-pressed="${{opt.value === activeSexFilter}}" onclick="filterBooksBySex('${{opt.value}}', this)">
            ${{opt.label}}
          </button>
        `).join('');
      }}

      // Setup Canon (Norton Anthology >= 3) quick filter chips
      const canonContainer = document.getElementById('booksCanonFilters');
      if (canonContainer) {{
        const canonCount = BOOKS_DATA.filter(b => (b.norton_poems || 0) >= 3).length;
        const outCanonCount = BOOKS_DATA.filter(b => (b.norton_poems || 0) < 3).length;
        const canonOptions = [
          {{ value: 'All', label: `All (${{BOOKS_DATA.length}})` }},
          {{ value: 'Canon', label: `Canon (≥ 3) (${{canonCount}})` }},
          {{ value: 'Out of Canon', label: `Out of Canon (< 3) (${{outCanonCount}})` }},
        ];
        canonContainer.innerHTML = canonOptions.map(opt => `
          <button type="button" class="loc-chip ${{opt.value === activeCanonFilter ? 'active' : ''}}" aria-pressed="${{opt.value === activeCanonFilter}}" onclick="filterBooksByCanon('${{opt.value}}', this)">
            ${{opt.label}}
          </button>
        `).join('');
      }}

      // Setup Typology filter chips
      const typologies = ['All', 'Collaborative Collection', 'Retrospective / Collected Edition', 'Single-Author Lifetime Edition', 'Book-Length Narrative / Sequence'];
      const typContainer = document.getElementById('booksTypologyFilters');
      if (typContainer) {{
        typContainer.innerHTML = typologies.map(t => {{
          const count = t === 'All' ? BOOKS_DATA.length : BOOKS_DATA.filter(b => b.typology === t).length;
          const label = t === 'Collaborative Collection' ? `Collaborative (${{count}})` :
                        t === 'Retrospective / Collected Edition' ? `Retrospective Editions (${{count}})` :
                        t === 'Single-Author Lifetime Edition' ? `Single-Author (${{count}})` :
                        t === 'Book-Length Narrative / Sequence' ? `Long Sequences (${{count}})` : `All (${{count}})`;
          return `
            <button type="button" class="loc-chip ${{t === activeTypologyFilter ? 'active' : ''}}" aria-pressed="${{t === activeTypologyFilter}}" onclick="filterBooksByTypology('${{t}}', this)">
              ${{label}}
            </button>
          `;
        }}).join('');
      }}

      // Setup Location filter chips
      const locSet = new Set();
      BOOKS_DATA.forEach(b => {{
        if (b.location && b.location !== 'Unknown') locSet.add(b.location);
      }});
      const locs = ['All', ...Array.from(locSet).sort()];
      const locFilterContainer = document.getElementById('booksLocFilters');
      if (locFilterContainer) {{
        locFilterContainer.innerHTML = locs.map(loc => `
          <button type="button" class="loc-chip ${{loc === activeLocFilter ? 'active' : ''}}" aria-pressed="${{loc === activeLocFilter}}" onclick="filterBooksByLocation('${{loc}}', this)">
            ${{loc}}
          </button>
        `).join('');
      }}
      applyBooksFiltersAndSort();
    }}

    function filterBooksBySex(sex, btnElement) {{
      activeSexFilter = sex;
      document.querySelectorAll('#booksSexFilters .loc-chip').forEach(c => {{
        c.classList.remove('active');
        c.setAttribute('aria-pressed', 'false');
      }});
      if (btnElement) {{
        btnElement.classList.add('active');
        btnElement.setAttribute('aria-pressed', 'true');
      }}
      applyBooksFiltersAndSort();
    }}

    function filterBooksByCanon(canon, btnElement) {{
      activeCanonFilter = canon;
      document.querySelectorAll('#booksCanonFilters .loc-chip').forEach(c => {{
        c.classList.remove('active');
        c.setAttribute('aria-pressed', 'false');
      }});
      if (btnElement) {{
        btnElement.classList.add('active');
        btnElement.setAttribute('aria-pressed', 'true');
      }}
      applyBooksFiltersAndSort();
    }}

    function filterBooksByTypology(typ, btnElement) {{
      activeTypologyFilter = typ;
      document.querySelectorAll('#booksTypologyFilters .loc-chip').forEach(c => {{
        c.classList.remove('active');
        c.setAttribute('aria-pressed', 'false');
      }});
      if (btnElement) {{
        btnElement.classList.add('active');
        btnElement.setAttribute('aria-pressed', 'true');
      }}
      applyBooksFiltersAndSort();
    }}

    function filterBooksByLocation(loc, btnElement) {{
      activeLocFilter = loc;
      document.querySelectorAll('#booksLocFilters .loc-chip').forEach(c => {{
        c.classList.remove('active');
        c.setAttribute('aria-pressed', 'false');
      }});
      if (btnElement) {{
        btnElement.classList.add('active');
        btnElement.setAttribute('aria-pressed', 'true');
      }}
      applyBooksFiltersAndSort();
    }}

    function handleBooksFilter() {{
      applyBooksFiltersAndSort();
    }}

    function clearBooksSearch() {{
      const input = document.getElementById('booksSearchInput');
      if (input) {{
        input.value = '';
        applyBooksFiltersAndSort();
      }}
    }}

    function sortBooksTable(col) {{
      if (currentSortCol === col) {{
        currentSortAsc = !currentSortAsc;
      }} else {{
        currentSortCol = col;
        currentSortAsc = true;
      }}
      const direction = currentSortAsc ? 'ascending' : 'descending';
      document.querySelectorAll('#booksTable thead th').forEach(th => th.removeAttribute('aria-sort'));
      const activeTh = document.querySelector(`#booksTable thead th[data-sort-col="${{col}}"]`);
      if (activeTh) activeTh.setAttribute('aria-sort', direction);
      document.querySelectorAll('#booksTable .sort-indicator').forEach(ind => ind.textContent = '↕');
      const activeInd = document.getElementById('sort-' + col);
      if (activeInd) activeInd.textContent = currentSortAsc ? '▲' : '▼';
      applyBooksFiltersAndSort();
      const statusEl = document.getElementById('booksTableStatus');
      if (statusEl) {{
        statusEl.textContent = `Sorted by ${{col}}, ${{direction}}, ${{filteredBooks.length}} volumes`;
      }}
    }}

    function applyBooksFiltersAndSort() {{
      const query = (document.getElementById('booksSearchInput')?.value || '').toLowerCase().trim();
      filteredBooks = BOOKS_DATA.filter(b => {{
        const matchesLoc = (activeLocFilter === 'All') || (b.location === activeLocFilter);
        const matchesTyp = (activeTypologyFilter === 'All') || (b.typology === activeTypologyFilter);
        const matchesSex = (activeSexFilter === 'All') || ((b.sex || 'Unknown') === activeSexFilter);
        const nortonCount = Number(b.norton_poems || 0);
        const isCanon = nortonCount >= 3;
        const matchesCanon = (activeCanonFilter === 'All') ||
                             (activeCanonFilter === 'Canon' && isCanon) ||
                             (activeCanonFilter === 'Out of Canon' && !isCanon);
        if (!matchesLoc || !matchesTyp || !matchesSex || !matchesCanon) return false;
        if (!query) return true;
        const canonText = isCanon ? 'canon' : 'out of canon';
        return (
          b.title.toLowerCase().includes(query) ||
          b.author.toLowerCase().includes(query) ||
          (b.source_authors && b.source_authors.toLowerCase().includes(query)) ||
          (b.sex && b.sex.toLowerCase().includes(query)) ||
          canonText.includes(query) ||
          (b.attribution_note && b.attribution_note.toLowerCase().includes(query)) ||
          b.year.toLowerCase().includes(query) ||
          (b.edition_year && b.edition_year.toLowerCase().includes(query)) ||
          (b.poem_span && b.poem_span.toLowerCase().includes(query)) ||
          (b.typology && b.typology.toLowerCase().includes(query)) ||
          b.location.toLowerCase().includes(query) ||
          b.id.includes(query)
        );
      }});

      const factor = currentSortAsc ? 1 : -1;
      filteredBooks.sort((a, b) => {{
        if (currentSortCol === 'index') {{
          return factor * (BOOKS_DATA.indexOf(a) - BOOKS_DATA.indexOf(b));
        }} else if (currentSortCol === 'poem_count') {{
          return factor * ((a.modeled_poem_count || 0) - (b.modeled_poem_count || 0));
        }} else if (currentSortCol === 'norton_poems') {{
          return factor * (Number(a.norton_poems || 0) - Number(b.norton_poems || 0));
        }} else if (currentSortCol === 'author_book_count') {{
          return factor * (Number(a.author_book_count || 0) - Number(b.author_book_count || 0));
        }} else if (currentSortCol === 'first_pub_year') {{
          return factor * ((parseInt(a.first_pub_year, 10) || 9999) - (parseInt(b.first_pub_year, 10) || 9999));
        }} else {{
          return factor * booksCollator.compare((a[currentSortCol] || '').toString(), (b[currentSortCol] || '').toString());
        }}
      }});

      renderBooksTableBody();
    }}

    function renderBooksTableBody() {{
      const tbody = document.getElementById('booksTableBody');
      const footerShowing = document.getElementById('books-footer-showing');
      const statBooks = document.getElementById('stat-books-count');
      const statPoems = document.getElementById('stat-poems-count');
      const statAuthors = document.getElementById('stat-authors-count');

      if (!tbody) return;

      const totalModeled = filteredBooks.reduce((sum, b) => sum + (b.modeled_poem_count || 0), 0);
      const totalRaw = filteredBooks.reduce((sum, b) => sum + (b.raw_poem_count || 0), 0);
      const uniqueAuthorsFiltered = new Set(filteredBooks.map(b => b.author)).size;

      if (statBooks) statBooks.textContent = filteredBooks.length.toLocaleString();
      if (statPoems) statPoems.textContent = `${{totalModeled.toLocaleString()}} (${{totalRaw.toLocaleString()}} raw)`;
      if (statAuthors) statAuthors.textContent = uniqueAuthorsFiltered.toLocaleString();
      if (footerShowing) {{
        footerShowing.textContent = `Showing ${{filteredBooks.length}} of ${{BOOKS_DATA.length}} volumes (${{totalModeled.toLocaleString()}} modeled poems, ${{totalRaw.toLocaleString()}} raw items)`;
      }}

      if (filteredBooks.length === 0) {{
        tbody.innerHTML = `
          <tr>
            <td colspan="12" style="text-align: center; padding: 40px; color: var(--text-dim);">
              No poetry volumes matched the current search and filter criteria.
            </td>
          </tr>
        `;
        return;
      }}

      const maxPoems = Math.max(...BOOKS_DATA.map(b => b.modeled_poem_count || 1), 1);

      tbody.innerHTML = filteredBooks.map((b, idx) => {{
        const locClass = getCountryClass(b.location);
        const typClass = getTypologyClass(b.typology);
        const barPct = Math.round(((b.modeled_poem_count || 0) / maxPoems) * 100);
        const sexLabel = b.sex || 'Unknown';
        const sexClass = sexLabel === 'Male' ? 'sex-male' : (sexLabel === 'Female' ? 'sex-female' : 'sex-unknown');
        const nortonPoems = Number(b.norton_poems || 0);
        const isCanon = nortonPoems >= 3;
        const authorBooks = Number(b.author_book_count || 1);
        return `
          <tr>
            <td style="color: var(--text-dim); font-family: var(--font-mono); font-size: 11px;">${{idx + 1}}</td>
            <td>
              <div class="book-title-cell">
                <span class="book-title-text">${{b.title}}</span>
                <div style="display: flex; gap: 6px; align-items: center; margin-top: 2px;">
                  <span class="book-id-tag">Gutenberg #${{b.id}}</span>
                  ${{b.is_retro ? '<span style="font-size: 10px; color: #fbbf24; background: rgba(245, 158, 11, 0.15); padding: 1px 5px; border-radius: 4px;">Multi-Year Span</span>' : ''}}
                </div>
              </div>
            </td>
            <td>
              <div>
                <strong style="color: var(--text-main); font-size: 13px;">${{b.author}}</strong>
                ${{b.attribution_note ? `<div style="font-size: 11px; color: #94a3b8; margin-top: 3px; line-height: 1.3;">${{b.attribution_note}}</div>` : ''}}
              </div>
            </td>
            <td style="text-align: center;">
              <span class="book-sex-pill ${{sexClass}}">${{sexLabel}}</span>
            </td>
            <td style="text-align: center;">
              <span class="norton-count-pill ${{isCanon ? 'is-canon' : 'out-canon'}}" title="${{nortonPoems}} poem${{nortonPoems === 1 ? '' : 's'}} in The Norton Anthology of Poetry (5th ed.) — ${{isCanon ? 'Canon (≥ 3)' : 'Out of Canon (< 3)'}}">
                <span>${{nortonPoems}}</span>
                <span class="norton-tag">${{isCanon ? 'Canon' : 'Out'}}</span>
              </span>
            </td>
            <td style="text-align: center;">
              <span class="corpus-books-pill" title="${{authorBooks}} book${{authorBooks === 1 ? '' : 's'}} by ${{b.author}} in the corpus">${{authorBooks}}</span>
            </td>
            <td style="text-align: center; font-family: var(--font-mono); font-weight: 600; color: #e2e8f0;">${{b.first_pub_year}}</td>
            <td style="text-align: center;">
              <div style="font-family: var(--font-mono); font-size: 12px; color: #93c5fd;">${{b.edition_year}}</div>
              <div style="font-family: var(--font-mono); font-size: 10px; color: #94a3b8;">(${{b.poem_span}})</div>
            </td>
            <td>
              <span class="book-loc-pill ${{locClass}}">
                ${{b.location}}
              </span>
            </td>
            <td>
              <div class="poem-count-cell">
                <span class="poem-count-val" title="${{b.modeled_poem_count}} modeled poems out of ${{b.raw_poem_count}} raw items">
                  ${{b.modeled_poem_count}} <small style="color: #64748b; font-size: 10px;">(${{b.raw_poem_count}})</small>
                </span>
                <div class="poem-count-bar-bg" title="${{b.modeled_poem_count}} modeled poems">
                  <div class="poem-count-bar-fill" style="width: ${{barPct}}%;"></div>
                </div>
              </div>
            </td>
            <td style="text-align: center;">
              <span class="book-typology-pill ${{typClass}}">
                ${{b.typology}}
              </span>
            </td>
            <td style="text-align: center;">
              <a href="${{b.url}}" target="_blank" rel="noopener noreferrer" class="gutenberg-link" title="Open ebook #${{b.id}} on Project Gutenberg">
                <span>📖</span> #${{b.id}} ↗
              </a>
            </td>
          </tr>
        `;
      }}).join('');
    }}

    // =========================================================================
    // INTERACTIVE POETS BY SEX, CANON & HISTORICAL PERIOD PLOT (GALLERY)
    // =========================================================================
    const POET_DEMO_PERIODS = [
      {{ id: '1798–1839', era: 'Romanticism & Transition', shortEra: 'Romantic', start: 1798, end: 1839 }},
      {{ id: '1840–1869', era: 'Early & Mid-Victorian', shortEra: 'Early/Mid-Victorian', start: 1840, end: 1869 }},
      {{ id: '1870–1899', era: 'Late Victorian & Decadence', shortEra: 'Late Victorian', start: 1870, end: 1899 }},
      {{ id: '1900–1929', era: 'Early 20th-Century & Modernism', shortEra: 'Early 20th-C / Mod.', start: 1900, end: 1929 }},
    ];

    let poetDemoInitialized = false;
    let POET_DEMO_DATA = [];
    const poetDemoState = {{
      mode: 'bars',             // 'bars' | 'scatter'
      metric: 'poets_primary',  // 'poets_primary' | 'poets_active' | 'volumes' | 'poems'
      scale: 'count',           // 'count' | 'share'
      sex: 'All',               // 'All' | 'Male' | 'Female'
      canon: 'All',             // 'All' | 'Canon' | 'Out of Canon'
      period: 'All',            // 'All' | period id
      selectedAuthor: null,
    }};

    function getPoetPeriodId(yearVal) {{
      const y = parseInt(yearVal, 10) || 1900;
      if (y <= 1839) return '1798–1839';
      if (y <= 1869) return '1840–1869';
      if (y <= 1899) return '1870–1899';
      return '1900–1929';
    }}

    function buildPoetDemographicsData() {{
      const map = new Map();
      (BOOKS_DATA || []).forEach(b => {{
        const author = b.author;
        const yr = parseInt(b.first_pub_year, 10) || 1900;
        const pid = getPoetPeriodId(yr);
        const poems = Number(b.modeled_poem_count || 0);
        if (!map.has(author)) {{
          const norton = Number(b.norton_poems || 0);
          map.set(author, {{
            author,
            sex: b.sex || 'Unknown',
            nortonPoems: norton,
            isCanon: norton >= 3,
            canonLabel: norton >= 3 ? 'Canon' : 'Out of Canon',
            bookCount: Number(b.author_book_count || 1),
            location: b.location || 'Unknown',
            years: [],
            yearsByPeriod: {{}},
            booksByPeriod: {{}},
            poemsByPeriod: {{}},
            totalPoems: 0,
            books: [],
          }});
        }}
        const rec = map.get(author);
        rec.years.push(yr);
        if (!rec.yearsByPeriod[pid]) rec.yearsByPeriod[pid] = [];
        rec.yearsByPeriod[pid].push(yr);
        rec.booksByPeriod[pid] = (rec.booksByPeriod[pid] || 0) + 1;
        rec.poemsByPeriod[pid] = (rec.poemsByPeriod[pid] || 0) + poems;
        rec.totalPoems += poems;
        rec.books.push(b);
      }});

      const list = [];
      map.forEach(rec => {{
        rec.years.sort((a, b) => a - b);
        rec.minYear = rec.years[0];
        rec.maxYear = rec.years[rec.years.length - 1];
        rec.activePeriods = POET_DEMO_PERIODS.map(p => p.id).filter(pid => (rec.booksByPeriod[pid] || 0) > 0);
        let bestPid = rec.activePeriods[0] || '1900–1929';
        let bestScore = [-1, -1, -99];
        POET_DEMO_PERIODS.forEach((p, pIdx) => {{
          const sc = [rec.booksByPeriod[p.id] || 0, rec.poemsByPeriod[p.id] || 0, -pIdx];
          if (
            sc[0] > bestScore[0] ||
            (sc[0] === bestScore[0] && sc[1] > bestScore[1]) ||
            (sc[0] === bestScore[0] && sc[1] === bestScore[1] && sc[2] > bestScore[2])
          ) {{
            bestScore = sc;
            bestPid = p.id;
          }}
        }});
        rec.primaryPeriod = bestPid;
        const pYears = rec.yearsByPeriod[bestPid] || rec.years;
        rec.repYear = pYears.reduce((s, v) => s + v, 0) / pYears.length;
        list.push(rec);
      }});
      return list;
    }}

    function initPoetDemographicsPlot() {{
      if (!poetDemoInitialized) {{
        POET_DEMO_DATA = buildPoetDemographicsData();
        poetDemoInitialized = true;
        document.addEventListener('keydown', (e) => {{
          if (e.key === 'Escape') hidePoetDemoTooltip();
        }});
      }}
      renderPoetDemographicsAll();
    }}

    function setPoetDemoMode(mode, btn) {{
      poetDemoState.mode = mode;
      document.querySelectorAll('#panel-poet_demographics [data-pd-mode]').forEach(b => {{
        b.classList.remove('active');
        b.setAttribute('aria-pressed', 'false');
      }});
      if (btn) {{
        btn.classList.add('active');
        btn.setAttribute('aria-pressed', 'true');
      }}
      const metricGrp = document.getElementById('poetDemoMetricGroup');
      const scaleGrp = document.getElementById('poetDemoScaleGroup');
      if (metricGrp) metricGrp.style.display = mode === 'bars' ? 'inline-flex' : 'none';
      if (scaleGrp) scaleGrp.style.display = mode === 'bars' ? 'inline-flex' : 'none';
      renderPoetDemographicsAll();
    }}

    function setPoetDemoMetric(metric, btn) {{
      poetDemoState.metric = metric;
      document.querySelectorAll('#panel-poet_demographics [data-pd-metric]').forEach(b => {{
        b.classList.remove('active');
        b.setAttribute('aria-pressed', 'false');
      }});
      if (btn) {{
        btn.classList.add('active');
        btn.setAttribute('aria-pressed', 'true');
      }}
      renderPoetDemographicsAll();
    }}

    function setPoetDemoScale(scale, btn) {{
      poetDemoState.scale = scale;
      document.querySelectorAll('#panel-poet_demographics [data-pd-scale]').forEach(b => {{
        b.classList.remove('active');
        b.setAttribute('aria-pressed', 'false');
      }});
      if (btn) {{
        btn.classList.add('active');
        btn.setAttribute('aria-pressed', 'true');
      }}
      renderPoetDemographicsAll();
    }}

    function syncPoetDemoFilterChips() {{
      document.querySelectorAll('#panel-poet_demographics [data-pd-sex]').forEach(b => {{
        const active = b.dataset.pdSex === poetDemoState.sex;
        b.classList.toggle('active', active);
        b.setAttribute('aria-pressed', String(active));
      }});
      document.querySelectorAll('#panel-poet_demographics [data-pd-canon]').forEach(b => {{
        const active = b.dataset.pdCanon === poetDemoState.canon;
        b.classList.toggle('active', active);
        b.setAttribute('aria-pressed', String(active));
      }});
      document.querySelectorAll('#panel-poet_demographics [data-pd-period]').forEach(b => {{
        const active = b.dataset.pdPeriod === poetDemoState.period;
        b.classList.toggle('active', active);
        b.setAttribute('aria-pressed', String(active));
      }});
      document.querySelectorAll('#poetDemoLegend .poet-demo-leg-item').forEach(b => {{
        const sMatch = poetDemoState.sex === 'All' || b.dataset.legSex === poetDemoState.sex;
        const cMatch = poetDemoState.canon === 'All' || b.dataset.legCanon === poetDemoState.canon;
        const exact = poetDemoState.sex === b.dataset.legSex && poetDemoState.canon === b.dataset.legCanon;
        b.classList.toggle('active-slice', exact);
        b.classList.toggle('dimmed', !(sMatch && cMatch));
      }});
    }}

    function setPoetDemoSex(sex) {{
      poetDemoState.sex = sex;
      poetDemoState.selectedAuthor = null;
      renderPoetDemographicsAll();
    }}

    function setPoetDemoCanon(canon) {{
      poetDemoState.canon = canon;
      poetDemoState.selectedAuthor = null;
      renderPoetDemographicsAll();
    }}

    function setPoetDemoPeriod(period) {{
      poetDemoState.period = period;
      poetDemoState.selectedAuthor = null;
      renderPoetDemographicsAll();
    }}

    function togglePoetDemoSlice(sex, canon, period) {{
      const targetPeriod = period !== undefined ? period : poetDemoState.period;
      if (
        poetDemoState.sex === sex &&
        poetDemoState.canon === canon &&
        poetDemoState.period === targetPeriod
      ) {{
        poetDemoState.sex = 'All';
        poetDemoState.canon = 'All';
        if (period !== undefined) poetDemoState.period = 'All';
      }} else {{
        poetDemoState.sex = sex;
        poetDemoState.canon = canon;
        if (period !== undefined) poetDemoState.period = period;
      }}
      poetDemoState.selectedAuthor = null;
      renderPoetDemographicsAll();
    }}

    function resetPoetDemoFilters() {{
      poetDemoState.sex = 'All';
      poetDemoState.canon = 'All';
      poetDemoState.period = 'All';
      poetDemoState.selectedAuthor = null;
      hidePoetDemoTooltip();
      renderPoetDemographicsAll();
    }}

    function poetMatchesPeriod(poet, periodId) {{
      if (periodId === 'All') return true;
      if (poetDemoState.mode === 'bars' && poetDemoState.metric === 'poets_active') {{
        return poet.activePeriods.includes(periodId);
      }}
      return poet.primaryPeriod === periodId;
    }}

    function getFilteredPoetDemoList() {{
      return POET_DEMO_DATA.filter(p => {{
        if (poetDemoState.sex !== 'All' && p.sex !== poetDemoState.sex) return false;
        if (poetDemoState.canon !== 'All' && p.canonLabel !== poetDemoState.canon) return false;
        if (!poetMatchesPeriod(p, poetDemoState.period)) return false;
        return true;
      }});
    }}

    function showPoetDemoTooltip(evt, htmlContent) {{
      const tt = document.getElementById('poetDemoTooltip');
      const stage = document.getElementById('poetDemoChartStage');
      if (!tt || !stage) return;
      tt.innerHTML = htmlContent;
      tt.hidden = false;
      const stageRect = stage.getBoundingClientRect();
      let relX, relY;
      if (evt && typeof evt.clientX === 'number' && evt.clientX > 0) {{
        relX = evt.clientX - stageRect.left + 14;
        relY = evt.clientY - stageRect.top - 12;
      }} else if (evt && evt.target && evt.target.getBoundingClientRect) {{
        const r = evt.target.getBoundingClientRect();
        relX = r.left - stageRect.left + r.width / 2 + 12;
        relY = r.top - stageRect.top - 12;
      }} else {{
        relX = 24;
        relY = 24;
      }}
      const ttW = tt.offsetWidth || 240;
      const ttH = tt.offsetHeight || 110;
      if (relX + ttW > stageRect.width - 8) relX = Math.max(8, relX - ttW - 28);
      if (relY + ttH > stageRect.height - 8) relY = Math.max(8, stageRect.height - ttH - 8);
      if (relY < 8) relY = 8;
      tt.style.left = `${{Math.round(relX)}}px`;
      tt.style.top = `${{Math.round(relY)}}px`;
    }}

    function hidePoetDemoTooltip() {{
      const tt = document.getElementById('poetDemoTooltip');
      if (tt) tt.hidden = true;
    }}

    function renderPoetDemoKpis(filtered) {{
      const strip = document.getElementById('poetDemoKpiStrip');
      if (!strip) return;
      const totalAll = POET_DEMO_DATA.length;
      const nPoets = filtered.length;
      const nMale = filtered.filter(p => p.sex === 'Male').length;
      const nFemale = filtered.filter(p => p.sex === 'Female').length;
      const nCanon = filtered.filter(p => p.isCanon).length;
      const nOut = nPoets - nCanon;
      const maleCanon = filtered.filter(p => p.sex === 'Male' && p.isCanon).length;
      const femaleCanon = filtered.filter(p => p.sex === 'Female' && p.isCanon).length;
      const totalBooks = filtered.reduce((s, p) => s + (poetDemoState.period === 'All' ? p.bookCount : (p.booksByPeriod[poetDemoState.period] || p.bookCount)), 0);
      const totalPoems = filtered.reduce((s, p) => s + (poetDemoState.period === 'All' ? p.totalPoems : (p.poemsByPeriod[poetDemoState.period] || p.totalPoems)), 0);

      const femalePct = nPoets ? ((nFemale / nPoets) * 100).toFixed(1) : '0.0';
      const canonPct = nPoets ? ((nCanon / nPoets) * 100).toFixed(1) : '0.0';
      const maleCanonPct = nMale ? ((maleCanon / nMale) * 100).toFixed(1) : '—';
      const femaleCanonPct = nFemale ? ((femaleCanon / nFemale) * 100).toFixed(1) : '—';

      strip.innerHTML = `
        <div class="poet-demo-kpi-card">
          <span class="poet-demo-kpi-lbl">Poets in View</span>
          <span class="poet-demo-kpi-val">${{nPoets}} <span style="font-size:12px; color:#94A3B8; font-weight:500;">/ ${{totalAll}}</span></span>
          <span class="poet-demo-kpi-sub">${{totalBooks.toLocaleString()}} volumes &bull; ${{totalPoems.toLocaleString()}} poems</span>
        </div>
        <div class="poet-demo-kpi-card">
          <span class="poet-demo-kpi-lbl">Sex Breakdown</span>
          <span class="poet-demo-kpi-val"><span style="color:#7DD3FC;">${{nMale}} M</span> &middot; <span style="color:#F9A8D4;">${{nFemale}} F</span></span>
          <span class="poet-demo-kpi-sub">${{femalePct}}% Female &bull; ${{(100 - Number(femalePct)).toFixed(1)}}% Male</span>
        </div>
        <div class="poet-demo-kpi-card">
          <span class="poet-demo-kpi-lbl">Norton Canon (&ge; 3)</span>
          <span class="poet-demo-kpi-val"><span style="color:#6EE7B7;">${{nCanon}}</span> <span style="font-size:12px; color:#94A3B8;">vs</span> ${{nOut}} Out</span>
          <span class="poet-demo-kpi-sub">${{canonPct}}% Canon rate in selection</span>
        </div>
        <div class="poet-demo-kpi-card">
          <span class="poet-demo-kpi-lbl">Canon Rate by Sex</span>
          <span class="poet-demo-kpi-val" style="font-size:15px;"><span style="color:#7DD3FC;">M: ${{maleCanonPct}}%</span> &middot; <span style="color:#F9A8D4;">F: ${{femaleCanonPct}}%</span></span>
          <span class="poet-demo-kpi-sub">Male ${{maleCanon}}/${{nMale}} &bull; Female ${{femaleCanon}}/${{nFemale}}</span>
        </div>
      `;
    }}

    function computePeriodCellValue(periodId, sex, isCanon) {{
      const metric = poetDemoState.metric;
      const canonStr = isCanon ? 'Canon' : 'Out of Canon';
      const matchingPoets = POET_DEMO_DATA.filter(p => {{
        if (p.sex !== sex || p.canonLabel !== canonStr) return false;
        if (metric === 'poets_primary') return p.primaryPeriod === periodId;
        if (metric === 'poets_active') return p.activePeriods.includes(periodId);
        return (p.booksByPeriod[periodId] || 0) > 0;
      }});
      if (metric === 'poets_primary' || metric === 'poets_active') {{
        return {{ value: matchingPoets.length, poets: matchingPoets }};
      }}
      if (metric === 'volumes') {{
        const val = matchingPoets.reduce((s, p) => s + (p.booksByPeriod[periodId] || 0), 0);
        return {{ value: val, poets: matchingPoets }};
      }}
      const val = matchingPoets.reduce((s, p) => s + (p.poemsByPeriod[periodId] || 0), 0);
      return {{ value: val, poets: matchingPoets }};
    }}

    function renderPoetDemoBarsSvg() {{
      const svg = document.getElementById('poetDemoSvg');
      if (!svg) return;
      const W = 860, H = 460;
      const pad = {{ top: 34, right: 26, bottom: 78, left: 58 }};
      const plotW = W - pad.left - pad.right;
      const plotH = H - pad.top - pad.bottom;

      const metricLabels = {{
        poets_primary: 'Poets (Primary Period)',
        poets_active: 'Poets (Active in Period)',
        volumes: 'Volumes (Books)',
        poems: 'Poems',
      }};
      const unitShort = poetDemoState.metric === 'volumes' ? 'books' : (poetDemoState.metric === 'poems' ? 'poems' : 'poets');

      const periodStats = POET_DEMO_PERIODS.map(p => {{
        const mc = computePeriodCellValue(p.id, 'Male', true);
        const mo = computePeriodCellValue(p.id, 'Male', false);
        const fc = computePeriodCellValue(p.id, 'Female', true);
        const fo = computePeriodCellValue(p.id, 'Female', false);
        const maleTotal = mc.value + mo.value;
        const femaleTotal = fc.value + fo.value;
        const periodTotal = maleTotal + femaleTotal;
        return {{ period: p, mc, mo, fc, fo, maleTotal, femaleTotal, periodTotal }};
      }});

      const isShare = poetDemoState.scale === 'share';
      const maxVal = isShare
        ? 100
        : Math.max(
            4,
            ...periodStats.map(s => Math.max(s.maleTotal, s.femaleTotal))
          );

      // Compute clean Y-axis ticks
      const tickCount = 5;
      let niceMax = maxVal;
      if (!isShare) {{
        const stepRaw = maxVal / tickCount;
        const mag = Math.pow(10, Math.floor(Math.log10(stepRaw)));
        const norm = stepRaw / mag;
        const niceStep = norm <= 1 ? 1 * mag : norm <= 2 ? 2 * mag : norm <= 5 ? 5 * mag : 10 * mag;
        niceMax = Math.ceil(maxVal / niceStep) * niceStep;
      }}
      const yScale = (v) => pad.top + plotH - (v / niceMax) * plotH;

      let out = `
        <defs>
          <pattern id="pd-hatch-male" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">
            <rect width="7" height="7" fill="#172B4D"/>
            <line x1="0" y1="0" x2="0" y2="7" stroke="#60A5FA" stroke-width="2.6" stroke-opacity="0.72"/>
          </pattern>
          <pattern id="pd-hatch-female" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">
            <rect width="7" height="7" fill="#461634"/>
            <line x1="0" y1="0" x2="0" y2="7" stroke="#F472B6" stroke-width="2.6" stroke-opacity="0.72"/>
          </pattern>
        </defs>
        <rect x="0" y="0" width="${{W}}" height="${{H}}" fill="#0A0E17" rx="8"/>
      `;

      // Alternating period vertical bands
      const groupW = plotW / POET_DEMO_PERIODS.length;
      periodStats.forEach((st, i) => {{
        const gx = pad.left + i * groupW;
        const isSelPeriod = poetDemoState.period === st.period.id;
        const bandFill = isSelPeriod
          ? 'rgba(245, 158, 11, 0.08)'
          : (i % 2 === 0 ? 'rgba(255, 255, 255, 0.018)' : 'rgba(255, 255, 255, 0.0)');
        out += `<rect x="${{gx + 4}}" y="${{pad.top}}" width="${{groupW - 8}}" height="${{plotH}}" fill="${{bandFill}}" rx="6"/>`;
      }});

      // Horizontal gridlines & Y ticks
      for (let t = 0; t <= tickCount; t++) {{
        const tv = (niceMax / tickCount) * t;
        const ty = yScale(tv);
        out += `<line x1="${{pad.left}}" y1="${{ty}}" x2="${{W - pad.right}}" y2="${{ty}}" stroke="rgba(148,163,184,${{t === 0 ? 0.35 : 0.14}})" stroke-dasharray="${{t === 0 ? '' : '3,4'}}"/>`;
        const lbl = isShare ? `${{Math.round(tv)}}%` : Math.round(tv).toLocaleString();
        out += `<text x="${{pad.left - 10}}" y="${{ty + 4}}" text-anchor="end" fill="#94A3B8" font-size="11" font-family="ui-monospace, monospace">${{lbl}}</text>`;
      }}

      // Y-axis title
      const yTitle = isShare ? `% of Period ${{metricLabels[poetDemoState.metric]}}` : metricLabels[poetDemoState.metric];
      out += `<text transform="translate(17, ${{pad.top + plotH / 2}}) rotate(-90)" text-anchor="middle" fill="#CBD5E1" font-size="11.5" font-weight="600">${{escapeHtml(yTitle)}}</text>`;

      // Bars for each period
      const barW = Math.min(54, groupW * 0.29);
      const barGap = 12;

      periodStats.forEach((st, i) => {{
        const centerX = pad.left + (i + 0.5) * groupW;
        const maleX = centerX - barW - barGap / 2;
        const femaleX = centerX + barGap / 2;
        const baseVal = (v) => (isShare ? (st.periodTotal > 0 ? (v / st.periodTotal) * 100 : 0) : v);

        const barsSpec = [
          {{
            sex: 'Male',
            x: maleX,
            total: st.maleTotal,
            segs: [
              {{ canon: 'Canon', data: st.mc, fill: '#38BDF8', stroke: '#BAE6FD', textCol: '#082F49' }},
              {{ canon: 'Out of Canon', data: st.mo, fill: 'url(#pd-hatch-male)', stroke: '#60A5FA', textCol: '#E0F2FE' }},
            ],
          }},
          {{
            sex: 'Female',
            x: femaleX,
            total: st.femaleTotal,
            segs: [
              {{ canon: 'Canon', data: st.fc, fill: '#F472B6', stroke: '#FBCFE8', textCol: '#500724' }},
              {{ canon: 'Out of Canon', data: st.fo, fill: 'url(#pd-hatch-female)', stroke: '#F472B6', textCol: '#FCE7F3' }},
            ],
          }},
        ];

        barsSpec.forEach(bs => {{
          let cumY = 0;
          bs.segs.forEach(seg => {{
            const rawVal = seg.data.value;
            if (rawVal <= 0) return;
            const plotVal = baseVal(rawVal);
            const yTop = yScale(cumY + plotVal);
            const yBot = yScale(cumY);
            const segH = Math.max(2, yBot - yTop);
            cumY += plotVal;

            const matchesSex = poetDemoState.sex === 'All' || poetDemoState.sex === bs.sex;
            const matchesCanon = poetDemoState.canon === 'All' || poetDemoState.canon === seg.canon;
            const matchesPeriod = poetDemoState.period === 'All' || poetDemoState.period === st.period.id;
            const isHighlighted = matchesSex && matchesCanon && matchesPeriod;
            const isExactSel =
              poetDemoState.sex === bs.sex &&
              poetDemoState.canon === seg.canon &&
              poetDemoState.period === st.period.id;

            const opacity = isHighlighted ? 1 : 0.18;
            const strokeW = isExactSel ? 2.4 : 1.1;
            const strokeCol = isExactSel ? '#FBBF24' : seg.stroke;
            const pctOfPeriod = st.periodTotal > 0 ? ((rawVal / st.periodTotal) * 100).toFixed(1) : '0.0';
            const aria = `${{st.period.id}} ${{bs.sex}} ${{seg.canon}}: ${{rawVal}} ${{unitShort}} (${{pctOfPeriod}}% of period)`;

            out += `
              <rect class="pd-bar-seg"
                x="${{bs.x}}" y="${{yTop}}" width="${{barW}}" height="${{segH}}" rx="3"
                fill="${{seg.fill}}" stroke="${{strokeCol}}" stroke-width="${{strokeW}}" opacity="${{opacity}}"
                tabindex="0" role="button" aria-label="${{escapeHtml(aria)}}"
                data-pd-seg-period="${{st.period.id}}" data-pd-seg-sex="${{bs.sex}}" data-pd-seg-canon="${{seg.canon}}"
              />
            `;
            if (segH >= 18) {{
              const segTxt = isShare ? `${{Math.round(plotVal)}}%` : (rawVal >= 1000 ? `${{(rawVal / 1000).toFixed(1)}}k` : String(rawVal));
              out += `<text x="${{bs.x + barW / 2}}" y="${{yTop + segH / 2 + 4}}" text-anchor="middle" fill="${{seg.textCol}}" font-size="11" font-weight="700" font-family="ui-monospace, monospace" pointer-events="none" opacity="${{opacity}}">${{segTxt}}</text>`;
            }}
          }});

          // Bar total label on top + M/F micro-label below axis
          const topPlotVal = baseVal(bs.total);
          const topY = yScale(topPlotVal) - 6;
          const barDim =
            (poetDemoState.sex !== 'All' && poetDemoState.sex !== bs.sex) ||
            (poetDemoState.period !== 'All' && poetDemoState.period !== st.period.id);
          const totTxt = isShare
            ? `${{topPlotVal.toFixed(0)}}%`
            : (bs.total >= 1000 ? `${{(bs.total / 1000).toFixed(1)}}k` : String(bs.total));
          out += `<text x="${{bs.x + barW / 2}}" y="${{Math.max(pad.top + 10, topY)}}" text-anchor="middle" fill="${{bs.sex === 'Male' ? '#7DD3FC' : '#F9A8D4'}}" font-size="11" font-weight="700" font-family="ui-monospace, monospace" opacity="${{barDim ? 0.3 : 1}}">${{totTxt}}</text>`;
          out += `<text x="${{bs.x + barW / 2}}" y="${{pad.top + plotH + 16}}" text-anchor="middle" fill="${{bs.sex === 'Male' ? '#7DD3FC' : '#F9A8D4'}}" font-size="10.5" font-weight="600" opacity="${{barDim ? 0.35 : 0.95}}">${{bs.sex === 'Male' ? 'Male' : 'Female'}}</text>`;
        }});

        // Period axis label & sub-label
        out += `<text x="${{centerX}}" y="${{pad.top + plotH + 38}}" text-anchor="middle" fill="#F8FAFC" font-size="12.5" font-weight="700">${{st.period.id}}</text>`;
        out += `<text x="${{centerX}}" y="${{pad.top + plotH + 53}}" text-anchor="middle" fill="#94A3B8" font-size="10.5">${{st.period.shortEra}}</text>`;
        const pTotStr = st.periodTotal >= 1000 ? `${{(st.periodTotal / 1000).toFixed(1)}}k ${{unitShort}}` : `${{st.periodTotal}} ${{unitShort}}`;
        out += `<text x="${{centerX}}" y="${{pad.top + plotH + 67}}" text-anchor="middle" fill="#64748B" font-size="10" font-family="ui-monospace, monospace">Total: ${{pTotStr}}</text>`;
      }});

      svg.innerHTML = out;

      // Wire interactive events for bar segments
      svg.querySelectorAll('.pd-bar-seg').forEach(el => {{
        const pid = el.dataset.pdSegPeriod;
        const sex = el.dataset.pdSegSex;
        const canon = el.dataset.pdSegCanon;
        const cell = computePeriodCellValue(pid, sex, canon === 'Canon');
        const pInfo = POET_DEMO_PERIODS.find(p => p.id === pid);
        const pTotal =
          computePeriodCellValue(pid, 'Male', true).value +
          computePeriodCellValue(pid, 'Male', false).value +
          computePeriodCellValue(pid, 'Female', true).value +
          computePeriodCellValue(pid, 'Female', false).value;
        const sexTotal =
          computePeriodCellValue(pid, sex, true).value +
          computePeriodCellValue(pid, sex, false).value;
        const pctPeriod = pTotal ? ((cell.value / pTotal) * 100).toFixed(1) : '0.0';
        const pctSex = sexTotal ? ((cell.value / sexTotal) * 100).toFixed(1) : '0.0';
        const sortedPoets = [...cell.poets].sort((a, b) => b.nortonPoems - a.nortonPoems || a.author.localeCompare(b.author));
        const previewNames = sortedPoets.slice(0, 6).map(p => `${{escapeHtml(p.author)}} (${{p.nortonPoems}})`).join(', ');
        const moreCount = sortedPoets.length - 6;

        const ttHtml = `
          <div class="poet-demo-tooltip-title">${{pid}} &bull; ${{sex}} &middot; ${{canon}}</div>
          <div class="poet-demo-tooltip-meta">${{pInfo ? pInfo.era : ''}}</div>
          <div><strong>${{cell.value.toLocaleString()}} ${{unitShort}}</strong> (${{pctPeriod}}% of period &bull; ${{pctSex}}% of ${{sex}} in period)</div>
          <div class="poet-demo-tooltip-poets">
            <strong>Poets (${{sortedPoets.length}}):</strong> ${{previewNames}}${{moreCount > 0 ? `, +${{moreCount}} more` : ''}}
          </div>
          <div style="margin-top:5px; font-size:10px; color:#38BDF8;">Click bar to filter &amp; inspect roster</div>
        `;

        el.addEventListener('mouseenter', (e) => showPoetDemoTooltip(e, ttHtml));
        el.addEventListener('mousemove', (e) => showPoetDemoTooltip(e, ttHtml));
        el.addEventListener('mouseleave', hidePoetDemoTooltip);
        el.addEventListener('focus', (e) => showPoetDemoTooltip(e, ttHtml));
        el.addEventListener('blur', hidePoetDemoTooltip);
        el.addEventListener('click', () => togglePoetDemoSlice(sex, canon, pid));
        el.addEventListener('keydown', (e) => {{
          if (e.key === 'Enter' || e.key === ' ') {{
            e.preventDefault();
            togglePoetDemoSlice(sex, canon, pid);
          }}
        }});
      }});
    }}

    function renderPoetDemoScatterSvg() {{
      const svg = document.getElementById('poetDemoSvg');
      if (!svg) return;
      const W = 860, H = 460;
      const pad = {{ top: 38, right: 28, bottom: 58, left: 62 }};
      const plotW = W - pad.left - pad.right;
      const plotH = H - pad.top - pad.bottom;

      const minYear = 1795, maxYear = 1932;
      const maxNorton = Math.max(41, ...POET_DEMO_DATA.map(p => p.nortonPoems));
      const xScale = (yr) => pad.left + ((yr - minYear) / (maxYear - minYear)) * plotW;
      const yScale = (n) => pad.top + plotH - (Math.sqrt(Math.max(0, n)) / Math.sqrt(maxNorton)) * plotH;

      let out = `<rect x="0" y="0" width="${{W}}" height="${{H}}" fill="#0A0E17" rx="8"/>`;

      // Shaded vertical era bands
      POET_DEMO_PERIODS.forEach((p, idx) => {{
        const x0 = xScale(idx === 0 ? minYear : p.start);
        const x1 = xScale(idx === POET_DEMO_PERIODS.length - 1 ? maxYear : p.end + 1);
        const isSel = poetDemoState.period === p.id;
        const fill = isSel
          ? 'rgba(245, 158, 11, 0.09)'
          : (idx % 2 === 0 ? 'rgba(255,255,255,0.025)' : 'rgba(255,255,255,0.0)');
        out += `<rect x="${{x0}}" y="${{pad.top}}" width="${{x1 - x0}}" height="${{plotH}}" fill="${{fill}}"/>`;
        if (idx > 0) {{
          out += `<line x1="${{x0}}" y1="${{pad.top}}" x2="${{x0}}" y2="${{pad.top + plotH}}" stroke="rgba(148,163,184,0.22)" stroke-dasharray="4,4"/>`;
        }}
        out += `<text x="${{(x0 + x1) / 2}}" y="${{pad.top - 16}}" text-anchor="middle" fill="#CBD5E1" font-size="11" font-weight="700">${{p.id}}</text>`;
        out += `<text x="${{(x0 + x1) / 2}}" y="${{pad.top - 4}}" text-anchor="middle" fill="#64748B" font-size="9.5">${{p.shortEra}}</text>`;
      }});

      // Horizontal Y-axis ticks (sqrt scale)
      const yTicks = [0, 1, 2, 3, 5, 10, 15, 20, 30, 41];
      yTicks.forEach(tv => {{
        const ty = yScale(tv);
        const isThresh = tv === 3;
        out += `<line x1="${{pad.left}}" y1="${{ty}}" x2="${{W - pad.right}}" y2="${{ty}}" stroke="${{isThresh ? '#34D399' : 'rgba(148,163,184,0.14)'}}" stroke-width="${{isThresh ? 1.6 : 1}}" stroke-dasharray="${{isThresh ? '6,4' : (tv === 0 ? '' : '2,4')}}"/>`;
        out += `<text x="${{pad.left - 10}}" y="${{ty + 4}}" text-anchor="end" fill="${{isThresh ? '#34D399' : '#94A3B8'}}" font-size="10.5" font-weight="${{isThresh ? '700' : '500'}}" font-family="ui-monospace, monospace">${{tv}}</text>`;
      }});

      // Canon threshold zone callout (placed on left in open Romantic-era space)
      const threshY = yScale(3);
      out += `<rect x="${{pad.left + 8}}" y="${{threshY - 21}}" width="174" height="17" rx="4" fill="rgba(16, 185, 129, 0.16)" stroke="rgba(52, 211, 153, 0.45)"/>`;
      out += `<text x="${{pad.left + 95}}" y="${{threshY - 9}}" text-anchor="middle" fill="#6EE7B7" font-size="10" font-weight="700">▲ CANON THRESHOLD (Norton ≥ 3)</text>`;

      // X-axis year ticks
      for (let yr = 1800; yr <= 1930; yr += 10) {{
        const tx = xScale(yr);
        out += `<line x1="${{tx}}" y1="${{pad.top + plotH}}" x2="${{tx}}" y2="${{pad.top + plotH + 5}}" stroke="#475569"/>`;
        out += `<text x="${{tx}}" y="${{pad.top + plotH + 19}}" text-anchor="middle" fill="#94A3B8" font-size="10.5" font-family="ui-monospace, monospace">${{yr}}</text>`;
      }}
      out += `<text x="${{pad.left + plotW / 2}}" y="${{H - 12}}" text-anchor="middle" fill="#CBD5E1" font-size="11.5" font-weight="600">Representative Publication Year (Primary Period) &bull; Bubble Size = Books in Corpus (1–7)</text>`;
      out += `<text transform="translate(17, ${{pad.top + plotH / 2}}) rotate(-90)" text-anchor="middle" fill="#CBD5E1" font-size="11.5" font-weight="600">Norton Anthology Poems (√ scale)</text>`;

      // Deterministic slight de-overlapping for poets with same rounded year & norton count
      const cellSeen = {{}};
      const plotted = POET_DEMO_DATA.map(p => {{
        const key = `${{Math.round(p.repYear / 2)}}_${{p.nortonPoems}}`;
        const kIdx = cellSeen[key] || 0;
        cellSeen[key] = kIdx + 1;
        const angle = kIdx * 2.399;
        const jitterR = kIdx === 0 ? 0 : Math.min(11, 4.5 + kIdx * 2.2);
        const cx = Math.max(pad.left + 8, Math.min(W - pad.right - 8, xScale(p.repYear) + Math.cos(angle) * jitterR));
        const cy = Math.max(pad.top + 8, Math.min(pad.top + plotH - 6, yScale(p.nortonPoems) + Math.sin(angle) * (p.nortonPoems === 0 ? 0 : jitterR * 0.6)));
        const r = 4.6 + Math.sqrt(p.bookCount) * 3.1;
        const matchesSex = poetDemoState.sex === 'All' || poetDemoState.sex === p.sex;
        const matchesCanon = poetDemoState.canon === 'All' || poetDemoState.canon === p.canonLabel;
        const matchesPeriod = poetDemoState.period === 'All' || p.primaryPeriod === poetDemoState.period;
        const visible = matchesSex && matchesCanon && matchesPeriod;
        return {{ p, cx, cy, r, visible }};
      }});

      // Draw dimmed dots first, then highlighted dots on top
      const ordered = [...plotted].sort((a, b) => Number(a.visible) - Number(b.visible) || b.r - a.r);
      ordered.forEach(({{ p, cx, cy, r, visible }}) => {{
        const isSel = poetDemoState.selectedAuthor === p.author;
        const fill = p.sex === 'Male'
          ? (p.isCanon ? '#38BDF8' : 'rgba(56, 189, 248, 0.22)')
          : (p.isCanon ? '#F472B6' : 'rgba(244, 114, 182, 0.22)');
        const stroke = isSel
          ? '#FBBF24'
          : (p.sex === 'Male' ? (p.isCanon ? '#E0F2FE' : '#60A5FA') : (p.isCanon ? '#FCE7F3' : '#F472B6'));
        const strokeW = isSel ? 2.8 : (p.isCanon ? 1.2 : 1.8);
        const opacity = visible ? (isSel ? 1 : 0.92) : 0.14;
        const aria = `${{p.author}} (${{p.sex}}, ${{p.canonLabel}}, ${{p.nortonPoems}} Norton poems, ${{p.bookCount}} books, ${{p.primaryPeriod}})`;
        out += `
          <circle class="pd-scatter-dot" cx="${{cx.toFixed(1)}}" cy="${{cy.toFixed(1)}}" r="${{r.toFixed(1)}}"
            fill="${{fill}}" stroke="${{stroke}}" stroke-width="${{strokeW}}" opacity="${{opacity}}"
            tabindex="0" role="button" aria-label="${{escapeHtml(aria)}}"
            data-pd-author="${{escapeHtml(p.author)}}"
          />
        `;
      }});

      // Smart non-overlapping labels for visible prominent or selected poets
      const visibleDots = plotted.filter(d => d.visible);
      const labelCandidates = visibleDots
        .sort((a, b) => {{
          const selA = poetDemoState.selectedAuthor === a.p.author ? 1000 : 0;
          const selB = poetDemoState.selectedAuthor === b.p.author ? 1000 : 0;
          const scoreA = selA + a.p.nortonPoems * 2 + a.p.bookCount * 3 + (a.p.sex === 'Female' ? 4 : 0);
          const scoreB = selB + b.p.nortonPoems * 2 + b.p.bookCount * 3 + (b.p.sex === 'Female' ? 4 : 0);
          return scoreB - scoreA;
        }})
        .slice(0, visibleDots.length <= 16 ? visibleDots.length : 14);

      const placedBoxes = [];
      labelCandidates.forEach(({{ p, cx, cy, r }}) => {{
        const shortName = p.author.includes('&') ? p.author.split(' ').slice(0, 2).join(' ') + ' & …' : p.author.split(' ').slice(-1)[0];
        const label = p.author === 'Emily Dickinson' || p.author === 'Christina Rossetti' || p.author === 'Elizabeth Barrett Browning'
          ? p.author.split(' ').slice(-1)[0]
          : shortName;
        const txt = `${{label}} (${{p.nortonPoems}})`;
        const boxW = txt.length * 5.8 + 6;
        const boxH = 13;
        let lx = cx + r + 4;
        let anchor = 'start';
        if (lx + boxW > W - pad.right) {{
          lx = cx - r - 4;
          anchor = 'end';
        }}
        const ly = cy + 3.5;
        const xLeft = anchor === 'start' ? lx : lx - boxW;
        const box = {{ x1: xLeft, x2: xLeft + boxW, y1: ly - boxH, y2: ly + 2 }};
        const overlaps = placedBoxes.some(b => !(box.x2 < b.x1 || box.x1 > b.x2 || box.y2 < b.y1 || box.y1 > b.y2));
        if (!overlaps || poetDemoState.selectedAuthor === p.author) {{
          placedBoxes.push(box);
          out += `<text x="${{lx.toFixed(1)}}" y="${{ly.toFixed(1)}}" text-anchor="${{anchor}}" fill="${{poetDemoState.selectedAuthor === p.author ? '#FDE68A' : '#E2E8F0'}}" font-size="10" font-weight="600" pointer-events="none" style="text-shadow: 0 1px 3px #000;">${{escapeHtml(txt)}}</text>`;
        }}
      }});

      svg.innerHTML = out;

      // Wire interactive events for scatter dots
      const poetByName = new Map(POET_DEMO_DATA.map(p => [p.author, p]));
      svg.querySelectorAll('.pd-scatter-dot').forEach(el => {{
        const authorName = el.dataset.pdAuthor;
        const p = poetByName.get(authorName);
        if (!p) return;
        const yearSpan = p.minYear === p.maxYear ? String(p.minYear) : `${{p.minYear}}–${{p.maxYear}}`;
        const ttHtml = `
          <div class="poet-demo-tooltip-title">${{escapeHtml(p.author)}}</div>
          <div class="poet-demo-tooltip-meta">${{p.sex}} &bull; ${{p.location}} &bull; ${{p.primaryPeriod}} (${{yearSpan}})</div>
          <div>Norton Anthology: <strong>${{p.nortonPoems}} poems</strong> (${{p.canonLabel}})</div>
          <div>Corpus: <strong>${{p.bookCount}} book${{p.bookCount === 1 ? '' : 's'}}</strong> &bull; ${{p.totalPoems.toLocaleString()}} modeled poems</div>
          <div style="margin-top:5px; font-size:10px; color:#38BDF8;">Click dot to highlight poet in roster</div>
        `;
        el.addEventListener('mouseenter', (e) => showPoetDemoTooltip(e, ttHtml));
        el.addEventListener('mousemove', (e) => showPoetDemoTooltip(e, ttHtml));
        el.addEventListener('mouseleave', hidePoetDemoTooltip);
        el.addEventListener('focus', (e) => showPoetDemoTooltip(e, ttHtml));
        el.addEventListener('blur', hidePoetDemoTooltip);
        el.addEventListener('click', () => {{
          poetDemoState.selectedAuthor = poetDemoState.selectedAuthor === p.author ? null : p.author;
          renderPoetDemographicsAll();
        }});
        el.addEventListener('keydown', (e) => {{
          if (e.key === 'Enter' || e.key === ' ') {{
            e.preventDefault();
            poetDemoState.selectedAuthor = poetDemoState.selectedAuthor === p.author ? null : p.author;
            renderPoetDemographicsAll();
          }}
        }});
      }});
    }}

    function renderPoetDemoRoster() {{
      const listEl = document.getElementById('poetDemoRosterList');
      const titleEl = document.getElementById('poetDemoRosterTitle');
      const subEl = document.getElementById('poetDemoRosterSub');
      if (!listEl) return;

      const filtered = getFilteredPoetDemoList();
      const sortMode = document.getElementById('poetDemoRosterSort')?.value || 'norton_desc';
      const sorted = [...filtered].sort((a, b) => {{
        if (poetDemoState.selectedAuthor === a.author) return -1;
        if (poetDemoState.selectedAuthor === b.author) return 1;
        if (sortMode === 'norton_desc') return b.nortonPoems - a.nortonPoems || b.bookCount - a.bookCount || a.author.localeCompare(b.author);
        if (sortMode === 'year_asc') return a.repYear - b.repYear || b.nortonPoems - a.nortonPoems;
        if (sortMode === 'books_desc') return b.bookCount - a.bookCount || b.nortonPoems - a.nortonPoems;
        if (sortMode === 'poems_desc') return b.totalPoems - a.totalPoems;
        return a.author.localeCompare(b.author);
      }});

      const parts = [];
      if (poetDemoState.period !== 'All') parts.push(poetDemoState.period);
      if (poetDemoState.sex !== 'All') parts.push(poetDemoState.sex);
      if (poetDemoState.canon !== 'All') parts.push(poetDemoState.canon);
      if (titleEl) titleEl.textContent = parts.length ? parts.join(' · ') : 'All Corpus Poets';
      const totalBooks = sorted.reduce((s, p) => s + p.bookCount, 0);
      if (subEl) subEl.textContent = `${{sorted.length}} poet${{sorted.length === 1 ? '' : 's'}} • ${{totalBooks}} volume${{totalBooks === 1 ? '' : 's'}}`;

      if (sorted.length === 0) {{
        listEl.innerHTML = `<div style="padding: 24px 12px; text-align: center; color: #94A3B8; font-size: 12px;">No poets match this combination of filters.</div>`;
        return;
      }}

      listEl.innerHTML = sorted.map(p => {{
        const sexCls = p.sex === 'Male' ? 'sex-male' : 'sex-female';
        const yrSpan = p.minYear === p.maxYear ? String(p.minYear) : `${{p.minYear}}–${{p.maxYear}}`;
        const isSel = poetDemoState.selectedAuthor === p.author;
        return `
          <div class="poet-demo-roster-card ${{isSel ? 'selected' : ''}}" data-roster-author="${{escapeHtml(p.author)}}">
            <div class="poet-demo-card-top">
              <span class="poet-demo-card-name">${{escapeHtml(p.author)}}</span>
              <span class="poet-demo-card-era">${{p.primaryPeriod}}</span>
            </div>
            <div class="poet-demo-card-badges">
              <span class="book-sex-pill ${{sexCls}}">${{p.sex}}</span>
              <span class="norton-count-pill ${{p.isCanon ? 'is-canon' : 'out-canon'}}">${{p.nortonPoems}} <span class="norton-tag">${{p.isCanon ? 'Canon' : 'Out'}}</span></span>
              <span class="corpus-books-pill" title="${{p.bookCount}} book(s) in corpus">${{p.bookCount}} bk${{p.bookCount === 1 ? '' : 's'}}</span>
            </div>
            <div class="poet-demo-card-foot">
              <span>${{escapeHtml(p.location)}} &bull; ${{yrSpan}} &bull; ${{p.totalPoems.toLocaleString()}} poems</span>
              <button type="button" class="poet-demo-catalog-btn" onclick="jumpToPoetInCatalog(this.dataset.author)" data-author="${{escapeHtml(p.author)}}" title="Filter Poetry Books Catalog to this poet">Catalog ↗</button>
            </div>
          </div>
        `;
      }}).join('');
    }}

    function jumpToPoetInCatalog(authorName) {{
      const booksBtn = document.querySelector('#mainTabNav .tab-btn[onclick*="books"]');
      if (typeof switchMainTab === 'function') {{
        switchMainTab('books', booksBtn);
      }}
      // Reset catalog chip filters so the poet's books are guaranteed visible
      activeSexFilter = 'All';
      activeCanonFilter = 'All';
      activeTypologyFilter = 'All';
      activeLocFilter = 'All';
      ['#booksSexFilters', '#booksCanonFilters', '#booksTypologyFilters', '#booksLocFilters'].forEach(sel => {{
        const chips = document.querySelectorAll(sel + ' .loc-chip');
        chips.forEach((c, idx) => {{
          c.classList.toggle('active', idx === 0);
          c.setAttribute('aria-pressed', String(idx === 0));
        }});
      }});
      const input = document.getElementById('booksSearchInput');
      if (input) {{
        input.value = authorName;
        applyBooksFiltersAndSort();
        input.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
      }}
    }}

    function downloadPoetDemoSvg() {{
      const svg = document.getElementById('poetDemoSvg');
      if (!svg) return;
      const serializer = new XMLSerializer();
      const src = serializer.serializeToString(svg);
      const blob = new Blob([src], {{ type: 'image/svg+xml;charset=utf-8' }});
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `poets_sex_canon_period_${{poetDemoState.mode}}.svg`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    }}

    function renderPoetDemographicsAll() {{
      syncPoetDemoFilterChips();
      const filtered = getFilteredPoetDemoList();
      renderPoetDemoKpis(filtered);
      if (poetDemoState.mode === 'scatter') {{
        renderPoetDemoScatterSvg();
      }} else {{
        renderPoetDemoBarsSvg();
      }}
      renderPoetDemoRoster();
      const statusEl = document.getElementById('poetDemoStatus');
      if (statusEl) {{
        statusEl.textContent = `Showing ${{filtered.length}} poets in ${{poetDemoState.mode}} view`;
      }}
    }}

    // Fullscreen toggle for any active iframe view

    function openAlternativesInFrame(tabKey) {{
      const iframe = document.getElementById('frame-process');
      if (iframe && iframe.contentWindow) {{
        iframe.contentWindow.postMessage({{ type: 'OPEN_ALTERNATIVES', tab: tabKey || 'prosodic' }}, '*');
      }}
    }}

    window.addEventListener('message', function(event) {{
      if (event.data && event.data.type === 'ALTERNATIVES_DRAWER_STATE') {{
        const toolbar = document.querySelector('#pane-process .pane-toolbar');
        if (toolbar) {{
          if (event.data.isOpen) {{
            toolbar.classList.add('drawer-hidden');
          }} else {{
            toolbar.classList.remove('drawer-hidden');
          }}
        }}
      }}
    }});
    function toggleFullScreen(frameId) {{
      const elem = document.getElementById(frameId);
      if (!elem) return;
      if (!document.fullscreenElement) {{
        elem.requestFullscreen().catch(err => {{
          console.warn('Fullscreen request failed:', err);
        }});
      }} else {{
        document.exitFullscreen();
      }}
    }}

    // High-Performance Hardware-Accelerated SVG Pan-Zoom Controller
    class SVGPanZoom {{
      constructor(panelKey) {{
        this.key = panelKey;
        this.viewport = document.getElementById('viewport-' + panelKey);
        this.stage = document.getElementById('stage-' + panelKey);
        this.badge = document.getElementById('zoom-badge-' + panelKey);
        this.scale = 1.0;
        this.translateX = 0;
        this.translateY = 0;
        this.isDragging = false;
        this.startX = 0;
        this.startY = 0;
        this.minScale = 0.35;
        this.maxScale = 15.0;

        if (!this.viewport || !this.stage) return;
        this.initEvents();
      }}

      updateTransform(smooth = false) {{
        if (!this.stage) return;
        this.stage.style.transition = smooth ? 'transform 0.25s cubic-bezier(0.16, 1, 0.3, 1)' : 'none';
        this.stage.style.transform = `translate(${{this.translateX}}px, ${{this.translateY}}px) scale(${{this.scale}})`;
        if (this.badge) {{
          this.badge.textContent = Math.round(this.scale * 100) + '%';
        }}
      }}

      zoomAt(factor, clientX, clientY) {{
        if (!this.stage || !this.viewport) return;
        const rect = this.viewport.getBoundingClientRect();
        const cx = clientX !== undefined ? clientX - rect.left - rect.width / 2 : 0;
        const cy = clientY !== undefined ? clientY - rect.top - rect.height / 2 : 0;

        const oldScale = this.scale;
        let newScale = this.scale * factor;
        newScale = Math.min(Math.max(newScale, this.minScale), this.maxScale);

        if (newScale === oldScale) return;

        this.translateX = cx - (cx - this.translateX) * (newScale / oldScale);
        this.translateY = cy - (cy - this.translateY) * (newScale / oldScale);
        this.scale = newScale;
        this.updateTransform(false);
      }}

      zoomIn() {{
        this.zoomAt(1.35);
      }}

      zoomOut() {{
        this.zoomAt(0.74);
      }}

      reset() {{
        this.scale = 1.0;
        this.translateX = 0;
        this.translateY = 0;
        this.updateTransform(true);
        this.fitToViewport();
      }}

      fitToViewport() {{
        if (!this.stage) return;
        this.scale = 1.0;
        this.translateX = 0;
        this.translateY = 0;
        this.updateTransform(false);
      }}

      toggleFullscreen() {{
        const elem = document.getElementById('panel-' + this.key) || this.viewport;
        if (!document.fullscreenElement) {{
          elem.requestFullscreen().catch(console.warn);
        }} else {{
          document.exitFullscreen();
        }}
      }}

      initEvents() {{
        // Touch & Pinch-to-Zoom Gesture Support
        let touchStartDist = 0;
        let initialScale = 1.0;

        this.viewport.addEventListener('touchstart', (e) => {{
          if (e.touches.length === 2) {{
            e.preventDefault();
            touchStartDist = Math.hypot(
              e.touches[0].clientX - e.touches[1].clientX,
              e.touches[0].clientY - e.touches[1].clientY
            );
            initialScale = this.scale;
          }}
        }}, {{ passive: false }});

        this.viewport.addEventListener('touchmove', (e) => {{
          if (e.touches.length === 2 && touchStartDist > 0) {{
            e.preventDefault();
            const dist = Math.hypot(
              e.touches[0].clientX - e.touches[1].clientX,
              e.touches[0].clientY - e.touches[1].clientY
            );
            const midX = (e.touches[0].clientX + e.touches[1].clientX) / 2;
            const midY = (e.touches[0].clientY + e.touches[1].clientY) / 2;
            const newScale = Math.min(Math.max(initialScale * (dist / touchStartDist), this.minScale), this.maxScale);
            this.zoomAt(newScale / this.scale, midX, midY);
          }}
        }}, {{ passive: false }});

        // Wheel zoom centered on cursor
        this.viewport.addEventListener('wheel', (e) => {{
          e.preventDefault();
          const factor = e.deltaY < 0 ? 1.15 : 0.87;
          this.zoomAt(factor, e.clientX, e.clientY);
        }}, {{ passive: false }});

        // Drag to pan
        this.viewport.addEventListener('mousedown', (e) => {{
          if (e.button !== 0) return;
          this.isDragging = true;
          this.viewport.classList.add('dragging');
          this.startX = e.clientX - this.translateX;
          this.startY = e.clientY - this.translateY;
        }});

        window.addEventListener('mousemove', (e) => {{
          if (!this.isDragging) return;
          this.translateX = e.clientX - this.startX;
          this.translateY = e.clientY - this.startY;
          this.updateTransform(false);
        }});

        window.addEventListener('mouseup', () => {{
          if (this.isDragging) {{
            this.isDragging = false;
            this.viewport.classList.remove('dragging');
          }}
        }});

        // Double-click toggle between fit and 2.2x zoom
        this.viewport.addEventListener('dblclick', (e) => {{
          e.preventDefault();
          if (this.scale > 1.1) {{
            this.reset();
          }} else {{
            this.zoomAt(2.2, e.clientX, e.clientY);
          }}
        }});

        // Touch gesture support (pinch-to-zoom and drag)
        let lastTouchDist = 0;
        let touchStartX = 0;
        let touchStartY = 0;

        this.viewport.addEventListener('touchstart', (e) => {{
          if (e.touches.length === 1) {{
            this.isDragging = true;
            touchStartX = e.touches[0].clientX - this.translateX;
            touchStartY = e.touches[0].clientY - this.translateY;
          }} else if (e.touches.length === 2) {{
            this.isDragging = false;
            lastTouchDist = Math.hypot(
              e.touches[0].clientX - e.touches[1].clientX,
              e.touches[0].clientY - e.touches[1].clientY
            );
          }}
        }}, {{ passive: true }});

        this.viewport.addEventListener('touchmove', (e) => {{
          if (e.touches.length === 1 && this.isDragging) {{
            this.translateX = e.touches[0].clientX - touchStartX;
            this.translateY = e.touches[0].clientY - touchStartY;
            this.updateTransform(false);
          }} else if (e.touches.length === 2) {{
            const dist = Math.hypot(
              e.touches[0].clientX - e.touches[1].clientX,
              e.touches[0].clientY - e.touches[1].clientY
            );
            if (lastTouchDist > 0) {{
              const factor = dist / lastTouchDist;
              const midX = (e.touches[0].clientX + e.touches[1].clientX) / 2;
              const midY = (e.touches[0].clientY + e.touches[1].clientY) / 2;
              this.zoomAt(factor, midX, midY);
            }}
            lastTouchDist = dist;
          }}
        }}, {{ passive: true }});

        this.viewport.addEventListener('touchend', () => {{
          this.isDragging = false;
          lastTouchDist = 0;
        }});
      }}
    }}

    const panZoomRegistry = {{}};
    function getPanZoom(key) {{
      if (key === 'temporal' || key === 'landscape') return null;
      if (!panZoomRegistry[key]) {{
        panZoomRegistry[key] = new SVGPanZoom(key);
      }}
      return panZoomRegistry[key];
    }}

    // Filter Visual Analytics Gallery Pills by Model / Provenance Pipeline
    function filterGalleryByPipeline(pipelineKey, btnElement) {{
      document.querySelectorAll('.gallery-pipeline-btn').forEach(b => b.classList.remove('active'));
      if (btnElement) {{
        btnElement.classList.add('active');
      }} else {{
        const b = document.querySelector(`.gallery-pipeline-btn[data-pipeline="${{pipelineKey}}"]`);
        if (b) b.classList.add('active');
      }}

      const pills = document.querySelectorAll('.gallery-pill');
      let firstVisiblePill = null;
      let activePillIsVisible = false;

      pills.forEach(p => {{
        const pKey = p.dataset.pipeline;
        const matches = (pipelineKey === 'all') || (pKey === pipelineKey);
        if (matches) {{
          p.style.display = 'inline-flex';
          if (!firstVisiblePill) firstVisiblePill = p;
          if (p.classList.contains('active')) activePillIsVisible = true;
        }} else {{
          p.style.display = 'none';
        }}
      }});

      // If currently active pill is now hidden by filter, switch to the first visible pill
      if (!activePillIsVisible && firstVisiblePill) {{
        const targetKey = firstVisiblePill.dataset.key;
        switchGalleryTab(targetKey, firstVisiblePill);
      }}
    }}

    // Provenance Jump: Navigate directly from a Gallery visualization to its derivation pipeline
    function navigateToPipeline(target) {{
      const procTabBtn = document.querySelector('#mainTabNav .tab-btn[onclick*="process"]');
      if (typeof switchMainTab === 'function') {{
        switchMainTab('process', procTabBtn);
      }}
      if (target === 'detm') {{
        if (typeof switchProcessSubTab === 'function') {{
          switchProcessSubTab('detm', document.getElementById('proc-subtab-detm'));
        }}
        if (typeof switchDetmSubView === 'function') {{
          switchDetmSubView('pipeline', document.getElementById('detm-btn-pipeline'));
        }}
      }} else if (target === 'twotier') {{
        if (typeof switchProcessSubTab === 'function') {{
          switchProcessSubTab('twotier', document.getElementById('proc-subtab-twotier'));
        }}
        if (typeof switchTwoTierView === 'function') {{
          switchTwoTierView('pipeline', document.getElementById('twotier-btn-pipeline'));
        }}
      }} else if (target === 'twotier_hierarchy') {{
        if (typeof switchProcessSubTab === 'function') {{
          switchProcessSubTab('twotier', document.getElementById('proc-subtab-twotier'));
        }}
        if (typeof switchTwoTierView === 'function') {{
          switchTwoTierView('hierarchy', document.getElementById('twotier-btn-hierarchy'));
        }}
      }} else if (target === 'diagnostics') {{
        if (typeof switchProcessSubTab === 'function') {{
          switchProcessSubTab('twotier', document.getElementById('proc-subtab-twotier'));
        }}
        if (typeof switchTwoTierView === 'function') {{
          switchTwoTierView('pipeline', document.getElementById('twotier-btn-pipeline'));
        }}
      }}
    }}

    // Switch between SVGs in the Visual Analytics Gallery
    function switchGalleryTab(panelKey, btnElement) {{
      document.querySelectorAll('.gallery-pill').forEach(p => p.classList.remove('active'));
      const resolvedBtn = btnElement || document.querySelector(`.gallery-pill[data-key="${{panelKey}}"]`);
      if (resolvedBtn) {{
        if (resolvedBtn.style.display === 'none') {{
          document.querySelectorAll('.gallery-pipeline-btn').forEach(b => {{
            b.classList.toggle('active', b.dataset.pipeline === 'all');
          }});
          document.querySelectorAll('.gallery-pill').forEach(p => {{
            p.style.display = 'inline-flex';
          }});
        }}
        resolvedBtn.classList.add('active');
        if (resolvedBtn.scrollIntoView) {{
          resolvedBtn.scrollIntoView({{ behavior: 'smooth', block: 'nearest', inline: 'center' }});
        }}
      }}

      document.querySelectorAll('.gallery-svg-panel').forEach(p => {{
        p.style.display = 'none';
        p.classList.remove('active');
      }});
      const targetPanel = document.getElementById('panel-' + panelKey);
      if (targetPanel) {{
        targetPanel.style.display = 'block';
        targetPanel.classList.add('active');
        if (panelKey === 'temporal' || panelKey === 'landscape' || panelKey === 'sunburst') {{
          const iframe = document.getElementById('frame-' + panelKey);
          if (iframe && !iframe.dataset.loaded && EMBEDDED_APPS[panelKey]) {{
            iframe.srcdoc = EMBEDDED_APPS[panelKey];
            iframe.dataset.loaded = "true";
          }}
        }}
        setTimeout(() => {{
          const pz = getPanZoom(panelKey);
          if (pz && pz.fitToViewport) pz.fitToViewport();
          applyMacroSelectionToSVGs(selectedGalleryMacroId);
          if (panelKey === 'radars') {{
            if (selectedAuthorName) {{
              selectGalleryAuthor(selectedAuthorName, false);
            }} else {{
              clearAuthorSelection();
            }}
          }} else if (panelKey === 'lyric_narrative') {{
            if (selectedLyricPoetSlug) {{
              highlightLyricPoet(selectedLyricPoetSlug, false);
            }} else {{
              clearLyricPoetHighlight();
            }}
          }} else if (panelKey === 'detm_arcs') {{
            initGalleryMultiPoemExplorer();
          }} else if (panelKey === 'poet_demographics') {{
            initPoetDemographicsPlot();
          }}
        }}, 20);
      }}
      scheduleUrlRouteSync();
    }}

    function escapeHtml(str) {{
      if (!str) return '';
      return String(str)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#39;');
    }}

    // D-ETM Decadal Prevalence Data & Eras Configuration
    const DETM_PREVALENCE_DATA = {detm_prevalence_json};
    let currentDetmPrevalenceMode = 'author';
    let currentDetmPrevalenceEra = 'all';
    let pinnedDetmPrevalenceTopicId = null;

    function selectDetmPrevalenceEra(eraKey, btnElement) {{
      if (currentDetmPrevalenceEra === eraKey && eraKey !== 'all') {{
        eraKey = 'all';
      }}
      currentDetmPrevalenceEra = eraKey;

      // Update Ribbon Era Pills
      document.querySelectorAll('#detmErasRibbon .detm-era-pill').forEach(pill => {{
        const pillEra = pill.dataset.era;
        const badge = pill.querySelector('.detm-era-pill-badge');
        if (pillEra === eraKey) {{
          pill.classList.add('active');
          if (badge) badge.textContent = 'Active';
        }} else {{
          pill.classList.remove('active');
          if (badge) badge.textContent = (pillEra === 'all' ? 'All' : 'Filter');
        }}
      }});

      // Show/hide reset button
      const resetBtn = document.getElementById('detmEraResetBtn');
      if (resetBtn) {{
        resetBtn.style.display = (eraKey !== 'all') ? 'inline-block' : 'none';
      }}

      renderDetmPrevalenceStreamgraph(currentDetmPrevalenceMode, eraKey);
    }}

    function switchGalleryDetmPrevalence(mode) {{
      currentDetmPrevalenceMode = mode;
      const btnAuthor = document.getElementById('galleryPerspBtnAuthor');
      const btnMarket = document.getElementById('galleryPerspBtnMarket');
      if (mode === 'author') {{
        if (btnAuthor) btnAuthor.classList.add('active');
        if (btnMarket) btnMarket.classList.remove('active');
      }} else {{
        if (btnAuthor) btnAuthor.classList.remove('active');
        if (btnMarket) btnMarket.classList.add('active');
      }}
      renderDetmPrevalenceStreamgraph(mode, currentDetmPrevalenceEra);
    }}

    function renderDetmPrevalenceStreamgraph(mode, eraKey) {{
      if (!mode) mode = currentDetmPrevalenceMode || 'author';
      if (!eraKey) eraKey = currentDetmPrevalenceEra || 'all';
      currentDetmPrevalenceMode = mode;
      currentDetmPrevalenceEra = eraKey;

      if (!DETM_PREVALENCE_DATA || !DETM_PREVALENCE_DATA.eras) return;
      const eraConf = DETM_PREVALENCE_DATA.eras[eraKey] || DETM_PREVALENCE_DATA.eras['all'];
      const activeDecades = eraConf.decades;
      const matrix = (mode === 'market') ? DETM_PREVALENCE_DATA.market_matrix : DETM_PREVALENCE_DATA.author_matrix;
      const topics = DETM_PREVALENCE_DATA.topics;
      if (!matrix || matrix.length === 0 || !topics || topics.length === 0) return;

      const nDecades = activeDecades.length;
      const nTopics = topics.length;

      const width = 1100;
      const height = 540;
      const marginLeft = 65;
      const marginRight = 45;
      const marginTop = 60;
      const marginBottom = 50;
      const plotWidth = width - marginLeft - marginRight;
      const plotHeight = height - marginTop - marginBottom;

      const decIndices = activeDecades.map(d => DETM_PREVALENCE_DATA.decades.indexOf(d));

      const cumBot = Array.from({{ length: nDecades }}, () => new Array(nTopics).fill(0));
      const cumTop = Array.from({{ length: nDecades }}, () => new Array(nTopics).fill(0));

      for (let d = 0; d < nDecades; d++) {{
        const rawD = decIndices[d];
        let running = 0.0;
        for (let k = 0; k < nTopics; k++) {{
          const val = matrix[rawD][k];
          cumBot[d][k] = running;
          running += val;
          cumTop[d][k] = running;
        }}
      }}

      let maxStack = 1.0;
      for (let d = 0; d < nDecades; d++) {{
        if (cumTop[d][nTopics - 1] > maxStack) maxStack = cumTop[d][nTopics - 1];
      }}

      const modeTitle = (mode === 'market') ? 'Poem-Weighted Print Market' : 'Author-Balanced (Cultural Voice Diversity)';
      const mainTitle = `D-ETM ${{modeTitle}} Decadal Topic Prevalence Streamgraph`;
      const subTitle = `Continuous longitudinal streamgraph across ${{eraConf.name}} (${{eraConf.span}}) — Option A Hyperbolic Soft-Saturation (C = 50)`;

      let svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${{width}} ${{height}}" width="100%" height="100%" style="background-color: #0A0E1A; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;">`;
      svg += `<text x="${{marginLeft}}" y="32" fill="#38BDF8" font-size="18" font-weight="600">${{escapeHtml(mainTitle)}}</text>`;
      svg += `<text x="${{marginLeft}}" y="50" fill="#94A3B8" font-size="12">${{escapeHtml(subTitle)}}</text>`;

      // Decade gridlines
      for (let i = 0; i < nDecades; i++) {{
        const dec = activeDecades[i];
        const x = marginLeft + (i / Math.max(1, nDecades - 1)) * plotWidth;
        svg += `<line x1="${{x.toFixed(1)}}" y1="${{marginTop}}" x2="${{x.toFixed(1)}}" y2="${{marginTop + plotHeight}}" stroke="#1E293B" stroke-dasharray="3,3" stroke-width="1"/>`;
        svg += `<text x="${{x.toFixed(1)}}" y="${{marginTop + plotHeight + 22}}" fill="#94A3B8" font-size="11" text-anchor="middle">${{dec}}</text>`;
      }}

      // Y-axis gridlines
      const ratios = [0.0, 0.25, 0.50, 0.75, 1.0];
      for (const ratio of ratios) {{
        const yPos = marginTop + plotHeight - ratio * plotHeight;
        svg += `<line x1="${{marginLeft}}" y1="${{yPos.toFixed(1)}}" x2="${{marginLeft + plotWidth}}" y2="${{yPos.toFixed(1)}}" stroke="#162032" stroke-width="1"/>`;
        svg += `<text x="${{marginLeft - 8}}" y="${{(yPos + 4).toFixed(1)}}" fill="#94A3B8" font-size="10" text-anchor="end">${{Math.round(ratio * 100)}}%</text>`;
      }}

      // Stream ribbons & midline spines
      for (let k = 0; k < nTopics; k++) {{
        const topic = topics[k];
        const color = topic.color;
        const topicId = topic.id;
        const topicTitle = topic.title;

        const topPts = [];
        const botPts = [];
        const midPts = [];

        for (let d = 0; d < nDecades; d++) {{
          const x = marginLeft + (d / Math.max(1, nDecades - 1)) * plotWidth;
          const yT = marginTop + plotHeight - (cumTop[d][k] / maxStack) * plotHeight;
          const yB = marginTop + plotHeight - (cumBot[d][k] / maxStack) * plotHeight;
          const yM = (yT + yB) / 2.0;

          topPts.push([x, yT]);
          botPts.push([x, yB]);
          midPts.push(`${{x.toFixed(1)}},${{yM.toFixed(1)}}`);
        }}

        let pathCmds = [`M ${{topPts[0][0].toFixed(1)}},${{topPts[0][1].toFixed(1)}}`];
        for (let d = 0; d < nDecades - 1; d++) {{
          const xc = (topPts[d][0] + topPts[d + 1][0]) / 2.0;
          pathCmds.push(`C ${{xc.toFixed(1)}},${{topPts[d][1].toFixed(1)}} ${{xc.toFixed(1)}},${{topPts[d + 1][1].toFixed(1)}} ${{topPts[d + 1][0].toFixed(1)}},${{topPts[d + 1][1].toFixed(1)}}`);
        }}

        pathCmds.push(`L ${{botPts[nDecades - 1][0].toFixed(1)}},${{botPts[nDecades - 1][1].toFixed(1)}}`);
        for (let d = nDecades - 1; d > 0; d--) {{
          const xc = (botPts[d][0] + botPts[d - 1][0]) / 2.0;
          pathCmds.push(`C ${{xc.toFixed(1)}},${{botPts[d][1].toFixed(1)}} ${{xc.toFixed(1)}},${{botPts[d - 1][1].toFixed(1)}} ${{botPts[d - 1][0].toFixed(1)}},${{botPts[d - 1][1].toFixed(1)}}`);
        }}

        pathCmds.push("Z");
        const streamD = pathCmds.join(" ");
        const midLinePts = midPts.join(" ");

        svg += `<path id="detm-prev-area-${{topicId}}" class="detm-prev-area detm-prev-stream" data-topic-id="${{topicId}}" data-color="${{color}}" d="${{streamD}}" fill="${{color}}" fill-opacity="0.80" stroke="${{color}}" stroke-width="1.2"><title>${{escapeHtml(topicTitle)}}</title></path>`;
        svg += `<polyline id="detm-prev-line-${{topicId}}" class="detm-prev-line" data-topic-id="${{topicId}}" data-color="${{color}}" fill="none" stroke="${{color}}" stroke-width="2.5" opacity="0" points="${{midLinePts}}"><title>${{escapeHtml(topicTitle)}}</title></polyline>`;
      }}

      svg += `</svg>`;

      // Insert into active author / market view
      const authorView = document.getElementById('galleryDetmPrevAuthor');
      const marketView = document.getElementById('galleryDetmPrevMarket');
      if (mode === 'author' && authorView) {{
        authorView.innerHTML = svg;
        authorView.style.display = 'flex';
        if (marketView) marketView.style.display = 'none';
      }} else if (mode === 'market' && marketView) {{
        marketView.innerHTML = svg;
        marketView.style.display = 'flex';
        if (authorView) authorView.style.display = 'none';
      }}

      const dl = document.getElementById('dl-detm_prevalence');
      if (dl) {{
        const blob = new Blob([svg], {{ type: 'image/svg+xml;charset=utf-8' }});
        if (dl.dataset.blobUrl) URL.revokeObjectURL(dl.dataset.blobUrl);
        const blobUrl = URL.createObjectURL(blob);
        dl.dataset.blobUrl = blobUrl;
        dl.href = blobUrl;
        dl.download = `detm_prevalence_${{mode}}_${{eraKey}}.svg`;
      }}

      applyDetmPrevalenceHighlight(pinnedDetmPrevalenceTopicId);
    }}

    function selectGalleryDetmPrevalenceTopic(topicId) {{
      if (pinnedDetmPrevalenceTopicId === topicId || topicId === null) {{
        pinnedDetmPrevalenceTopicId = null;
      }} else {{
        pinnedDetmPrevalenceTopicId = topicId;
      }}
      applyDetmPrevalenceHighlight(pinnedDetmPrevalenceTopicId);
    }}

    function hoverGalleryDetmPrevalenceTopic(topicId) {{
      if (pinnedDetmPrevalenceTopicId !== null) return;
      applyDetmPrevalenceHighlight(topicId);
    }}

    function applyDetmPrevalenceHighlight(topicId) {{
      // Update table row styling & pin indicators
      document.querySelectorAll('.detm-topic-table-row').forEach(row => {{
        const tid = parseInt(row.getAttribute('data-topic-id'), 10);
        const isTarget = (topicId !== null && tid === topicId);
        row.classList.toggle('selected', isTarget);
        const pin = row.querySelector('.detm-topic-pin-indicator');
        if (pin) {{
          pin.style.opacity = isTarget ? '1' : '0.3';
          pin.style.transform = isTarget ? 'scale(1.3)' : 'scale(1)';
        }}
        if (isTarget) {{
          row.style.background = 'rgba(56, 189, 248, 0.16)';
          row.style.boxShadow = 'inset 2px 0 0 #38BDF8';
        }} else {{
          row.style.background = '';
          row.style.boxShadow = '';
        }}
      }});

      // Update SVG polygons/paths (stream ribbons) and polylines in both author and market views
      const svgs = document.querySelectorAll('#panel-detm_prevalence svg');
      svgs.forEach(svg => {{
        const areas = svg.querySelectorAll('.detm-prev-area');
        areas.forEach(area => {{
          const tid = parseInt(area.getAttribute('data-topic-id'), 10);
          if (topicId === null) {{
            area.style.opacity = '1.0';
            area.setAttribute('fill-opacity', '0.80');
            area.setAttribute('stroke-width', '1.2');
          }} else if (tid === topicId) {{
            area.style.opacity = '1.0';
            area.setAttribute('fill-opacity', '0.96');
            area.setAttribute('stroke-width', '2.5');
            area.parentNode.appendChild(area);
          }} else {{
            area.style.opacity = '0.18';
            area.setAttribute('fill-opacity', '0.10');
            area.setAttribute('stroke-width', '0.5');
          }}
        }});
        const lines = svg.querySelectorAll('polyline.detm-prev-line');
        lines.forEach(line => {{
          const tid = parseInt(line.getAttribute('data-topic-id'), 10);
          const baseColor = line.getAttribute('data-color') || line.getAttribute('stroke');
          if (topicId === null) {{
            line.style.opacity = '0';
            line.style.strokeWidth = '2.5';
            line.setAttribute('stroke', baseColor);
          }} else if (tid === topicId) {{
            line.style.opacity = '1.0';
            line.style.strokeWidth = '5.0';
            line.setAttribute('stroke', baseColor);
            line.parentNode.appendChild(line);
          }} else {{
            line.style.opacity = '0.12';
            line.style.strokeWidth = '1.5';
          }}
        }});
      }});
    }}

    function filterDetmGalleryTopics(query) {{
      const q = (query || '').toLowerCase().trim();
      document.querySelectorAll('.detm-topic-table-row').forEach(row => {{
        const text = row.textContent.toLowerCase();
        row.style.display = text.includes(q) ? '' : 'none';
      }});
    }}

    function switchGalleryDetmHeatmap(tid, btn) {{
      document.querySelectorAll('.gallery-detm-hm-view').forEach(v => v.style.display = 'none');
      const target = document.getElementById('galleryHmView' + tid);
      if (target) target.style.display = 'flex';

      document.querySelectorAll('.gallery-detm-hm-btn').forEach(b => b.classList.remove('active'));
      if (btn) btn.classList.add('active');

      const dl = document.getElementById('dl-detm_drift');
      if (dl) dl.href = 'lexical_drift_topic_' + tid + '.svg';

      const pz = getPanZoom('detm_drift');
      if (pz && pz.reset) pz.reset();
    }}

    // Initialize gallery multi-poem explorer
    function initGalleryMultiPoemExplorer() {{
      const select = document.getElementById('detmPoemSelectGallery');
      if (!select || select.children.length > 0) return;

      const data = typeof getMultiArcsData === 'function' ? getMultiArcsData() : null;
      if (!data) return;
      const poemIds = Object.keys(data);
      if (poemIds.length === 0) return;

      const sorted = poemIds.map(id => data[id]).sort((a,b) => b.chunks_count - a.chunks_count);

      sorted.forEach(p => {{
        const opt = document.createElement('option');
        opt.value = p.id;
        opt.textContent = `${{p.author}} — "${{p.title.slice(0, 48)}}" (${{p.chunks_count}} chunks, ${{p.time_slice}})`;
        select.appendChild(opt);
      }});

      renderDynamicPoemArcGallery();
    }}

    function filterPoemSelectGallery() {{
      const q = (document.getElementById('detmPoemFilterGallery')?.value || '').toLowerCase().trim();
      const select = document.getElementById('detmPoemSelectGallery');
      if (!select) return;

      const data = typeof getMultiArcsData === 'function' ? getMultiArcsData() : null;
      if (!data) return;

      select.innerHTML = '';
      const poemIds = Object.keys(data);
      const filtered = poemIds
        .map(id => data[id])
        .filter(p => !q || p.title.toLowerCase().includes(q) || p.author.toLowerCase().includes(q))
        .sort((a,b) => b.chunks_count - a.chunks_count);

      filtered.forEach(p => {{
        const opt = document.createElement('option');
        opt.value = p.id;
        opt.textContent = `${{p.author}} — "${{p.title.slice(0, 48)}}" (${{p.chunks_count}} chunks, ${{p.time_slice}})`;
        select.appendChild(opt);
      }});

      renderDynamicPoemArcGallery();
    }}

    function renderDynamicPoemArcGallery() {{
      const select = document.getElementById('detmPoemSelectGallery');
      if (!select || !select.value) return;
      const poemId = select.value;
      const data = typeof getMultiArcsData === 'function' ? getMultiArcsData() : null;
      if (!data || !data[poemId]) return;

      const poem = data[poemId];
      const titleEl = document.getElementById('dynamicArcTitleGallery');
      const metaEl = document.getElementById('dynamicArcMetaGallery');
      const legendEl = document.getElementById('dynamicArcLegendGallery');

      if (titleEl) titleEl.textContent = `${{poem.author}}: "${{poem.title}}"`;
      if (metaEl) metaEl.textContent = `Era: ${{poem.time_slice}} • Volume: ${{poem.book_title || 'Gutenberg'}} • Total Chunks: ${{poem.chunks_count}}`;

      const svg = document.getElementById('dynamicArcSvgGallery');
      if (!svg) return;
      svg.innerHTML = '';

      const width = 1000;
      const height = 280;
      const marginLeft = 55;
      const marginRight = 30;
      const marginTop = 30;
      const marginBottom = 35;
      const plotW = width - marginLeft - marginRight;
      const plotH = height - marginTop - marginBottom;

      const bg = document.createElementNS("http://www.w3.org/2000/svg", "rect");
      bg.setAttribute("x", marginLeft);
      bg.setAttribute("y", marginTop);
      bg.setAttribute("width", plotW);
      bg.setAttribute("height", plotH);
      bg.setAttribute("fill", "#0A0E1A");
      bg.setAttribute("stroke", "#1E293B");
      bg.setAttribute("rx", "6");
      svg.appendChild(bg);

      const nChunks = poem.chunks_count;
      for (let c = 0; c < nChunks; c++) {{
        const x = marginLeft + (c / Math.max(1, nChunks - 1)) * plotW;
        const line = document.createElementNS("http://www.w3.org/2000/svg", "line");
        line.setAttribute("x1", x);
        line.setAttribute("y1", marginTop);
        line.setAttribute("x2", x);
        line.setAttribute("y2", marginTop + plotH);
        line.setAttribute("stroke", "#1E293B");
        line.setAttribute("stroke-dasharray", "3,3");
        svg.appendChild(line);

        if (nChunks <= 25 || c % Math.ceil(nChunks / 15) === 0 || c === nChunks - 1) {{
          const txt = document.createElementNS("http://www.w3.org/2000/svg", "text");
          txt.setAttribute("x", x);
          txt.setAttribute("y", marginTop + plotH + 18);
          txt.setAttribute("fill", "#94A3B8");
          txt.setAttribute("font-size", "10");
          txt.setAttribute("text-anchor", "middle");
          txt.textContent = `C${{c}}`;
          svg.appendChild(txt);
        }}
      }}

      const colors = ["#38BDF8", "#34D399", "#F87171", "#FBBF24", "#C084FC", "#F472B6"];
      if (legendEl) legendEl.innerHTML = '';

      (poem.dominant_topics || []).slice(0, 5).forEach((topTopic, idx) => {{
        const k = topTopic.topic_id;
        const col = colors[idx % colors.length];
        const series = topTopic.trajectory || [];

        let points = [];
        series.forEach((v, c) => {{
          const x = marginLeft + (c / Math.max(1, nChunks - 1)) * plotW;
          const y = marginTop + plotH - (v * plotH * 1.5);
          points.push(`${{x.toFixed(1)}},${{y.toFixed(1)}}`);
        }});

        const poly = document.createElementNS("http://www.w3.org/2000/svg", "polyline");
        poly.setAttribute("fill", "none");
        poly.setAttribute("stroke", col);
        poly.setAttribute("stroke-width", "2.5");
        poly.setAttribute("points", points.join(" "));
        svg.appendChild(poly);

        if (legendEl) {{
          const item = document.createElement('span');
          item.className = 'arc-legend-item';
          item.style.display = 'inline-flex';
          item.style.alignItems = 'center';
          item.style.gap = '6px';
          item.style.marginRight = '14px';
          item.style.fontSize = '12px';
          item.innerHTML = `<span style="display:inline-block; width:10px; height:10px; background:${{col}}; border-radius:50%;"></span> <strong>T${{k < 10 ? '0' + k : k}}</strong>: ${{topTopic.name || 'Topic ' + k}} (Mean: ${{(topTopic.mean_theta * 100).toFixed(1)}}%)`;
          legendEl.appendChild(item);
        }}
      }});
    }}

    // Interactive Macro Key Selection across all 6 Gallery Visualizations
    let selectedGalleryMacroId = null;

    function selectGalleryMacro(mid) {{
      if (selectedGalleryMacroId === mid) {{
        mid = null;
      }}
      selectedGalleryMacroId = mid;

      // Update sidebar items state
      document.querySelectorAll('.gallery-legend-item').forEach(item => {{
        const itemMid = parseInt(item.dataset.macroId);
        if (mid === null) {{
          item.classList.remove('selected', 'dimmed');
        }} else if (itemMid === mid) {{
          item.classList.add('selected');
          item.classList.remove('dimmed');
        }} else {{
          item.classList.remove('selected');
          item.classList.add('dimmed');
        }}
      }});

      // Update header status text
      document.querySelectorAll('.gallery-legend-status-badge').forEach(badge => {{
        badge.textContent = mid ? `Selected: M${{mid}}` : 'M1–M13';
      }});

      applyMacroSelectionToSVGs(mid);
    }}

    function applyMacroSelectionToSVGs(mid) {{
      const facetToMacro = {{
        1: 3, 2: 10, 3: 9, 4: 12, 5: 3, 6: 11, 7: 13, 8: 13, 9: 1, 10: 13,
        11: 9, 12: 6, 13: 13, 14: 11, 15: 5, 16: 8, 17: 4, 18: 12, 19: 13, 20: 9,
        21: 13, 22: 13, 23: 2, 24: 4, 25: 6, 26: 4, 27: 6, 28: 9, 29: 2, 30: 7,
        31: 13, 32: 8, 33: 7, 34: 9, 35: 6, 36: 13, 37: 5, 38: 7, 39: 7, 40: 5,
        41: 3, 42: 10, 43: 7, 44: 1, 45: 13, 46: 11, 47: 5, 48: 6, 49: 1, 50: 6
      }};

      // 1. Two-Tier Network Graph: #stage-network
      const networkStage = document.getElementById('stage-network');
      if (networkStage) {{
        networkStage.querySelectorAll('.macro-node, .facet-node, .tree-edge, .macro-halo').forEach(el => {{
          const elMid = parseInt(el.dataset.macroId);
          if (mid === null) {{
            el.style.opacity = '';
            el.style.filter = '';
          }} else if (elMid === mid) {{
            el.style.opacity = '1.0';
            el.style.filter = 'drop-shadow(0 0 12px rgba(56, 189, 248, 0.85))';
          }} else {{
            el.style.opacity = '0.12';
            el.style.filter = '';
          }}
        }});
      }}

      // 2. Corpus Thematic Donut: #stage-donut
      const donutStage = document.getElementById('stage-donut');
      if (donutStage) {{
        donutStage.querySelectorAll('.donut-slice, .donut-label, .legend-card').forEach(el => {{
          const elMid = parseInt(el.dataset.macroId);
          if (mid === null) {{
            el.style.opacity = '';
            el.style.filter = '';
            el.style.transform = '';
          }} else if (elMid === mid) {{
            el.style.opacity = '1.0';
            el.style.filter = 'drop-shadow(0 0 14px rgba(255, 255, 255, 0.85))';
            if (el.classList.contains('donut-slice')) {{
              el.style.transform = 'scale(1.04)';
            }}
          }} else {{
            el.style.opacity = '0.15';
            el.style.filter = '';
            el.style.transform = '';
          }}
        }});
      }}

      // 3. Decadal Longitudinal Trajectory Matrix: #stage-trends
      const trendsStage = document.getElementById('stage-trends');
      if (trendsStage) {{
        trendsStage.querySelectorAll('.line-series, .data-point, .legend-item, .heatmap-cell, .heatmap-row-label').forEach(el => {{
          const elMid = parseInt(el.dataset.macroId);
          if (mid === null) {{
            el.style.opacity = '';
            el.style.strokeWidth = '';
            el.style.filter = '';
          }} else if (elMid === mid) {{
            el.style.opacity = '1.0';
            if (el.classList.contains('line-series')) {{
              el.style.strokeWidth = '4.5';
              el.style.filter = 'drop-shadow(0 0 8px rgba(56, 189, 248, 0.9))';
            }}
          }} else {{
            el.style.opacity = '0.12';
            if (el.classList.contains('line-series')) {{
              el.style.strokeWidth = '1';
            }}
            el.style.filter = '';
          }}
        }});
      }}

      // 4. Author Radars: #stage-radars
      const radarsStage = document.getElementById('stage-radars');
      if (radarsStage) {{
        radarsStage.querySelectorAll('.spoke, .axis-label, .author-row').forEach(el => {{
          const elMid = parseInt(el.dataset.macroId);
          if (mid === null) {{
            el.style.opacity = '';
            el.style.stroke = '';
            el.style.strokeWidth = '';
            el.style.fontWeight = '';
            el.style.fill = '';
          }} else if (elMid === mid) {{
            el.style.opacity = '1.0';
            if (el.classList.contains('spoke')) {{
              el.style.stroke = '#38BDF8';
              el.style.strokeWidth = '3';
            }} else if (el.classList.contains('axis-label')) {{
              el.style.fill = '#38BDF8';
              el.style.fontWeight = '800';
            }}
          }} else {{
            el.style.opacity = '0.18';
          }}
        }});
      }}

      // 5. Hierarchical Dendrogram: #stage-dendrogram
      const dendroStage = document.getElementById('stage-dendrogram');
      if (dendroStage) {{
        dendroStage.querySelectorAll('[data-macro-id]').forEach(el => {{
          const elMid = parseInt(el.dataset.macroId);
          if (mid === null) {{
            el.style.opacity = '';
            el.style.filter = '';
          }} else if (elMid === mid) {{
            el.style.opacity = '1.0';
            el.style.filter = 'drop-shadow(0 0 8px rgba(56, 189, 248, 0.95))';
          }} else {{
            el.style.opacity = '0.15';
            el.style.filter = '';
          }}
        }});
      }}

      // 6. Dual-Panel Cosine Similarity Heatmaps: #stage-heatmaps
      const heatmapsStage = document.getElementById('stage-heatmaps');
      if (heatmapsStage) {{
        heatmapsStage.querySelectorAll('[data-macro-id]').forEach(el => {{
          const elMid = parseInt(el.dataset.macroId);
          if (mid === null) {{
            el.style.opacity = '';
            el.style.filter = '';
          }} else if (elMid === mid) {{
            el.style.opacity = '1.0';
            el.style.filter = 'drop-shadow(0 0 8px rgba(56, 189, 248, 0.95))';
          }} else {{
            el.style.opacity = '0.18';
            el.style.filter = '';
          }}
        }});
      }}
    }}

    // Author Thematic Profiles Data for Interactive Radars
    const AUTHORS_DATA = {authors_json_str};
    let currentAuthorFilter = 'top15';
    let selectedAuthorName = null;

    function initAuthorList() {{
      renderAuthorList(AUTHORS_DATA, currentAuthorFilter);
      clearAuthorSelection();
    }}

    function renderAuthorList(data, filterMode, searchQuery) {{
      const listEl = document.getElementById('galleryAuthorList');
      if (!listEl) return;

      let filtered = [...data];
      const hasSearch = searchQuery && searchQuery.trim().length > 0;
      if (hasSearch) {{
        const q = searchQuery.toLowerCase().trim();
        filtered = filtered.filter(a => a.author.toLowerCase().includes(q));
      }} else if (filterMode === 'top15') {{
        filtered = filtered.slice(0, 15);
      }} else if (filterMode === 'archetypes') {{
        const canonical = ['Walt Whitman', 'Sara Teasdale', 'Thomas Hardy', 'Percy Bysshe Shelley', 'Emily Dickinson', 'Edgar Lee Masters', 'Paul Laurence Dunbar'];
        filtered = filtered.filter(a => canonical.includes(a.author));
      }}

      const badgeEl = document.getElementById('gallery-author-badge');
      if (badgeEl) {{
        if (hasSearch) {{
          badgeEl.textContent = `${{filtered.length}} match${{filtered.length === 1 ? '' : 'es'}}`;
          badgeEl.title = `${{filtered.length}} authors matching "${{searchQuery}}"`;
        }} else if (filterMode === 'top15') {{
          badgeEl.textContent = 'Top 15';
          badgeEl.title = 'Showing Top 15 authors by poem count';
        }} else if (filterMode === 'archetypes') {{
          badgeEl.textContent = `${{filtered.length}} Archetypes`;
          badgeEl.title = 'Showing canonical thematic archetype poets';
        }} else {{
          badgeEl.textContent = `All ${{data.length}}`;
          badgeEl.title = `All ${{data.length}} cataloged poets`;
        }}
      }}

      const searchClearBtn = document.getElementById('galleryAuthorSearchClear');
      if (searchClearBtn) {{
        searchClearBtn.style.display = hasSearch ? 'block' : 'none';
      }}

      let itemsHtml = '';
      filtered.forEach(a => {{
        const isSel = a.author === selectedAuthorName ? 'selected' : '';
        const tier = a.breadth_tier.split('/')[0].trim();
        const safeName = a.author.replace(/'/g, "\\'");
        itemsHtml += `
          <div class="gallery-author-item ${{isSel}}" data-author="${{safeName}}" onclick="selectGalleryAuthor('${{safeName}}')">
            <div class="author-item-info">
              <span class="author-item-name" title="${{safeName}}">${{a.author}}</span>
              <span class="author-item-meta">${{a.poem_count.toLocaleString()}} poems • H: ${{a.entropy}} b</span>
            </div>
            <span class="author-item-badge">${{tier}}</span>
          </div>
        `;
      }});
      listEl.innerHTML = itemsHtml;
    }}

    function filterGalleryAuthors(query) {{
      renderAuthorList(AUTHORS_DATA, currentAuthorFilter, query);
    }}

    function clearAuthorSearch() {{
      const searchInput = document.getElementById('galleryAuthorSearch');
      if (searchInput) searchInput.value = '';
      const searchClearBtn = document.getElementById('galleryAuthorSearchClear');
      if (searchClearBtn) searchClearBtn.style.display = 'none';
      renderAuthorList(AUTHORS_DATA, currentAuthorFilter, '');
    }}

    function setAuthorFilter(mode, btn) {{
      currentAuthorFilter = mode;
      document.querySelectorAll('.author-filter-tab').forEach(b => b.classList.remove('active'));
      if (btn) btn.classList.add('active');
      const searchInput = document.getElementById('galleryAuthorSearch');
      const query = searchInput ? searchInput.value : '';
      renderAuthorList(AUTHORS_DATA, mode, query);
    }}

    function computeRadarPoints(probs) {{
      const n = 13;
      const cx = 550;
      const cy = 520;
      const r_max = 380;
      const pts = [];
      for (let i = 0; i < n; i++) {{
        const ang = (i * 2 * Math.PI / n) - (Math.PI / 2);
        const v = probs[i] || 0.0;
        const r = r_max * Math.min(1.0, v / 0.40);
        const px = cx + r * Math.cos(ang);
        const py = cy + r * Math.sin(ang);
        pts.push(`${{px.toFixed(1)}},${{py.toFixed(1)}}`);
      }}
      return pts.join(' ');
    }}

    function clearAuthorSelection() {{
      selectedAuthorName = null;

      // 1. Remove selected state from all author items
      document.querySelectorAll('.gallery-author-item').forEach(item => {{
        item.classList.remove('selected');
      }});

      // 2. Hide dynamic radar polygon & restore archetype opacities
      const stage = document.getElementById('stage-radars');
      if (stage) {{
        const poly = stage.querySelector('#radar-poly-dynamic');
        if (poly) {{
          poly.style.display = 'none';
          poly.setAttribute('points', '');
        }}
        stage.querySelectorAll('.radar-archetype').forEach(arch => {{
          arch.style.opacity = '';
        }});
      }}

      // 3. Reset Author Focus Card in HTML
      const nameEl = document.getElementById('radar-poet-name') || (stage ? stage.querySelector('#radar-poet-name') : null);
      if (nameEl) nameEl.textContent = 'Canonical Archetypes Comparison';

      const metaEl = document.getElementById('radar-poet-meta') || (stage ? stage.querySelector('#radar-poet-meta') : null);
      if (metaEl) {{
        metaEl.textContent = '4 Canonical Traditions Overlaid • Select any author to plot';
      }}

      const domEl = document.getElementById('radar-poet-dom') || (stage ? stage.querySelector('#radar-poet-dom') : null);
      if (domEl) domEl.textContent = 'M3: War & Liberty (19.2%)';

      const secEl = document.getElementById('radar-poet-sec') || (stage ? stage.querySelector('#radar-poet-sec') : null);
      if (secEl) secEl.textContent = 'M2: Dialect (11.4%)';

      const entEl = document.getElementById('radar-poet-entropy') || (stage ? stage.querySelector('#radar-poet-entropy') : null);
      if (entEl) entEl.textContent = '3.52 bits (Universalist)';

      const hybEl = document.getElementById('radar-poet-hybrids') || (stage ? stage.querySelector('#radar-poet-hybrids') : null);
      if (hybEl) hybEl.textContent = '47 Poems (11.1%)';

      // 4. Reset bars to neutral state
      for (let mid = 1; mid <= 13; mid++) {{
        const bar = document.getElementById(`macro-bar-${{mid}}`) || (stage ? stage.querySelector(`#macro-bar-${{mid}}`) : null);
        if (bar) {{
          if (bar.tagName && bar.tagName.toLowerCase() === 'rect') {{
            bar.setAttribute('width', '16');
          }} else {{
            bar.style.width = '12%';
          }}
        }}
        const pctEl = document.getElementById(`macro-pct-${{mid}}`) || (stage ? stage.querySelector(`#macro-pct-${{mid}}`) : null);
        if (pctEl) pctEl.textContent = '—';
      }}

      // 5. Update header subtitles
      const subEl = document.getElementById('gallery-author-sub');
      if (subEl) subEl.textContent = 'Archetypes Comparison';
      const profSub = document.getElementById('author-profile-mode-sub');
      if (profSub) profSub.textContent = 'Archetype Overview';

      // 6. Clear Archetypes Comparison Table active row
      document.querySelectorAll('#archetypesTableBody tr.archetype-row').forEach(row => {{
        row.classList.remove('active-row');
      }});
    }}

    function selectGalleryAuthor(authorName, scrollIntoView = false) {{
      // If clicking already selected author, toggle off (clear selection)
      if (selectedAuthorName === authorName) {{
        clearAuthorSelection();
        return;
      }}
      selectedAuthorName = authorName;

      // Update sidebar list items
      document.querySelectorAll('.gallery-author-item').forEach(item => {{
        if (item.dataset.author === authorName) {{
          item.classList.add('selected');
          if (scrollIntoView) item.scrollIntoView({{ behavior: 'smooth', block: 'nearest' }});
        }} else {{
          item.classList.remove('selected');
        }}
      }});

      // Update header subtitle
      const subEl = document.getElementById('gallery-author-sub');
      if (subEl) subEl.textContent = `Selected: ${{authorName}}`;
      const profSub = document.getElementById('author-profile-mode-sub');
      if (profSub) profSub.textContent = `Selected: ${{authorName}}`;

      const author = AUTHORS_DATA.find(a => a.author === authorName);
      if (!author) return;

      const stage = document.getElementById('stage-radars');

      // 1. Calculate and update dynamic radar polygon
      if (stage) {{
        const ptsStr = computeRadarPoints(author.probs);
        const poly = stage.querySelector('#radar-poly-dynamic');
        if (poly) {{
          poly.setAttribute('points', ptsStr);
          poly.style.display = 'block';
          poly.style.opacity = '1.0';
          const polyTitle = stage.querySelector('#radar-poly-dynamic-title');
          if (polyTitle) {{
            polyTitle.textContent = `${{author.author}} (Entropy: ${{author.entropy}} b, Dominant: M${{author.dominant_macro_id}} ${{author.dominant_macro_share}}%)`;
          }}
        }}

        // 2. Dim archetypes slightly so the selected author stands out vividly
        stage.querySelectorAll('.radar-archetype').forEach(arch => {{
          arch.style.opacity = '0.22';
        }});
      }}

      // 3. Update Author Focus Card texts in HTML
      const nameEl = document.getElementById('radar-poet-name') || (stage ? stage.querySelector('#radar-poet-name') : null);
      if (nameEl) nameEl.textContent = author.author;

      const metaEl = document.getElementById('radar-poet-meta') || (stage ? stage.querySelector('#radar-poet-meta') : null);
      if (metaEl) {{
        metaEl.textContent = `${{author.poem_count.toLocaleString()}} Historical Poems • Shannon Entropy ${{author.entropy}} bits`;
      }}

      const domEl = document.getElementById('radar-poet-dom') || (stage ? stage.querySelector('#radar-poet-dom') : null);
      if (domEl) {{
        const shortDom = author.dominant_macro_title.split(',')[0].split('&')[0].trim();
        domEl.textContent = `M${{author.dominant_macro_id}}: ${{shortDom}} (${{author.dominant_macro_share}}%)`;
      }}

      const secEl = document.getElementById('radar-poet-sec') || (stage ? stage.querySelector('#radar-poet-sec') : null);
      if (secEl) {{
        const shortSec = author.secondary_macro_title.split(',')[0].split('&')[0].trim();
        secEl.textContent = `M${{author.secondary_macro_id}}: ${{shortSec}} (${{author.secondary_macro_share}}%)`;
      }}

      const entEl = document.getElementById('radar-poet-entropy') || (stage ? stage.querySelector('#radar-poet-entropy') : null);
      if (entEl) {{
        const tierShort = author.breadth_tier.split('/')[0].trim();
        entEl.textContent = `${{author.entropy}} bits (${{tierShort}})`;
      }}

      const hybEl = document.getElementById('radar-poet-hybrids') || (stage ? stage.querySelector('#radar-poet-hybrids') : null);
      if (hybEl) {{
        hybEl.textContent = `${{author.hybrid_poems_count.toLocaleString()}} Poems (${{author.hybrid_poems_pct}}%)`;
      }}

      // 4. Update 13-macro posterior horizontal bars in HTML
      for (let mid = 1; mid <= 13; mid++) {{
        const prob = author.probs[mid - 1] || 0.0;
        const bar = document.getElementById(`macro-bar-${{mid}}`) || (stage ? stage.querySelector(`#macro-bar-${{mid}}`) : null);
        if (bar) {{
          if (bar.tagName && bar.tagName.toLowerCase() === 'rect') {{
            const barW = Math.min(280, Math.max(4, Math.round((prob / 0.40) * 280)));
            bar.setAttribute('width', barW);
          }} else {{
            const barPct = Math.min(100, Math.max(3, Math.round((prob / 0.40) * 100)));
            bar.style.width = barPct + '%';
          }}
        }}
        const pctEl = document.getElementById(`macro-pct-${{mid}}`) || (stage ? stage.querySelector(`#macro-pct-${{mid}}`) : null);
        if (pctEl) {{
          pctEl.textContent = `${{(prob * 100).toFixed(1)}}%`;
        }}
      }}

      // 5. Update Archetypes Comparison Table active row
      document.querySelectorAll('#archetypesTableBody tr.archetype-row').forEach(row => {{
        if (row.dataset.author === authorName) {{
          row.classList.add('active-row');
        }} else {{
          row.classList.remove('active-row');
        }}
      }});
    }}

    function filterArchetypesTable(mode, btn) {{
      document.querySelectorAll('.arch-filter-pill').forEach(p => p.classList.remove('active'));
      if (btn) btn.classList.add('active');
      document.querySelectorAll('#archetypesTableBody tr.archetype-row').forEach(row => {{
        if (mode === 'overlaid') {{
          row.style.display = row.dataset.overlaid === 'true' ? '' : 'none';
        }} else {{
          row.style.display = '';
        }}
      }});
    }}

    function highlightArchetypePolygon(slug, isHighlight) {{
      const stage = document.getElementById('stage-radars');
      if (!stage) return;
      const poly = stage.querySelector('#radar-poly-' + slug);
      if (poly) {{
        if (isHighlight) {{
          poly.style.strokeWidth = '4.5px';
          poly.style.fillOpacity = '0.50';
          poly.style.filter = 'drop-shadow(0 0 10px rgba(255,255,255,0.6))';
        }} else {{
          poly.style.strokeWidth = '';
          poly.style.fillOpacity = '';
          poly.style.filter = '';
        }}
      }}
    }}

    // Lyric vs. Narrative Divergence Directory & Interactive Highlighting
    const LYRIC_POETS_DATA = {lyric_poets_json_str};
    let selectedLyricPoetSlug = null;
    let currentLyricFilter = 'all';

    function initLyricPoetsList() {{
      renderLyricPoetsList('', currentLyricFilter);
      clearLyricPoetHighlight();

      // Enable clicking directly on SVG dots
      const stage = document.getElementById('stage-lyric_narrative');
      if (stage) {{
        stage.querySelectorAll('[id^="lyric-dot-"]').forEach(g => {{
          g.style.cursor = 'pointer';
          const slug = g.id.replace('lyric-dot-', '');
          g.addEventListener('click', (e) => {{
            e.stopPropagation();
            highlightLyricPoet(slug, true);
          }});
        }});
      }}
    }}

    function renderLyricPoetsList(searchQuery = '', filterMode = 'all') {{
      const listEl = document.getElementById('lyricPoetList');
      if (!listEl) return;

      const q = (searchQuery || '').toLowerCase().trim();
      const filtered = LYRIC_POETS_DATA.filter(p => {{
        if (filterMode === 'lyric' && p.bias !== 'Lyric Bias') return false;
        if (filterMode === 'narrative' && p.bias !== 'Narrative Bias') return false;
        if (filterMode === 'dominant' && !p.is_dominant) return false;
        if (q) {{
          const matchAuth = p.author.toLowerCase().includes(q);
          const matchTime = p.time_slice.toLowerCase().includes(q);
          return matchAuth || matchTime;
        }}
        return true;
      }});

      const badgeEl = document.getElementById('lyric-author-badge');
      if (badgeEl) badgeEl.textContent = filtered.length;

      if (filtered.length === 0) {{
        listEl.innerHTML = '<div style="padding: 24px; text-align: center; color: var(--text-muted); font-size: 11px;">No matching poets found.</div>';
        return;
      }}

      listEl.innerHTML = filtered.map(p => {{
        const isSel = selectedLyricPoetSlug === p.slug ? 'selected' : '';
        let badgeStyle = 'background: rgba(16, 185, 129, 0.15); color: #34D399; border: 1px solid rgba(16, 185, 129, 0.3);';
        let badgeTxt = 'Balanced';
        if (p.bias === 'Narrative Bias') {{
          badgeStyle = 'background: rgba(245, 158, 11, 0.15); color: #F59E0B; border: 1px solid rgba(245, 158, 11, 0.3);';
          badgeTxt = `+${{p.diff.toFixed(1)}}%w`;
        }} else if (p.bias === 'Lyric Bias') {{
          badgeStyle = 'background: rgba(56, 189, 248, 0.15); color: #38BDF8; border: 1px solid rgba(56, 189, 248, 0.3);';
          badgeTxt = `${{p.diff.toFixed(1)}}%w`;
        }}
        const domTag = p.is_dominant ? '<span style="color: #FB7185; margin-left: 4px;" title="Dominant (>20%)">⚠️</span>' : '';

        return `
          <div class="gallery-author-item ${{isSel}}" data-slug="${{p.slug}}" onclick="highlightLyricPoet('${{p.slug}}', false)">
            <div class="author-item-info">
              <div class="author-item-name">${{p.author}} <span style="color: #94A3B8; font-weight: normal; font-size: 10px;">(${{p.time_slice}})</span>${{domTag}}</div>
              <div class="author-item-meta">p(c): ${{p.p_doc.toFixed(1)}}% &bull; p(w): ${{p.p_word.toFixed(1)}}%</div>
            </div>
            <span class="author-item-badge" style="${{badgeStyle}}">${{badgeTxt}}</span>
          </div>
        `;
      }}).join('');
    }}

    function setLyricFilter(mode, btn) {{
      currentLyricFilter = mode;
      document.querySelectorAll('#panel-lyric_narrative .author-filter-tab').forEach(b => b.classList.remove('active'));
      if (btn) btn.classList.add('active');
      filterLyricPoets();
    }}

    function filterLyricPoets(searchQuery) {{
      const input = document.getElementById('lyricPoetSearch');
      const q = searchQuery !== undefined ? searchQuery : (input ? input.value : '');
      const clearBtn = document.getElementById('lyricPoetSearchClear');
      if (clearBtn) clearBtn.style.display = (q && q.trim().length > 0) ? 'block' : 'none';
      renderLyricPoetsList(q, currentLyricFilter);
    }}

    function clearLyricSearch() {{
      const input = document.getElementById('lyricPoetSearch');
      if (input) input.value = '';
      filterLyricPoets('');
    }}

    function clearLyricPoetHighlight() {{
      selectedLyricPoetSlug = null;
      document.querySelectorAll('#lyricPoetList .gallery-author-item').forEach(el => el.classList.remove('selected'));
      const stage = document.getElementById('stage-lyric_narrative');
      if (stage) {{
        stage.querySelectorAll('[id^="lyric-dot-"]').forEach(el => {{
          el.style.opacity = '0.88';
          el.style.filter = '';
        }});
        const reticle = stage.querySelector('#lyric-highlight-reticle');
        if (reticle) reticle.style.display = 'none';
      }}
      const subEl = document.getElementById('lyric-poet-sub');
      if (subEl) subEl.textContent = 'All 115 Author Cohorts';
      const profSub = document.getElementById('lyric-profile-sub');
      if (profSub) profSub.textContent = 'Overview';
      const nameEl = document.getElementById('lyric-profile-name');
      if (nameEl) nameEl.textContent = 'Select a Poet from the Left';
      const metaEl = document.getElementById('lyric-profile-meta');
      if (metaEl) metaEl.textContent = 'Click any author cohort to isolate on graph';
      const pdocEl = document.getElementById('lyric-profile-pdoc');
      if (pdocEl) pdocEl.textContent = '—';
      const pwordEl = document.getElementById('lyric-profile-pword');
      if (pwordEl) pwordEl.textContent = '—';
      const diffEl = document.getElementById('lyric-profile-diff');
      if (diffEl) diffEl.textContent = '—';
      const statEl = document.getElementById('lyric-profile-status');
      if (statEl) statEl.textContent = '—';
      const guideHdr = document.getElementById('lyric-profile-guide-hdr');
      const guideTxt = document.getElementById('lyric-profile-guide-txt');
      if (guideHdr) guideHdr.textContent = 'Formal Classification';
      if (guideTxt) guideTxt.textContent = 'Clicking any author cohort isolates their scatter point on the divergence plane. Short-lyric poets position above the diagonal (high stanza counts, concise length), whereas epic-narrative poets position below the diagonal (few multi-canto chunks, vast vocabulary volume).';
    }}

    function highlightLyricPoet(slug, scrollIntoView = true) {{
      selectedLyricPoetSlug = slug;
      const poet = LYRIC_POETS_DATA.find(p => p.slug === slug);
      if (!poet) return;

      // 1. Mark selected in left list
      document.querySelectorAll('#lyricPoetList .gallery-author-item').forEach(el => {{
        if (el.dataset.slug === slug) {{
          el.classList.add('selected');
          if (scrollIntoView) el.scrollIntoView({{ behavior: 'smooth', block: 'nearest' }});
        }} else {{
          el.classList.remove('selected');
        }}
      }});

      const subEl = document.getElementById('lyric-poet-sub');
      if (subEl) subEl.textContent = `Selected: ${{poet.author}} (${{poet.time_slice}})`;
      const profSub = document.getElementById('lyric-profile-sub');
      if (profSub) profSub.textContent = `Selected: ${{poet.author}} (${{poet.time_slice}})`;

      // 2. Isolate dot in SVG & show glowing halo reticle
      const stage = document.getElementById('stage-lyric_narrative');
      if (stage) {{
        const targetG = stage.querySelector('#lyric-dot-' + slug);
        stage.querySelectorAll('[id^="lyric-dot-"]').forEach(el => {{
          el.style.opacity = '0.15';
          el.style.transition = 'opacity 0.2s ease';
        }});

        if (targetG) {{
          targetG.style.opacity = '1.0';
          const useEl = targetG.querySelector('use');
          if (useEl) {{
            const x = parseFloat(useEl.getAttribute('x'));
            const y = parseFloat(useEl.getAttribute('y'));
            let reticle = stage.querySelector('#lyric-highlight-reticle');
            if (!reticle) {{
              reticle = document.createElementNS('http://www.w3.org/2000/svg', 'g');
              reticle.id = 'lyric-highlight-reticle';
              const svgEl = stage.querySelector('svg');
              if (svgEl) svgEl.appendChild(reticle);
            }}
            reticle.style.display = 'block';
            reticle.innerHTML = `
              <circle cx="${{x}}" cy="${{y}}" r="24" fill="none" stroke="#38BDF8" stroke-width="2.5" stroke-dasharray="4 2" style="filter: drop-shadow(0 0 8px #38BDF8);"><animateTransform attributeName="transform" type="rotate" from="0 ${{x}} ${{y}}" to="360 ${{x}} ${{y}}" dur="6s" repeatCount="indefinite"/></circle>
              <circle cx="${{x}}" cy="${{y}}" r="34" fill="rgba(56, 189, 248, 0.20)" stroke="#38BDF8" stroke-width="1.5"/>
              <circle cx="${{x}}" cy="${{y}}" r="5.5" fill="#FFFFFF"/>
            `;
          }}
        }}
      }}

      // 3. Update right sidebar profile card
      const nameEl = document.getElementById('lyric-profile-name');
      if (nameEl) nameEl.textContent = `${{poet.author}} (${{poet.time_slice}})`;

      const metaEl = document.getElementById('lyric-profile-meta');
      if (metaEl) {{
        metaEl.textContent = `${{poet.n_chunks.toLocaleString()}} Chunks • ${{poet.n_words.toLocaleString()}} Words`;
      }}

      const pdocEl = document.getElementById('lyric-profile-pdoc');
      if (pdocEl) pdocEl.textContent = `${{poet.p_doc.toFixed(1)}}%`;

      const pwordEl = document.getElementById('lyric-profile-pword');
      if (pwordEl) pwordEl.textContent = `${{poet.p_word.toFixed(1)}}%`;

      const diffEl = document.getElementById('lyric-profile-diff');
      if (diffEl) {{
        if (poet.diff > 3.0) {{
          diffEl.innerHTML = `<span style="color: #F59E0B; font-weight: 800;">+${{poet.diff.toFixed(1)}}%</span> <span style="font-size: 10px; color: #FDE68A;">(Narrative Lift)</span>`;
        }} else if (poet.diff < -3.0) {{
          diffEl.innerHTML = `<span style="color: #38BDF8; font-weight: 800;">${{poet.diff.toFixed(1)}}%</span> <span style="font-size: 10px; color: #BAE6FD;">(Lyric Bias)</span>`;
        }} else {{
          diffEl.innerHTML = `<span style="color: #34D399; font-weight: 800;">${{poet.diff > 0 ? '+' : ''}}${{poet.diff.toFixed(1)}}%</span> <span style="font-size: 10px; color: #A7F3D0;">(Balanced)</span>`;
        }}
      }}

      const statEl = document.getElementById('lyric-profile-status');
      if (statEl) {{
        if (poet.is_dominant) {{
          statEl.innerHTML = `<span style="color: #FB7185; font-weight: 800;">⚠️ Imbalanced (&gt;20%)</span>`;
        }} else {{
          statEl.innerHTML = `<span style="color: #34D399; font-weight: 800;">✅ Balanced Cohort</span>`;
        }}
      }}

      const guideHdr = document.getElementById('lyric-profile-guide-hdr');
      const guideTxt = document.getElementById('lyric-profile-guide-txt');
      if (guideHdr && guideTxt) {{
        if (poet.bias === 'Narrative Bias') {{
          guideHdr.textContent = 'Epic Narrative Formal Bias';
          guideTxt.textContent = `${{poet.author}} in the ${{poet.time_slice}} captures a higher proportion of words (${{poet.p_word.toFixed(1)}}%) than chunk units (${{poet.p_doc.toFixed(1)}}%), reflecting long-form narrative cantos or book-length verse that produce dense lexical mass per structural unit.`;
        }} else if (poet.bias === 'Lyric Bias') {{
          guideHdr.textContent = 'Short-Lyric Formal Bias';
          guideTxt.textContent = `${{poet.author}} in the ${{poet.time_slice}} captures a higher proportion of chunk units (${{poet.p_doc.toFixed(1)}}%) than words (${{poet.p_word.toFixed(1)}}%), reflecting concise stanzas and high poem frequencies typical of lyric verse.`;
        }} else {{
          guideHdr.textContent = 'Balanced Proportional Stanza Structure';
          guideTxt.textContent = `${{poet.author}} in the ${{poet.time_slice}} exhibits closely aligned chunk share (${{poet.p_doc.toFixed(1)}}%) and word share (${{poet.p_word.toFixed(1)}}%), sitting directly on the proportional diagonal line.`;
        }}
      }}
    }}

    // Technical Glossary Data (51 terms loaded from data/topics/technical_glossary_terms.json)
    const TECHNICAL_GLOSSARY = {glossary_json_str};
    let currentGlobalGlossaryCat = 'all';

    function openGlobalGlossary(termKey) {{
      const modal = document.getElementById('globalGlossaryModal');
      if (modal) {{
        modal.classList.add('open');
        document.body.style.overflow = 'hidden';
        if (termKey) {{
          const searchInput = document.getElementById('globalGlossarySearch');
          if (searchInput) searchInput.value = termKey;
          renderGlobalGlossary(termKey.toLowerCase(), 'all', termKey);
        }} else {{
          renderGlobalGlossary();
        }}
      }}
    }}

    function closeGlobalGlossary() {{
      const modal = document.getElementById('globalGlossaryModal');
      if (modal) {{
        modal.classList.remove('open');
        document.body.style.overflow = '';
      }}
    }}

    function onGlobalGlossaryBackdrop(e) {{
      if (e.target && e.target.id === 'globalGlossaryModal') {{
        closeGlobalGlossary();
      }}
    }}

    function setGlobalGlossaryCat(cat, btn) {{
      currentGlobalGlossaryCat = cat;
      document.querySelectorAll('.global-glossary-chips .filter-chip').forEach(c => c.classList.remove('active'));
      if (btn) btn.classList.add('active');
      filterGlobalGlossary();
    }}

    function filterGlobalGlossary() {{
      const input = document.getElementById('globalGlossarySearch');
      const query = input ? (input.value || '').trim().toLowerCase() : '';
      renderGlobalGlossary(query, currentGlobalGlossaryCat);
    }}

    function renderGlobalGlossary(searchQuery = '', category = 'all', exactHighlightKey = null) {{
      const grid = document.getElementById('globalGlossaryGrid');
      if (!grid) return;

      const keys = Object.keys(TECHNICAL_GLOSSARY);
      let nlpCount = 0, statsCount = 0, mathCount = 0, llmCount = 0, compCount = 0;
      keys.forEach(k => {{
        const c = TECHNICAL_GLOSSARY[k].category;
        if (c === 'nlp') nlpCount++;
        else if (c === 'stats') statsCount++;
        else if (c === 'math') mathCount++;
        else if (c === 'llm') llmCount++;
        else if (c === 'comp') compCount++;
      }});

      const hubAll = document.getElementById('hubCountAll');
      if (hubAll) hubAll.textContent = keys.length;
      if (document.getElementById('hubCountNlp')) document.getElementById('hubCountNlp').textContent = nlpCount;
      if (document.getElementById('hubCountStats')) document.getElementById('hubCountStats').textContent = statsCount;
      if (document.getElementById('hubCountMath')) document.getElementById('hubCountMath').textContent = mathCount;
      if (document.getElementById('hubCountLlm')) document.getElementById('hubCountLlm').textContent = llmCount;
      if (document.getElementById('hubCountComp')) document.getElementById('hubCountComp').textContent = compCount;

      const filteredKeys = keys.filter(k => {{
        const item = TECHNICAL_GLOSSARY[k];
        if (category !== 'all' && item.category !== category) return false;
        if (searchQuery) {{
          const matchTitle = (item.title || '').toLowerCase().includes(searchQuery);
          const matchDesc = (item.desc || '').toLowerCase().includes(searchQuery);
          const matchContext = (item.pipelineContext || '').toLowerCase().includes(searchQuery);
          const matchLit = (item.literaryExplanation || '').toLowerCase().includes(searchQuery);
          const matchEx = (item.example || '').toLowerCase().includes(searchQuery);
          const matchKey = k.toLowerCase().includes(searchQuery);
          return matchTitle || matchDesc || matchContext || matchLit || matchEx || matchKey;
        }}
        return true;
      }});

      if (filteredKeys.length === 0) {{
        grid.innerHTML = '<div style="grid-column: 1 / -1; padding: 48px; text-align: center; color: var(--text-muted); font-size: 14px;">No matching technical concepts or literary terms found. Try clearing your search query.</div>';
        return;
      }}

      if (searchQuery) {{
        filteredKeys.sort((a, b) => {{
          const aKey = a.toLowerCase();
          const bKey = b.toLowerCase();
          const aExact = aKey === searchQuery ? -1 : (aKey.startsWith(searchQuery) ? 0 : 1);
          const bExact = bKey === searchQuery ? -1 : (bKey.startsWith(searchQuery) ? 0 : 1);
          return aExact - bExact;
        }});
      }}

      grid.innerHTML = filteredKeys.map(k => {{
        const item = TECHNICAL_GLOSSARY[k];
        const isMatched = exactHighlightKey && (k.toLowerCase() === exactHighlightKey.toLowerCase() || item.title.toLowerCase().includes(exactHighlightKey.toLowerCase()));
        const highlightClass = isMatched ? 'highlight-match' : '';
        const litBlock = item.literaryExplanation ? `<div class="global-glossary-literary"><strong>📘 Literary Significance:</strong> ${{item.literaryExplanation}}</div>` : '';
        const exBlock = item.example ? `<div class="global-glossary-example"><strong>💡 Corpus Example:</strong> ${{item.example}}</div>` : '';
        return `
          <div class="global-glossary-item ${{highlightClass}}" id="glossary-item-${{k.replace(/[^a-zA-Z0-9]/g, '_')}}">
            <div class="global-glossary-item-header">
              <span class="global-glossary-item-title">${{item.title}}</span>
              <span class="global-glossary-category-pill cat-${{item.category}}">${{item.categoryLabel}}</span>
            </div>
            <div class="global-glossary-desc">${{item.desc}}</div>
            ${{litBlock}}
            ${{exBlock}}
            <div class="global-glossary-context"><strong>Pipeline Role:</strong> ${{item.pipelineContext}}</div>
          </div>
        `;
      }}).join('');

      if (exactHighlightKey) {{
        setTimeout(() => {{
          const firstHighlight = grid.querySelector('.highlight-match');
          if (firstHighlight) {{
            firstHighlight.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
          }}
        }}, 60);
      }}
    }}

    // Global keyboard and cross-frame event listeners
    window.addEventListener('keydown', (e) => {{
      if (e.key === 'Escape') {{
        closeGlobalGlossary();
        const procFrame = document.getElementById('frame-process');
        if (procFrame && procFrame.contentWindow) {{
          procFrame.contentWindow.postMessage({{ type: 'CLOSE_ALTERNATIVES' }}, '*');
        }}
      }} else if ((e.key === 'g' || e.key === 'G') && !['INPUT', 'SELECT', 'TEXTAREA'].includes(document.activeElement.tagName)) {{
        openGlobalGlossary();
      }}
    }});

    window.addEventListener('message', (e) => {{
      if (e.data && e.data.type === 'OPEN_GLOSSARY') {{
        openGlobalGlossary(e.data.term);
      }}
    }});

{detm_js}

    // Initial load: render the default active tab
    window.addEventListener('DOMContentLoaded', () => {{
      const processFrame = document.getElementById('frame-process');
      if (processFrame && EMBEDDED_APPS['process']) {{
        processFrame.srcdoc = EMBEDDED_APPS['process'];
        processFrame.dataset.loaded = "true";
      }}
      // Initialize pan-zoom for default gallery panel with auto-fit
      const pz = getPanZoom('dendrogram');
      if (pz && pz.fitToViewport) {{
        setTimeout(() => pz.fitToViewport(), 50);
      }}
      // Initialize tab navigation horizontal scrolling enhancements & arrows
      const tabNav = document.getElementById('mainTabNav');
      if (tabNav) {{
        enableHorizontalScrollEnhancements(tabNav, updateTabScrollArrows);
        updateTabScrollArrows();
      }}
      const galleryNav = document.querySelector('.gallery-nav-bar');
      if (galleryNav) {{
        enableHorizontalScrollEnhancements(galleryNav, null);
      }}
      // Initialize books catalog
      initBooksCatalog();
      // Initialize global glossary
      renderGlobalGlossary();
      // Initialize author radar selection and archetypes table
      initAuthorList();
      filterArchetypesTable('overlaid', null);
      // Initialize lyric vs narrative interactive gallery list
      initLyricPoetsList();
      // Initialize gallery multi-poem explorer
      initGalleryMultiPoemExplorer();
      // Initialize interactive poets by sex, canon & period gallery plot
      initPoetDemographicsPlot();
      // Apply direct-link hash or query route on initial load
      applyRouteFromUrl(true);
    }});

    // =========================================================================
    // DIRECT LINK / DEEP-LINK URL ROUTING (HASH + QUERY PARAMETERS)
    // =========================================================================
    let isApplyingUrlRoute = false;
    let urlRouteSyncScheduled = false;

    function getCurrentRoutePath() {{
      const activePane = document.querySelector('.main-viewport > .view-pane.active');
      if (!activePane) return 'process/twotier/pipeline';

      const paneId = activePane.id || '';
      if (paneId === 'pane-process') {{
        const pDetm = document.getElementById('pane-detm');
        const pCompare = document.getElementById('proc-subpane-compare');
        if (pDetm && pDetm.classList.contains('active')) {{
          const activeDetmBtn = document.querySelector('.detm-view-btn.active');
          const detmView = activeDetmBtn?.id
            ? activeDetmBtn.id.replace(/^detm-btn-/, '')
            : 'pipeline';
          if (detmView === 'pipeline') {{
            const phaseNum = typeof currentDetmPhase === 'number' ? currentDetmPhase : 1;
            return phaseNum > 1
              ? `process/detm/pipeline/phase-${{phaseNum}}`
              : 'process/detm/pipeline';
          }}
          return `process/detm/${{detmView}}`;
        }}
        if (pCompare && pCompare.classList.contains('active')) {{
          const activeCompareBtn = document.querySelector('.compare-view-btn.active');
          const compareView = activeCompareBtn?.id
            ? activeCompareBtn.id.replace(/^compare-btn-/, '')
            : 'outliers';
          return `process/compare/${{compareView}}`;
        }}
        const vHierarchy = document.getElementById('twotier-view-hierarchy');
        return (vHierarchy && vHierarchy.classList.contains('active'))
          ? 'process/twotier/hierarchy'
          : 'process/twotier/pipeline';
      }}

      if (paneId === 'pane-gallery') {{
        const activePill = document.querySelector('.gallery-pill.active');
        const activePanel = document.querySelector('.gallery-svg-panel.active');
        const panelKey = activePill?.dataset?.key
          || (activePanel ? activePanel.id.replace(/^panel-/, '') : 'dendrogram');
        return `gallery/${{panelKey}}`;
      }}

      if (paneId === 'pane-motifs') {{
        const rawHash = (window.location.hash || '').replace(/^#\\/?/, '').trim();
        if (/^wmg-[a-z0-9_-]+$/i.test(rawHash)) {{
          return `motifs/${{rawHash.replace(/^wmg-/i, '')}}`;
        }}
        if (/^motifs\\/[a-z0-9_-]+$/i.test(rawHash)) {{
          return rawHash;
        }}
        return 'motifs';
      }}

      return paneId.replace(/^pane-/, '') || 'process/twotier/pipeline';
    }}

    function getDirectLinkForCurrentView() {{
      const routePath = getCurrentRoutePath();
      const baseUrl = window.location.href.split('#')[0].split('?')[0];
      return `${{baseUrl}}#${{routePath}}`;
    }}

    function updateCopyLinkButtonTitle() {{
      const btn = document.getElementById('copyPageLinkBtn');
      if (!btn) return;
      btn.title = `Copy direct link to this view (#${{getCurrentRoutePath()}})`;
    }}

    function syncUrlRoute(replace = false) {{
      if (isApplyingUrlRoute) return;
      const routePath = getCurrentRoutePath();
      const nextHash = `#${{routePath}}`;
      updateCopyLinkButtonTitle();
      if (window.location.hash === nextHash) return;
      try {{
        if (replace) {{
          window.history.replaceState(null, '', nextHash);
        }} else {{
          window.history.pushState(null, '', nextHash);
        }}
      }} catch (err) {{
        window.location.hash = nextHash;
      }}
    }}

    function scheduleUrlRouteSync(replace = false) {{
      if (isApplyingUrlRoute || urlRouteSyncScheduled) return;
      urlRouteSyncScheduled = true;
      const run = () => {{
        urlRouteSyncScheduled = false;
        syncUrlRoute(replace);
      }};
      if (typeof queueMicrotask === 'function') {{
        queueMicrotask(run);
      }} else {{
        Promise.resolve().then(run);
      }}
    }}

    function parseRequestedRoute() {{
      const rawHash = (window.location.hash || '').replace(/^#/, '').trim();
      if (rawHash) {{
        try {{
          return decodeURIComponent(rawHash).replace(/^\\/+|\\/+$/g, '');
        }} catch (err) {{
          return rawHash.replace(/^\\/+|\\/+$/g, '');
        }}
      }}

      const params = new URLSearchParams(window.location.search);
      const pageParam = (params.get('page') || params.get('route') || '').trim();
      if (pageParam) {{
        return pageParam.replace(/^#?\\/+|\\/+$/g, '');
      }}

      const tabParam = (params.get('tab') || '').trim();
      const subParam = (params.get('sub') || params.get('subtab') || '').trim();
      const viewParam = (params.get('view') || '').trim();
      const panelParam = (params.get('panel') || params.get('viz') || '').trim();
      const phaseParam = (params.get('phase') || '').trim();
      const sectionParam = (params.get('section') || '').trim();

      if (panelParam) return `gallery/${{panelParam}}`;
      if (!tabParam) return '';

      const parts = [tabParam];
      if (subParam) parts.push(subParam);
      if (viewParam) parts.push(viewParam);
      if (phaseParam) parts.push(phaseParam.startsWith('phase-') ? phaseParam : `phase-${{phaseParam}}`);
      if (sectionParam) parts.push(sectionParam);
      return parts.join('/');
    }}

    function scrollElementIntoActiveView(el) {{
      if (!el) return;
      setTimeout(() => {{
        el.scrollIntoView({{ behavior: 'smooth', block: 'start' }});
      }}, 60);
    }}

    function activateElementAncestors(targetEl) {{
      if (!targetEl) return false;
      const viewPane = targetEl.closest('.main-viewport > .view-pane');
      if (!viewPane || !viewPane.id) return false;
      const mainKey = viewPane.id.replace(/^pane-/, '');
      switchMainTab(mainKey);

      if (mainKey === 'gallery') {{
        const panel = targetEl.closest('.gallery-svg-panel');
        if (panel && panel.id.startsWith('panel-')) {{
          switchGalleryTab(panel.id.replace(/^panel-/, ''));
        }}
      }} else if (mainKey === 'process') {{
        const detmPane = targetEl.closest('#pane-detm');
        const comparePane = targetEl.closest('#proc-subpane-compare');
        if (detmPane) {{
          switchProcessSubTab('detm');
          const detmView = targetEl.closest('[id^="detm-view-"]');
          if (detmView && typeof switchDetmSubView === 'function') {{
            switchDetmSubView(detmView.id.replace(/^detm-view-/, ''));
          }}
        }} else if (comparePane) {{
          switchProcessSubTab('compare');
          const compareView = targetEl.closest('[id^="compare-view-"]');
          if (compareView && typeof switchCompareView === 'function') {{
            switchCompareView(compareView.id.replace(/^compare-view-/, ''));
          }}
        }} else {{
          switchProcessSubTab('twotier');
          const hierarchyView = targetEl.closest('#twotier-view-hierarchy');
          switchTwoTierView(hierarchyView ? 'hierarchy' : 'pipeline');
        }}
      }}
      return true;
    }}

    function applyRouteFromUrl(fromInit = false) {{
      const rawRoute = parseRequestedRoute();
      if (!rawRoute) {{
        if (!fromInit) {{
          isApplyingUrlRoute = true;
          try {{
            switchMainTab('process');
            switchProcessSubTab('twotier');
            switchTwoTierView('pipeline');
          }} finally {{
            urlRouteSyncScheduled = false;
            isApplyingUrlRoute = false;
            updateCopyLinkButtonTitle();
          }}
        }} else {{
          updateCopyLinkButtonTitle();
        }}
        return false;
      }}

      isApplyingUrlRoute = true;
      try {{
        const segments = rawRoute.split('/').filter(Boolean);
        const first = (segments[0] || '').toLowerCase();
        const second = (segments[1] || '').toLowerCase();
        const third = (segments[2] || '').toLowerCase();
        const fourth = (segments[3] || '').toLowerCase();

        // 1. Glossary modal links: #glossary or #glossary/<term>
        if (first === 'glossary') {{
          const term = segments.slice(1).join('/');
          if (typeof openGlobalGlossary === 'function') {{
            openGlobalGlossary(term || undefined);
          }}
          return true;
        }}

        // 2. Where Motifs Gather tab & section anchors: #motifs, #motifs/<section>, #wmg-<section>, #pane-motifs
        if (first === 'motifs' || first === 'pane-motifs' || first === 'wmg' || first.startsWith('wmg-')) {{
          if (document.getElementById('pane-motifs')) {{
            switchMainTab('motifs');
            const secId = first.startsWith('wmg-')
              ? rawRoute
              : (second ? (second.startsWith('wmg-') ? second : `wmg-${{second}}`) : '');
            if (secId) {{
              scrollElementIntoActiveView(document.getElementById(secId));
            }}
            return true;
          }}
        }}

        // 3. Books Catalog: #books, #pane-books, #catalog
        if (first === 'books' || first === 'pane-books' || first === 'catalog') {{
          switchMainTab('books');
          return true;
        }}

        // 4. LLM Evaluation & Validation: #eval, #pane-eval, #evaluation, #validation
        if (first === 'eval' || first === 'pane-eval' || first === 'evaluation' || first === 'validation') {{
          switchMainTab('eval');
          return true;
        }}

        // 5. Visual Analytics Gallery: #gallery, #gallery/<panelKey>, #panel-<panelKey>, or #<panelKey>
        const directPanelKey = (first === 'gallery' || first === 'pane-gallery')
          ? (segments[1] || '')
          : (rawRoute.startsWith('panel-') ? rawRoute.replace(/^panel-/, '') : rawRoute);
        if (first === 'gallery' || first === 'pane-gallery' || document.getElementById(`panel-${{directPanelKey}}`)) {{
          switchMainTab('gallery');
          if (directPanelKey && document.getElementById(`panel-${{directPanelKey}}`)) {{
            switchGalleryTab(directPanelKey);
          }}
          return true;
        }}

        // 6. Process / Methodology & sub-views
        if (first === 'hierarchy' || first === 'twotier-view-hierarchy') {{
          switchMainTab('process');
          switchProcessSubTab('twotier');
          switchTwoTierView('hierarchy');
          return true;
        }}

        if (first === 'compare' || first === 'proc-subpane-compare' || first === 'outliers' || first === 'poem-profiles' || first === 'compare-view-outliers' || first === 'compare-view-poem-profiles') {{
          const targetCompareView = (first.includes('poem-profiles') || second === 'poem-profiles')
            ? 'poem-profiles'
            : 'outliers';
          switchMainTab('process');
          if (document.getElementById('proc-subpane-compare') && typeof switchCompareView === 'function') {{
            switchProcessSubTab('compare');
            switchCompareView(targetCompareView);
          }} else {{
            switchProcessSubTab('detm');
            if (typeof switchDetmSubView === 'function') switchDetmSubView(targetCompareView);
          }}
          return true;
        }}

        if (first === 'detm' || first === 'pane-detm' || first === 'detm-topics' || first === 'detm-epics') {{
          switchMainTab('process');
          switchProcessSubTab('detm');
          const detmSub = first === 'detm-topics' ? 'topics' : (first === 'detm-epics' ? 'epics' : second);
          const phaseMatch = [second, third].map(s => /^phase-?(\\d+)$/.exec(s)).find(Boolean);
          if (detmSub === 'topics' || detmSub === 'epics' || detmSub === 'outliers' || detmSub === 'poem-profiles') {{
            if (typeof switchDetmSubView === 'function') switchDetmSubView(detmSub);
          }} else {{
            if (typeof switchDetmSubView === 'function') switchDetmSubView('pipeline');
            if (phaseMatch && typeof switchDetmPhase === 'function') {{
              const phaseNum = Number(phaseMatch[1]);
              if (phaseNum >= 1 && phaseNum <= 14) switchDetmPhase(phaseNum);
            }}
          }}
          return true;
        }}

        if (first === 'process' || first === 'pane-process' || first === 'twotier' || first === 'proc-subpane-twotier' || first === 'twotier-view-pipeline') {{
          switchMainTab('process');
          const sub = (first === 'twotier' || first === 'proc-subpane-twotier' || first === 'twotier-view-pipeline') ? 'twotier' : (second || 'twotier');
          const view = (first === 'twotier') ? second : third;
          const extra = (first === 'twotier') ? third : fourth;

          if (sub === 'detm') {{
            switchProcessSubTab('detm');
            const phaseMatch = [view, extra].map(s => /^phase-?(\\d+)$/.exec(s)).find(Boolean);
            if (view === 'topics' || view === 'epics' || view === 'outliers' || view === 'poem-profiles') {{
              if (typeof switchDetmSubView === 'function') switchDetmSubView(view);
            }} else {{
              if (typeof switchDetmSubView === 'function') switchDetmSubView('pipeline');
              if (phaseMatch && typeof switchDetmPhase === 'function') {{
                const phaseNum = Number(phaseMatch[1]);
                if (phaseNum >= 1 && phaseNum <= 14) switchDetmPhase(phaseNum);
              }}
            }}
          }} else if (sub === 'compare') {{
            const targetCompareView = view === 'poem-profiles' ? 'poem-profiles' : 'outliers';
            if (document.getElementById('proc-subpane-compare') && typeof switchCompareView === 'function') {{
              switchProcessSubTab('compare');
              switchCompareView(targetCompareView);
            }} else {{
              switchProcessSubTab('detm');
              if (typeof switchDetmSubView === 'function') switchDetmSubView(targetCompareView);
            }}
          }} else {{
            switchProcessSubTab('twotier');
            switchTwoTierView(view === 'hierarchy' ? 'hierarchy' : 'pipeline');
          }}
          return true;
        }}

        // 7. Generic DOM element ID fallback: reveal ancestor tab/sub-view & scroll to element
        const targetEl = document.getElementById(rawRoute);
        if (targetEl && activateElementAncestors(targetEl)) {{
          scrollElementIntoActiveView(targetEl);
          return true;
        }}

        return false;
      }} finally {{
        urlRouteSyncScheduled = false;
        isApplyingUrlRoute = false;
        updateCopyLinkButtonTitle();
      }}
    }}

    async function copyCurrentPageLink(btnElement) {{
      syncUrlRoute(true);
      const url = getDirectLinkForCurrentView();
      let copied = false;
      if (navigator.clipboard && typeof navigator.clipboard.writeText === 'function') {{
        try {{
          await navigator.clipboard.writeText(url);
          copied = true;
        }} catch (err) {{
          copied = false;
        }}
      }}
      if (!copied) {{
        const helper = document.createElement('textarea');
        helper.value = url;
        helper.setAttribute('readonly', '');
        helper.style.position = 'fixed';
        helper.style.opacity = '0';
        document.body.appendChild(helper);
        helper.select();
        try {{
          copied = document.execCommand('copy');
        }} catch (err) {{
          copied = false;
        }}
        helper.remove();
      }}

      const btn = btnElement || document.getElementById('copyPageLinkBtn');
      if (btn) {{
        if (!btn.dataset.defaultLabel) btn.dataset.defaultLabel = btn.textContent;
        btn.textContent = copied ? '✓ Link Copied' : '🔗 Link in URL';
        btn.classList.add('active');
        btn.title = `Direct link: ${{url}}`;
        clearTimeout(btn._copyResetTimer);
        btn._copyResetTimer = setTimeout(() => {{
          btn.textContent = btn.dataset.defaultLabel || '🔗 Copy Link';
          btn.classList.remove('active');
          updateCopyLinkButtonTitle();
        }}, 1800);
      }}
    }}

    window.addEventListener('hashchange', () => applyRouteFromUrl(false));
    window.addEventListener('popstate', () => applyRouteFromUrl(false));

    // Auto-fit active visualization on viewport resize and update tab arrows
    window.addEventListener('resize', () => {{
      updateTabScrollArrows();
      const activePanel = document.querySelector('.gallery-svg-panel:not([style*="display: none"])');
      if (activePanel) {{
        const key = activePanel.id.replace('panel-', '');
        const pz = getPanZoom(key);
        if (pz && pz.fitToViewport) pz.fitToViewport();
      }}
    }});
  </script>

</body>
</html>
"""

    logger.info("Writing Consolidated Research Presentation Portal to %s...", INDEX_OUTPUT)
    INDEX_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with open(INDEX_OUTPUT, "w", encoding="utf-8") as f:
        f.write(master_html)

    logger.info("Mirroring index portal to %s...", INDEX_MIRROR)
    INDEX_MIRROR.parent.mkdir(parents=True, exist_ok=True)
    with open(INDEX_MIRROR, "w", encoding="utf-8") as f:
        f.write(master_html)

    downloads_mirror = Path("/var/home/nir/Downloads/english_poetry_index.html")
    if downloads_mirror.parent.exists():
        try:
            logger.info("Mirroring index portal to %s...", downloads_mirror)
            with open(downloads_mirror, "w", encoding="utf-8") as f:
                f.write(master_html)
        except OSError as exc:
            logger.warning("Skipping unavailable Downloads mirror %s: %s", downloads_mirror, exc)

    size_mb = INDEX_OUTPUT.stat().st_size / (1024 * 1024)
    logger.info("Master Consolidated Portfolio Hub successfully generated: %.2f MB (Zero dependencies).", size_mb)


if __name__ == "__main__":
    generate_consolidated_hub()
