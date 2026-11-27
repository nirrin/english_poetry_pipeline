#!/usr/bin/env python3
"""Generate dedicated standalone D-ETM Topics Graph Page.

Produces:
- outputs/detm/detm_topics_over_time.html
- outputs/topic_discovery/detm_topics_over_time.html

Features:
- Full-page interactive SVG chart displaying all 30 D-ETM topics (1798–1929).
- Canonical topic names (T01 through T30) and authentic top words.
- Dedicated selectable and filterable legend on the right sidebar (outside the graph).
- Interactive toggles: Select All, Clear All, Filter by Era (Romantic/Victorian/Modernist).
- Bidirectional spotlighting: hovering legend item spotlights graph curve; hovering curve highlights legend item.
- Interactive crosshairs and detailed tooltips.
- 100% self-contained: zero external network CDN dependencies.
"""

from __future__ import annotations

import html
import json
import logging
from pathlib import Path
from typing import Any, Dict, List

import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("generate_detm_topics_page")

ROOT = Path(__file__).resolve().parent.parent
DETM_OUTPUT_DIR = ROOT / "outputs/detm"
HUB_OUTPUT_DIR = ROOT / "outputs/topic_discovery"

DETM_TOPIC_NAMES = {
    0: "T01: Sensory Color & Verdant Nature",
    1: "T02: Chivalric Romance & Verse Saga",
    2: "T03: Domestic Affection, Childhood & Maternal Ties",
    3: "T04: Vernacular Portraiture & Antique Vignettes",
    4: "T05: Maritime Shore & Coastal Solace",
    5: "T06: Mortal Transience, Grave & Somber Horizons",
    6: "T07: Narrative Memory, Song & Pastoral Return",
    7: "T08: Lyrical Atmosphere, Spring Breeze & Music",
    8: "T09: Dialect, Colloquial Voice & Hearth Vignettes",
    9: "T10: Dynamic Motion, Cyclical Passage & Ascent",
    10: "T11: Pastoral Topography, Forest, River & Hills",
    11: "T12: Vocal Release, Flight & Joyful Exultation",
    12: "T13: Human Presence, Kinship, Hands & Eyes",
    13: "T14: Affective Gaze, Smiles, Sighs & Yearning",
    14: "T15: Emotional Inwardness, Heart Sorrow & Hope",
    15: "T16: Celestial Cosmos, Sun, Stars & Floral Dawn",
    16: "T17: Nocturnal Elegy, Love, Night & Mortality",
    17: "T18: Rupture, Resonant Chimes & Open Thresholds",
    18: "T19: Corporeal Gesture, Stature, Hair & Motion",
    19: "T20: Mythic Antiquity, Sublime Majesty & Wild Realm",
    20: "T21: Quiet Resting, Earthly Slumber & Repose",
    21: "T22: Modern City, Street Realism & Urban Labor",
    22: "T23: Interpersonal Discourse, Speech & Living Voice",
    23: "T24: Martial Valor, Battlefield Flame & Conflict",
    24: "T25: Moral Dilemma, Conscience, Fear & Shame",
    25: "T26: Imagist Objecthood, Fire, Gold & Texture",
    26: "T27: Intellectual Reflection, Work & Human Mind",
    27: "T28: Glacial Winter, Pale Skies & Bleak Shores",
    28: "T29: Sensual Ferocity, Modernist Pulse & Smoke",
    29: "T30: Transcendental Spirit, Silence & Shadows",
}

COLORS_30 = [
    "#58a6ff", "#3fb950", "#d29922", "#f85149", "#bc8cff",
    "#76e3ea", "#ff7b72", "#2ea043", "#e3b341", "#a371f7",
    "#388bfd", "#56d364", "#f0883e", "#ec6547", "#db61a2",
    "#79c0ff", "#56e39f", "#e3c28f", "#ff9bce", "#8957e5",
    "#1f6feb", "#238636", "#9e6a03", "#da3633", "#bf4b8a",
    "#26a69a", "#ab47bc", "#42a5f5", "#ffa726", "#8d6e63",
]


def build_topics_page_html() -> str:
    author_csv = DETM_OUTPUT_DIR / "author_balanced_decadal_trends.csv"
    market_csv = DETM_OUTPUT_DIR / "poem_weighted_decadal_trends.csv"
    if not author_csv.exists():
        raise FileNotFoundError(f"Missing {author_csv}")

    author_df = pd.read_csv(author_csv)
    market_df = pd.read_csv(market_csv) if market_csv.exists() else author_df.copy()
    decades = author_df["time_slice"].tolist()
    n_decades = len(decades)

    # Load cards to get top keywords
    cards_json = DETM_OUTPUT_DIR / "topic_inspection_cards.json"
    keywords_by_topic: Dict[int, List[str]] = {}
    if cards_json.exists():
        with open(cards_json, "r", encoding="utf-8") as f:
            cards = json.load(f)
            for c in cards:
                t_id = int(c["topic_id"])
                words = [w["surface"] for w in c.get("top_lemmas", [])[:5]]
                keywords_by_topic[t_id] = words

    # Precompute metadata and trajectories for JavaScript
    topics_meta = []
    max_val_author = 0.0
    max_val_market = 0.0

    for k in range(30):
        col = f"topic_{k:02d}"
        vals_author = author_df[col].tolist() if col in author_df.columns else [0.0] * n_decades
        vals_market = market_df[col].tolist() if col in market_df.columns else [0.0] * n_decades

        p_idx_a = int(np.argmax(vals_author))
        p_dec_a = decades[p_idx_a]
        p_val_a = float(vals_author[p_idx_a])
        m_val_a = float(np.mean(vals_author))
        if p_val_a > max_val_author:
            max_val_author = p_val_a

        p_idx_m = int(np.argmax(vals_market))
        p_dec_m = decades[p_idx_m]
        p_val_m = float(vals_market[p_idx_m])
        m_val_m = float(np.mean(vals_market))
        if p_val_m > max_val_market:
            max_val_market = p_val_m

        kws = keywords_by_topic.get(k, [])
        topics_meta.append({
            "id": k,
            "code": f"T{k:02d}",
            "name": DETM_TOPIC_NAMES.get(k, f"T{k:02d}: Topic {k}"),
            "color": COLORS_30[k % len(COLORS_30)],
            "values_author": [round(float(v), 5) for v in vals_author],
            "values_market": [round(float(v), 5) for v in vals_market],
            "values": [round(float(v), 5) for v in vals_author],
            "peak_decade_author": p_dec_a,
            "peak_val_author": round(p_val_a * 100, 2),
            "mean_val_author": round(m_val_a * 100, 2),
            "peak_decade_market": p_dec_m,
            "peak_val_market": round(p_val_m * 100, 2),
            "mean_val_market": round(m_val_m * 100, 2),
            "peak_decade": p_dec_a,
            "peak_val": round(p_val_a * 100, 2),
            "mean_val": round(m_val_a * 100, 2),
            "keywords": kws,
        })

    json_decades = json.dumps(decades)
    json_topics = json.dumps(topics_meta)
    y_max_author = round(max_val_author * 1.15, 3)
    y_max_market = round(max_val_market * 1.15, 3)

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>D-ETM Longitudinal Thematic Trajectories (1798–1929)</title>
  <style>
    :root {{
      --bg-base: #0A0E1A;
      --bg-surface: #161b22;
      --bg-card: #21262d;
      --border-subtle: #30363d;
      --border-accent: #388bfd;
      --text-main: #c9d1d9;
      --text-bright: #f0f6fc;
      --text-dim: #8b949e;
      --accent: #58a6ff;
      --accent-green: #3fb950;
      --accent-purple: #bc8cff;
      --accent-orange: #f0883e;
      --font-sans: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      --font-mono: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace;
    }}
    * {{
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }}
    body {{
      background: var(--bg-base);
      color: var(--text-main);
      font-family: var(--font-sans);
      line-height: 1.5;
      overflow-x: hidden;
    }}
    /* TOP NAVIGATION */
    .top-bar {{
      background: var(--bg-surface);
      border-bottom: 1px solid var(--border-subtle);
      padding: 14px 28px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      position: sticky;
      top: 0;
      z-index: 100;
    }}
    .nav-left {{
      display: flex;
      align-items: center;
      gap: 18px;
    }}
    .back-btn {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      color: var(--accent);
      padding: 6px 14px;
      border-radius: 6px;
      font-size: 13px;
      font-weight: 600;
      text-decoration: none;
      transition: all 0.2s ease;
    }}
    .back-btn:hover {{
      background: var(--border-accent);
      color: #fff;
      border-color: var(--border-accent);
    }}
    .title-group h1 {{
      font-size: 18px;
      font-weight: 700;
      color: var(--text-bright);
      margin: 0;
    }}
    .title-group p {{
      font-size: 12px;
      color: var(--text-dim);
      margin: 0;
    }}
    .stats-badges {{
      display: flex;
      gap: 12px;
    }}
    .stat-pill {{
      background: #1f2937;
      border: 1px solid var(--border-subtle);
      border-radius: 14px;
      padding: 4px 12px;
      font-size: 12px;
      color: var(--text-bright);
    }}
    .stat-pill strong {{
      color: var(--accent);
    }}

    /* MAIN APP LAYOUT */
    .main-layout {{
      display: grid;
      grid-template-columns: 1fr 380px;
      height: calc(100vh - 65px);
      overflow: hidden;
    }}

    /* LEFT CHART AREA */
    .chart-container {{
      padding: 24px 28px;
      display: flex;
      flex-direction: column;
      overflow-y: auto;
      background: var(--bg-base);
    }}
    .chart-header {{
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      margin-bottom: 12px;
    }}
    .chart-header h2 {{
      font-size: 16px;
      color: var(--text-bright);
      font-weight: 600;
    }}
    .chart-controls {{
      display: flex;
      gap: 8px;
    }}
    .chart-btn {{
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      color: var(--text-dim);
      padding: 4px 10px;
      border-radius: 4px;
      font-size: 11px;
      cursor: pointer;
      transition: all 0.15s;
    }}
    .chart-btn:hover {{
      color: var(--text-bright);
      border-color: var(--accent);
    }}
    .svg-wrapper {{
      position: relative;
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: 8px;
      box-shadow: 0 4px 20px rgba(0,0,0,0.3);
      padding: 12px;
      min-height: 580px;
    }}
    svg {{
      width: 100%;
      height: 580px;
      display: block;
      cursor: crosshair;
    }}

    /* RIGHT LEGEND SIDEBAR */
    .legend-sidebar {{
      background: var(--bg-surface);
      border-left: 1px solid var(--border-subtle);
      display: flex;
      flex-direction: column;
      height: 100%;
      overflow: hidden;
    }}
    .legend-header {{
      padding: 16px 20px;
      border-bottom: 1px solid var(--border-subtle);
      background: #1c2128;
    }}
    .legend-title {{
      font-size: 14px;
      font-weight: 700;
      color: var(--text-bright);
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 10px;
    }}
    .legend-count {{
      font-size: 12px;
      color: var(--accent);
      background: #388bfd22;
      padding: 2px 8px;
      border-radius: 10px;
    }}
    .search-box {{
      position: relative;
      margin-bottom: 10px;
    }}
    .search-input {{
      width: 100%;
      background: var(--bg-base);
      border: 1px solid var(--border-subtle);
      border-radius: 6px;
      padding: 7px 12px;
      color: var(--text-bright);
      font-size: 12px;
      outline: none;
    }}
    .search-input:focus {{
      border-color: var(--accent);
      box-shadow: 0 0 0 2px #58a6ff33;
    }}
    .filter-actions {{
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
    }}
    .filter-btn {{
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      color: var(--text-main);
      padding: 4px 8px;
      border-radius: 4px;
      font-size: 11px;
      cursor: pointer;
      font-weight: 500;
      transition: all 0.15s;
    }}
    .filter-btn:hover {{
      color: #fff;
      background: #30363d;
      border-color: var(--text-dim);
    }}
    .filter-btn.active {{
      background: var(--accent);
      color: #fff;
      border-color: var(--accent);
    }}

    .legend-list {{
      flex: 1;
      overflow-y: auto;
      padding: 10px 14px;
      display: flex;
      flex-direction: column;
      gap: 6px;
    }}
    .legend-item {{
      background: var(--bg-base);
      border: 1px solid var(--border-subtle);
      border-radius: 6px;
      padding: 8px 10px;
      display: flex;
      align-items: flex-start;
      gap: 10px;
      cursor: pointer;
      transition: all 0.15s ease;
      user-select: none;
    }}
    .legend-item:hover {{
      background: #1c2128;
      border-color: var(--accent);
      transform: translateX(-2px);
    }}
    .legend-item.spotlight {{
      border-color: var(--accent);
      box-shadow: 0 0 8px #58a6ff44;
      background: #1c2128;
    }}
    .legend-item.disabled {{
      opacity: 0.35;
    }}
    .legend-cb {{
      margin-top: 3px;
      cursor: pointer;
      accent-color: var(--accent);
    }}
    .color-chip {{
      width: 12px;
      height: 12px;
      border-radius: 50%;
      margin-top: 4px;
      flex-shrink: 0;
    }}
    .legend-info {{
      flex: 1;
      min-width: 0;
    }}
    .legend-name {{
      font-size: 12px;
      font-weight: 600;
      color: var(--text-bright);
      line-height: 1.3;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }}
    .legend-sub {{
      font-size: 11px;
      color: var(--text-dim);
      margin-top: 2px;
      display: flex;
      justify-content: space-between;
    }}
    .legend-kws {{
      font-size: 10px;
      color: #79c0ff;
      margin-top: 3px;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }}

    /* TOOLTIP */
    .chart-tooltip {{
      position: absolute;
      background: rgba(13, 17, 23, 0.95);
      border: 1px solid var(--accent);
      border-radius: 6px;
      padding: 10px 14px;
      color: var(--text-bright);
      font-size: 12px;
      pointer-events: none;
      z-index: 200;
      box-shadow: 0 8px 24px rgba(0,0,0,0.6);
      display: none;
      min-width: 200px;
    }}
    .tooltip-title {{
      font-weight: 700;
      color: var(--accent);
      margin-bottom: 4px;
    }}
    .tooltip-val {{
      font-family: var(--font-mono);
      font-size: 13px;
      margin-bottom: 4px;
    }}
    .tooltip-kws {{
      font-size: 11px;
      color: var(--text-dim);
    }}

    /* RESPONSIVE */
    @media (max-width: 900px) {{
      .main-layout {{
        grid-template-columns: 1fr;
        height: auto;
      }}
      .legend-sidebar {{
        height: 500px;
      }}
    }}
  </style>
</head>
<body>

  <!-- TOP BAR -->
  <header class="top-bar">
    <div class="nav-left">
      <a href="index.html#pane-detm" class="back-btn">
        &larr; Back to Consolidated Hub
      </a>
      <div class="title-group">
        <h1>Dynamic Embedded Topic Model (D-ETM): Longitudinal Thematic Trajectories</h1>
        <p>Continuous-space diachronic modeling (1798–1929) across 89 English Poets &amp; 13 Decadal Slices</p>
      </div>
    </div>
    <div class="stats-badges">
      <div class="stat-pill"><strong>30</strong> Dynamic Topics</div>
      <div class="stat-pill"><strong>13</strong> Decades (T)</div>
      <div class="stat-pill"><strong>89</strong> Balanced Poets</div>
      <div class="stat-pill"><strong>w<sub>d</sub></strong> Balanced ELBO</div>
    </div>
  </header>

  <!-- MAIN VIEWPORT -->
  <main class="main-layout">

    <!-- CHART AREA -->
    <section class="chart-container">
      <div class="chart-header">
        <h2 id="chartTitle">Author-Macro-Averaged Decadal Topic Prevalence (Cultural Voice Diversity)</h2>
        <div class="chart-controls">
          <div class="perspective-toggle-box" style="display:inline-flex; background:var(--bg-card); border:1px solid var(--border-subtle); border-radius:6px; padding:2px; margin-right:8px;">
            <button id="btnPerspAuthor" class="chart-btn active" style="margin:0; border:none; border-radius:4px;" onclick="setPerspective('author')">🏛️ Cultural Voice</button>
            <button id="btnPerspMarket" class="chart-btn" style="margin:0; border:none; border-radius:4px;" onclick="setPerspective('market')">📜 Market Volume</button>
          </div>
          <button class="chart-btn" onclick="resetZoom()">Reset View</button>
          <button class="chart-btn" onclick="toggleAll(true)">Show All</button>
          <button class="chart-btn" onclick="toggleAll(false)">Hide All</button>
        </div>
      </div>
      <div class="svg-wrapper" id="svgWrapper">
        <svg id="topicsSvg" viewBox="0 0 1000 580"></svg>
        <div id="tooltip" class="chart-tooltip"></div>
      </div>
      <div id="methodNote" style="margin-top: 14px; font-size: 12px; color: var(--text-dim); line-height: 1.6;">
        <strong>Methodological Note (Cultural Voice Diversity):</strong> Decadal topic prevalence is calculated via <em>two-stage author macro-averaging</em>:
        chunk-level topic posteriors &theta;<sub>c,k</sub> are first re-aggregated to the poem level by token count,
        then averaged per author within each decade, and finally averaged equally across all active authors in that decade.
        Option A Hyperbolic Soft-Saturation (N<sub>eff</sub> = C &sdot; tanh(N/C), C = 50) completely eliminates single-poet volume bias while preserving genuine macro literary evolutions.
      </div>
    </section>

    <!-- RIGHT SELECTABLE LEGEND -->
    <aside class="legend-sidebar">
      <div class="legend-header">
        <div class="legend-title">
          <span>Selectable Topics Legend</span>
          <span class="legend-count" id="activeCount">30/30 Active</span>
        </div>
        <div class="search-box">
          <input type="text" id="legendSearch" class="search-input" placeholder="Search topics, words, eras..." oninput="filterLegend()">
        </div>
        <div class="filter-actions">
          <button class="filter-btn" onclick="toggleAll(true)">All</button>
          <button class="filter-btn" onclick="toggleAll(false)">None</button>
          <button class="filter-btn" onclick="filterPreset('top5')">Top 5</button>
          <button class="filter-btn" onclick="filterPreset('romantic')">Romantic</button>
          <button class="filter-btn" onclick="filterPreset('victorian')">Victorian</button>
          <button class="filter-btn" onclick="filterPreset('modernist')">Modernist</button>
        </div>
      </div>
      <div class="legend-list" id="legendList">
        <!-- Rendered dynamically by JavaScript -->
      </div>
    </aside>

  </main>

  <!-- DATA & LOGIC -->
  <script>
    const DECADES = {json_decades};
    const TOPICS = {json_topics};
    const Y_MAX_AUTHOR = {y_max_author};
    const Y_MAX_MARKET = {y_max_market};

    // State
    let currentPerspective = 'author';
    let currentYMax = Y_MAX_AUTHOR;
    const activeTopics = new Set(TOPICS.map(t => t.id));
    let hoveredTopicId = null;

    // SVG Layout Constants
    const SVG_WIDTH = 1000;
    const SVG_HEIGHT = 580;
    const MARGIN = {{ top: 40, right: 35, bottom: 50, left: 65 }};
    const PLOT_W = SVG_WIDTH - MARGIN.left - MARGIN.right;
    const PLOT_H = SVG_HEIGHT - MARGIN.top - MARGIN.bottom;

    function setPerspective(mode) {{
      if (mode === currentPerspective) return;
      currentPerspective = mode;
      currentYMax = mode === 'author' ? Y_MAX_AUTHOR : Y_MAX_MARKET;

      const btnA = document.getElementById('btnPerspAuthor');
      const btnM = document.getElementById('btnPerspMarket');
      const titleEl = document.getElementById('chartTitle');
      const noteEl = document.getElementById('methodNote');

      if (mode === 'author') {{
        if (btnA) btnA.classList.add('active');
        if (btnM) btnM.classList.remove('active');
        if (titleEl) titleEl.textContent = 'Author-Macro-Averaged Decadal Topic Prevalence (Cultural Voice Diversity)';
        if (noteEl) noteEl.innerHTML = '<strong>Methodological Note (Cultural Voice Diversity):</strong> Decadal topic prevalence is calculated via <em>two-stage author macro-averaging</em>: chunk-level posteriors &theta;<sub>c,k</sub> are re-aggregated to the poem level, averaged per author, and then averaged equally across active authors. Option A Hyperbolic Soft-Saturation (N<sub>eff</sub> = C &sdot; tanh(N/C), C = 50) eliminates single-poet volume bias.';
      }} else {{
        if (btnM) btnM.classList.add('active');
        if (btnA) btnA.classList.remove('active');
        if (titleEl) titleEl.textContent = 'Poem-Weighted Decadal Topic Prevalence (Print Market Volume)';
        if (noteEl) noteEl.innerHTML = '<strong>Methodological Note (Print Market Volume):</strong> Direct unstratified mean of topic proportions across all 8,955 poems / 13,871 chunks in each decade. Reflects the actual commercial volume of poetry circulating in Victorian books and periodicals, capturing market-driven surges and popular anthology dominance.';
      }}

      TOPICS.forEach(topic => {{
        topic.values = mode === 'author' ? topic.values_author : topic.values_market;
        topic.peak_decade = mode === 'author' ? topic.peak_decade_author : topic.peak_decade_market;
        topic.peak_val = mode === 'author' ? topic.peak_val_author : topic.peak_val_market;
        topic.mean_val = mode === 'author' ? topic.mean_val_author : topic.mean_val_market;
      }});

      renderLegend();
      renderChart();
    }}

    function init() {{
      renderLegend();
      renderChart();
    }}

    function renderLegend() {{
      const listEl = document.getElementById("legendList");
      const searchVal = document.getElementById("legendSearch").value.toLowerCase().trim();

      listEl.innerHTML = "";
      let count = 0;

      TOPICS.forEach(topic => {{
        const searchTarget = (topic.name + " " + topic.keywords.join(" ") + " " + topic.peak_decade).toLowerCase();
        if (searchVal && !searchTarget.includes(searchVal)) return;

        count++;
        const isActive = activeTopics.has(topic.id);
        const isSpotlight = hoveredTopicId === topic.id;

        const item = document.createElement("div");
        item.className = `legend-item ${{isActive ? "" : "disabled"}} ${{isSpotlight ? "spotlight" : ""}}`;
        item.id = `legend-item-${{topic.id}}`;
        item.onclick = (e) => {{
          if (e.target.tagName !== "INPUT") {{
            toggleTopic(topic.id);
          }}
        }};
        item.onmouseenter = () => spotlightTopic(topic.id);
        item.onmouseleave = () => spotlightTopic(null);

        item.innerHTML = `
          <input type="checkbox" class="legend-cb" ${{isActive ? "checked" : ""}} onclick="event.stopPropagation(); toggleTopic(${{topic.id}});">
          <div class="color-chip" style="background:${{topic.color}};"></div>
          <div class="legend-info">
            <div class="legend-name" title="${{topic.name}}">${{topic.name}}</div>
            <div class="legend-sub">
              <span>Peak: <strong>${{topic.peak_decade}}</strong> (${{topic.peak_val}}%)</span>
              <span>Mean: ${{topic.mean_val}}%</span>
            </div>
            <div class="legend-kws" title="${{topic.keywords.join(", ")}}">${{topic.keywords.slice(0, 4).join(", ")}}</div>
          </div>
        `;
        listEl.appendChild(item);
      }});

      document.getElementById("activeCount").innerText = `${{activeTopics.size}}/${{TOPICS.length}} Active`;
    }}

    function filterLegend() {{
      renderLegend();
    }}

    function toggleTopic(id) {{
      if (activeTopics.has(id)) {{
        activeTopics.delete(id);
      }} else {{
        activeTopics.add(id);
      }}
      renderLegend();
      renderChart();
    }}

    function toggleAll(show) {{
      if (show) {{
        TOPICS.forEach(t => activeTopics.add(t.id));
      }} else {{
        activeTopics.clear();
      }}
      renderLegend();
      renderChart();
    }}

    function filterPreset(preset) {{
      activeTopics.clear();
      if (preset === 'top5') {{
        const sorted = [...TOPICS].sort((a,b) => b.mean_val - a.mean_val);
        sorted.slice(0, 5).forEach(t => activeTopics.add(t.id));
      }} else if (preset === 'romantic') {{
        TOPICS.filter(t => ['1800s', '1810s', '1820s', '1830s'].includes(t.peak_decade)).forEach(t => activeTopics.add(t.id));
      }} else if (preset === 'victorian') {{
        TOPICS.filter(t => ['1840s', '1850s', '1860s', '1870s', '1880s'].includes(t.peak_decade)).forEach(t => activeTopics.add(t.id));
      }} else if (preset === 'modernist') {{
        TOPICS.filter(t => ['1890s', '1900s', '1910s', '1920s'].includes(t.peak_decade)).forEach(t => activeTopics.add(t.id));
      }}
      renderLegend();
      renderChart();
    }}

    function spotlightTopic(id) {{
      hoveredTopicId = id;
      // Update line styles
      TOPICS.forEach(topic => {{
        const pathEl = document.getElementById(`line-${{topic.id}}`);
        const itemEl = document.getElementById(`legend-item-${{topic.id}}`);
        if (!pathEl) return;

        if (id === null) {{
          pathEl.style.opacity = activeTopics.has(topic.id) ? "0.85" : "0.08";
          pathEl.style.strokeWidth = "2.5px";
          if (itemEl) itemEl.classList.remove("spotlight");
        }} else if (topic.id === id) {{
          pathEl.style.opacity = "1.0";
          pathEl.style.strokeWidth = "4.2px";
          pathEl.parentNode.appendChild(pathEl); // Bring to front
          if (itemEl) itemEl.classList.add("spotlight");
        }} else {{
          pathEl.style.opacity = "0.12";
          pathEl.style.strokeWidth = "1.8px";
          if (itemEl) itemEl.classList.remove("spotlight");
        }}
      }});
    }}

    function getCoords(xIdx, val) {{
      const x = MARGIN.left + (xIdx / (DECADES.length - 1)) * PLOT_W;
      const y = MARGIN.top + PLOT_H - (val / currentYMax) * PLOT_H;
      return {{ x, y }};
    }}

    function renderChart() {{
      const svg = document.getElementById("topicsSvg");
      svg.innerHTML = "";

      // 1. Gridlines & Decade Labels (X-Axis)
      DECADES.forEach((dec, i) => {{
        const {{ x }} = getCoords(i, 0);
        // Vertical grid line
        const line = document.createElementNS("http://www.w3.org/2000/svg", "line");
        line.setAttribute("x1", x);
        line.setAttribute("y1", MARGIN.top);
        line.setAttribute("x2", x);
        line.setAttribute("y2", MARGIN.top + PLOT_H);
        line.setAttribute("stroke", "#30363d");
        line.setAttribute("stroke-dasharray", "3,3");
        line.setAttribute("stroke-width", "1");
        svg.appendChild(line);

        // Label
        const txt = document.createElementNS("http://www.w3.org/2000/svg", "text");
        txt.setAttribute("x", x);
        txt.setAttribute("y", MARGIN.top + PLOT_H + 22);
        txt.setAttribute("fill", "#8b949e");
        txt.setAttribute("font-size", "11");
        txt.setAttribute("text-anchor", "middle");
        txt.textContent = dec;
        svg.appendChild(txt);
      }});

      // 2. Y-Axis Ticks & Percentages
      const numYTicks = 6;
      for (let i = 0; i <= numYTicks; i++) {{
        const val = (i / numYTicks) * currentYMax;
        const y = MARGIN.top + PLOT_H - (val / currentYMax) * PLOT_H;

        const line = document.createElementNS("http://www.w3.org/2000/svg", "line");
        line.setAttribute("x1", MARGIN.left);
        line.setAttribute("y1", y);
        line.setAttribute("x2", MARGIN.left + PLOT_W);
        line.setAttribute("y2", y);
        line.setAttribute("stroke", "#21262d");
        line.setAttribute("stroke-width", "1");
        svg.appendChild(line);

        const txt = document.createElementNS("http://www.w3.org/2000/svg", "text");
        txt.setAttribute("x", MARGIN.left - 10);
        txt.setAttribute("y", y + 4);
        txt.setAttribute("fill", "#8b949e");
        txt.setAttribute("font-size", "11");
        txt.setAttribute("text-anchor", "end");
        txt.textContent = `${{(val * 100).toFixed(1)}}%`;
        svg.appendChild(txt);
      }}

      // 3. Topic Curves
      TOPICS.forEach(topic => {{
        const isActive = activeTopics.has(topic.id);
        const points = topic.values.map((v, i) => {{
          const {{ x, y }} = getCoords(i, v);
          return `${{x.toFixed(1)}},${{y.toFixed(1)}}`;
        }}).join(" ");

        const polyline = document.createElementNS("http://www.w3.org/2000/svg", "polyline");
        polyline.setAttribute("id", `line-${{topic.id}}`);
        polyline.setAttribute("fill", "none");
        polyline.setAttribute("stroke", topic.color);
        polyline.setAttribute("stroke-width", "2.5");
        polyline.setAttribute("points", points);
        polyline.style.opacity = isActive ? "0.85" : "0.08";
        polyline.style.transition = "stroke-width 0.15s, opacity 0.15s";

        // Interactions
        polyline.onmouseenter = (e) => {{
          spotlightTopic(topic.id);
          showTooltip(e, topic);
        }};
        polyline.onmousemove = (e) => showTooltip(e, topic);
        polyline.onmouseleave = () => {{
          spotlightTopic(null);
          hideTooltip();
        }};

        svg.appendChild(polyline);
      }});
    }}

    function showTooltip(e, topic) {{
      const tip = document.getElementById("tooltip");
      const wrapper = document.getElementById("svgWrapper").getBoundingClientRect();
      const mouseX = e.clientX - wrapper.left;
      const mouseY = e.clientY - wrapper.top;

      // Approximate decade from mouseX
      const relX = mouseX - MARGIN.left;
      const decIdx = Math.max(0, Math.min(DECADES.length - 1, Math.round((relX / PLOT_W) * (DECADES.length - 1))));
      const decade = DECADES[decIdx];
      const val = topic.values[decIdx];

      tip.style.display = "block";
      tip.style.left = `${{Math.min(wrapper.width - 240, mouseX + 15)}}px`;
      tip.style.top = `${{Math.max(10, mouseY - 70)}}px`;
      tip.innerHTML = `
        <div class="tooltip-title" style="color:${{topic.color}};">${{topic.name}}</div>
        <div class="tooltip-val">${{decade}}: <strong>${{(val * 100).toFixed(2)}}%</strong> of poetry volume</div>
        <div class="tooltip-kws">Top words: ${{topic.keywords.join(", ")}}</div>
      `;
    }}

    function hideTooltip() {{
      document.getElementById("tooltip").style.display = "none";
    }}

    function resetZoom() {{
      toggleAll(true);
    }}

    window.onload = init;
  </script>
</body>
</html>
"""
    return html_content


def main() -> None:
    html_str = build_topics_page_html()

    # Save to both outputs/detm/ and outputs/topic_discovery/
    DETM_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    HUB_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    path1 = DETM_OUTPUT_DIR / "detm_topics_over_time.html"
    path2 = HUB_OUTPUT_DIR / "detm_topics_over_time.html"

    with open(path1, "w", encoding="utf-8") as f:
        f.write(html_str)
    with open(path2, "w", encoding="utf-8") as f:
        f.write(html_str)

    logger.info("Saved dedicated D-ETM Topics Graph Page to %s and %s (%d bytes).", path1, path2, len(html_str))


if __name__ == "__main__":
    main()
