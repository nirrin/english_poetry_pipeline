#!/usr/bin/env python3
"""Build and inject the interactive Effective Authors (N_eff) by Period & Corpus chart into the Visual Analytics Gallery."""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PARQUET_A = ROOT / "data/corpus/all_poems.parquet"
PARQUET_B = ROOT / "data/corpus_b_separate/corpus_b_poems.parquet"
TARGETS = [
    ROOT / "outputs/topic_discovery/index.html",
    ROOT / "data/topics/index.html",
]

PERIODS = ("1798–1839", "1840–1869", "1870–1899", "1900–1929")
OVERALL_KEY = "Overall"
CORPORA = ("A", "B", "Combined")


def to_period(year: int) -> str:
    if year <= 1839:
        return "1798–1839"
    if year <= 1869:
        return "1840–1869"
    if year <= 1899:
        return "1870–1899"
    return "1900–1929"


def compute_cell(df: pd.DataFrame, corpus_key: str, period_key: str) -> dict:
    total_poems = int(len(df))
    if total_poems == 0:
        return {
            "corpus": corpus_key,
            "period": period_key,
            "poems": 0,
            "authors": 0,
            "books": 0,
            "hhi": 0.0,
            "neff": 0.0,
            "neffShannon": 0.0,
            "evennessPct": 0.0,
            "topAuthor": "",
            "topPoems": 0,
            "topSharePct": 0.0,
            "gatePass": False,
            "topContributors": [],
        }

    counts = df.groupby("author", sort=False).size().sort_values(ascending=False)
    n_authors = int(len(counts))
    n_books = int(df["gutenberg_id"].nunique())
    shares = counts / total_poems
    hhi = float((shares * shares).sum())
    neff = float(1.0 / hhi) if hhi > 0 else 0.0
    shannon_h = float(-(shares * shares.map(math.log)).sum())
    neff_shannon = float(math.exp(shannon_h))
    evenness_pct = (100.0 * neff / n_authors) if n_authors > 0 else 0.0

    top_author = str(counts.index[0])
    top_poems = int(counts.iloc[0])
    top_share_pct = 100.0 * top_poems / total_poems

    # Top 12 contributors for interactive breakdown
    books_by_author = df.groupby("author")["gutenberg_id"].nunique().to_dict()
    corpora_by_author: dict[str, str] = {}
    if "_corpus" in df.columns:
        for auth, sub_c in df.groupby("author")["_corpus"]:
            uniq = sorted(set(sub_c))
            corpora_by_author[str(auth)] = "+".join(uniq)
    else:
        for auth in counts.index:
            corpora_by_author[str(auth)] = corpus_key

    top_contributors = []
    cum_pct = 0.0
    for auth, cnt in counts.head(12).items():
        auth_str = str(auth)
        pct = 100.0 * int(cnt) / total_poems
        cum_pct += pct
        top_contributors.append({
            "author": auth_str,
            "poems": int(cnt),
            "sharePct": round(pct, 1),
            "cumSharePct": round(cum_pct, 1),
            "books": int(books_by_author.get(auth_str, 0)),
            "source": corpora_by_author.get(auth_str, corpus_key),
        })

    return {
        "corpus": corpus_key,
        "period": period_key,
        "poems": total_poems,
        "authors": n_authors,
        "books": n_books,
        "hhi": round(hhi, 5),
        "neff": round(neff, 2),
        "neffShannon": round(neff_shannon, 2),
        "evennessPct": round(evenness_pct, 1),
        "topAuthor": top_author,
        "topPoems": top_poems,
        "topSharePct": round(top_share_pct, 1),
        "gatePass": (neff >= 8.0) and (top_share_pct <= 30.0),
        "topContributors": top_contributors,
    }


def build_neff_data() -> dict:
    df_a = pd.read_parquet(PARQUET_A, columns=["author", "gutenberg_id", "year"]).copy()
    df_b = pd.read_parquet(PARQUET_B, columns=["author", "gutenberg_id", "year"]).copy()
    df_a["_corpus"] = "A"
    df_b["_corpus"] = "B"
    df_comb = pd.concat([df_a, df_b], ignore_index=True)

    for df in (df_a, df_b, df_comb):
        df["period"] = df["year"].astype(int).map(to_period)

    frames = {"A": df_a, "B": df_b, "Combined": df_comb}
    cells: dict[str, dict[str, dict]] = {}
    for c_key in CORPORA:
        cells[c_key] = {}
        frame = frames[c_key]
        for pid in PERIODS:
            cells[c_key][pid] = compute_cell(frame[frame["period"] == pid], c_key, pid)
        cells[c_key][OVERALL_KEY] = compute_cell(frame, c_key, OVERALL_KEY)

    return {
        "periods": list(PERIODS),
        "overallKey": OVERALL_KEY,
        "corpora": [
            {"key": "A", "label": "Corpus A", "short": "Corpus A", "color": "#38BDF8", "stroke": "#BAE6FD"},
            {"key": "B", "label": "Corpus B", "short": "Corpus B", "color": "#F59E0B", "stroke": "#FDE68A"},
            {"key": "Combined", "label": "Combined (A + B)", "short": "Combined", "color": "#10B981", "stroke": "#A7F3D0"},
        ],
        "gateNeff": 8.0,
        "gateMaxSharePct": 30.0,
        "cells": cells,
    }


CSS_BLOCK = """    /* BEGIN CORPUS_AB_NEFF STYLES */
    .neff-controls {
      display: flex;
      flex-direction: column;
      gap: 10px;
      margin: 14px 0;
      padding: 12px 14px;
      background: rgba(15, 23, 42, 0.72);
      border: 1px solid rgba(16, 185, 129, 0.24);
      border-radius: 10px;
    }
    .neff-ctrl-row {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 10px 14px;
    }
    .neff-ctrl-group {
      display: inline-flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 5px;
    }
    .neff-ctrl-lbl {
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 0.04em;
      text-transform: uppercase;
      color: #94A3B8;
      margin-right: 3px;
    }
    .neff-seg, .neff-chip {
      appearance: none;
      border: 1px solid rgba(148, 163, 184, 0.28);
      background: rgba(30, 41, 59, 0.75);
      color: #CBD5E1;
      border-radius: 6px;
      padding: 5px 10px;
      font-size: 11.5px;
      font-weight: 500;
      cursor: pointer;
      transition: background 0.15s ease, border-color 0.15s ease, color 0.15s ease;
    }
    .neff-chip { border-radius: 999px; }
    .neff-seg:hover, .neff-chip:hover {
      border-color: rgba(56, 189, 248, 0.65);
      color: #FFFFFF;
    }
    .neff-seg:focus-visible, .neff-chip:focus-visible {
      outline: 2px solid #38BDF8;
      outline-offset: 2px;
    }
    .neff-seg.active, .neff-chip.active {
      background: rgba(56, 189, 248, 0.22);
      border-color: #38BDF8;
      color: #FFFFFF;
      font-weight: 650;
    }
    .neff-chip.chip-a.active { background: rgba(56, 189, 248, 0.25); border-color: #38BDF8; color: #E0F2FE; }
    .neff-chip.chip-b.active { background: rgba(245, 158, 11, 0.25); border-color: #F59E0B; color: #FEF3C7; }
    .neff-chip.chip-comb.active { background: rgba(16, 185, 129, 0.25); border-color: #10B981; color: #D1FAE5; }
    .neff-chip.chip-gate.active { background: rgba(244, 114, 182, 0.2); border-color: #F472B6; color: #FCE7F3; }
    .neff-kpi-strip {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(155px, 1fr));
      gap: 10px;
      margin: 0 0 14px;
    }
    .neff-kpi {
      background: rgba(19, 30, 51, 0.85);
      border: 1px solid rgba(148, 163, 184, 0.18);
      border-radius: 8px;
      padding: 10px 12px;
    }
    .neff-kpi-lbl { font-size: 10.5px; text-transform: uppercase; letter-spacing: 0.05em; color: #94A3B8; font-weight: 600; }
    .neff-kpi-val { font-size: 19px; font-weight: 750; color: #F8FAFC; margin-top: 2px; line-height: 1.2; }
    .neff-kpi-sub { font-size: 11px; color: #94A3B8; margin-top: 2px; }
    .neff-pass { color: #34D399; font-weight: 700; }
    .neff-warn { color: #FBBF24; font-weight: 700; }
    .neff-layout {
      display: grid;
      grid-template-columns: minmax(0, 1.85fr) minmax(290px, 1fr);
      gap: 14px;
      align-items: start;
    }
    @media (max-width: 1060px) {
      .neff-layout { grid-template-columns: 1fr; }
    }
    .neff-chart-card {
      background: rgba(15, 23, 42, 0.8);
      border: 1px solid rgba(148, 163, 184, 0.18);
      border-radius: 10px;
      padding: 14px;
      min-width: 0;
    }
    .neff-legend {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-bottom: 10px;
      align-items: center;
    }
    .neff-leg-item {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 4px 10px;
      border-radius: 999px;
      border: 1px solid rgba(148, 163, 184, 0.25);
      background: rgba(30, 41, 59, 0.65);
      color: #CBD5E1;
      font-size: 11px;
      cursor: pointer;
    }
    .neff-leg-item:hover { border-color: #38BDF8; color: #FFFFFF; }
    .neff-leg-item.dimmed { opacity: 0.38; }
    .neff-swatch { width: 12px; height: 12px; border-radius: 3px; display: inline-block; flex-shrink: 0; }
    .neff-stage { position: relative; width: 100%; }
    #neffChartSvg { width: 100%; height: auto; display: block; user-select: none; }
    .neff-bar { cursor: pointer; transition: opacity 0.15s ease, filter 0.15s ease; }
    .neff-bar:hover, .neff-bar:focus-visible { filter: brightness(1.16) drop-shadow(0 0 6px rgba(255,255,255,0.3)); outline: none; }
    .neff-tooltip {
      position: absolute;
      z-index: 30;
      pointer-events: none;
      max-width: 310px;
      background: rgba(9, 13, 24, 0.97);
      border: 1px solid rgba(16, 185, 129, 0.55);
      border-radius: 8px;
      padding: 10px 12px;
      box-shadow: 0 12px 30px rgba(0,0,0,0.55);
      color: #E2E8F0;
      font-size: 11.5px;
      line-height: 1.45;
    }
    .neff-table-wrap {
      margin-top: 14px;
      overflow-x: auto;
      border: 1px solid rgba(148, 163, 184, 0.16);
      border-radius: 8px;
    }
    .neff-table {
      width: 100%;
      border-collapse: collapse;
      font-size: 11.5px;
      color: #E2E8F0;
    }
    .neff-table th {
      text-align: left;
      padding: 8px 10px;
      background: rgba(30, 41, 59, 0.85);
      color: #94A3B8;
      font-size: 10.5px;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      border-bottom: 1px solid rgba(148, 163, 184, 0.2);
      white-space: nowrap;
    }
    .neff-table td {
      padding: 7px 10px;
      border-bottom: 1px solid rgba(148, 163, 184, 0.1);
      white-space: nowrap;
    }
    .neff-table tr:last-child td { border-bottom: none; }
    .neff-table tr.neff-row-overall td {
      background: rgba(16, 185, 129, 0.06);
      font-weight: 650;
    }
    .neff-cell-btn {
      appearance: none;
      background: transparent;
      border: 1px solid transparent;
      border-radius: 5px;
      padding: 2px 6px;
      font: inherit;
      font-weight: 650;
      cursor: pointer;
      color: inherit;
    }
    .neff-cell-btn:hover { background: rgba(56, 189, 248, 0.14); border-color: rgba(56, 189, 248, 0.4); }
    .neff-cell-btn.active { background: rgba(245, 158, 11, 0.18); border-color: #FBBF24; }
    .neff-inspector {
      background: rgba(15, 23, 42, 0.8);
      border: 1px solid rgba(148, 163, 184, 0.18);
      border-radius: 10px;
      padding: 13px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }
    .neff-insp-hdr { display: flex; justify-content: space-between; align-items: flex-start; gap: 8px; }
    .neff-insp-title { font-size: 13.5px; font-weight: 700; color: #F8FAFC; }
    .neff-insp-sub { font-size: 11px; color: #94A3B8; margin-top: 2px; }
    .neff-insp-stats {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 6px;
    }
    .neff-mini-stat {
      background: rgba(30, 41, 59, 0.68);
      border: 1px solid rgba(148, 163, 184, 0.16);
      border-radius: 7px;
      padding: 7px 9px;
    }
    .neff-mini-lbl { font-size: 10px; text-transform: uppercase; letter-spacing: 0.04em; color: #94A3B8; }
    .neff-mini-val { font-size: 14.5px; font-weight: 750; color: #F8FAFC; margin-top: 1px; }
    .neff-contrib-list {
      display: flex;
      flex-direction: column;
      gap: 7px;
      max-height: 430px;
      overflow-y: auto;
      padding-right: 3px;
    }
    .neff-contrib-row {
      background: rgba(30, 41, 59, 0.52);
      border: 1px solid rgba(148, 163, 184, 0.14);
      border-radius: 7px;
      padding: 7px 9px;
    }
    .neff-contrib-top {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      gap: 6px;
      font-size: 12px;
    }
    .neff-contrib-name { font-weight: 650; color: #F8FAFC; }
    .neff-contrib-share { font-weight: 700; color: #CBD5E1; white-space: nowrap; }
    .neff-contrib-bar-bg {
      height: 5px;
      border-radius: 999px;
      background: rgba(148, 163, 184, 0.18);
      margin: 5px 0 4px;
      overflow: hidden;
    }
    .neff-contrib-bar-fill { height: 100%; border-radius: 999px; }
    .neff-contrib-meta { font-size: 10.5px; color: #94A3B8; display: flex; justify-content: space-between; gap: 6px; }
    .neff-src-pill {
      display: inline-block;
      padding: 0 5px;
      border-radius: 999px;
      font-size: 9.5px;
      font-weight: 700;
      border: 1px solid rgba(148, 163, 184, 0.35);
      color: #CBD5E1;
    }
    .neff-footnote { font-size: 11.5px; color: #94A3B8; margin-top: 10px; line-height: 1.5; }
    /* END CORPUS_AB_NEFF STYLES */
"""

PILL_HTML = """          <!-- BEGIN CORPUS_AB_NEFF PILL -->
          <button class="gallery-pill" data-key="corpus_ab_neff" data-pipeline="diagnostics" onclick="switchGalleryTab('corpus_ab_neff', this)">
            <span class="gallery-pill-pipeline-badge diagnostics">📊 Corpus Diagnostics</span>
            <span class="gallery-pill-title">Effective Authors N_eff (Period &times; Corpus A, B &amp; Combined)</span>
          </button>
          <!-- END CORPUS_AB_NEFF PILL -->
"""


def build_panel_html(data: dict) -> str:
    cells = data["cells"]
    poems_a = cells["A"]["Overall"]["poems"]
    poems_b = cells["B"]["Overall"]["poems"]
    poems_c = cells["Combined"]["Overall"]["poems"]
    a1, c1 = cells["A"]["1798–1839"]["neff"], cells["Combined"]["1798–1839"]["neff"]
    a2, c2 = cells["A"]["1840–1869"]["neff"], cells["Combined"]["1840–1869"]["neff"]
    return f"""          <!-- BEGIN CORPUS_AB_NEFF PANEL -->
          <div id="panel-corpus_ab_neff" class="gallery-svg-panel" data-pipeline="diagnostics" style="display: none;">
            <div class="panel-header">
              <div>
                <div class="gallery-pipeline-provenance diagnostics">
                  <span class="provenance-pill">📊 Corpus Diagnostics</span>
                  <span class="provenance-text"><strong>Pipeline Derivation:</strong> All-poem inverse Simpson effective authors N<sub>eff</sub> = 1 / &Sigma; p<sub>i</sub><sup>2</sup> across Corpus A ({poems_a:,} poems), Corpus B ({poems_b:,} poems), and Combined A+B ({poems_c:,} poems).</span>
                  <button class="provenance-jump-btn" onclick="navigateToPipeline('diagnostics')" title="Inspect pipeline architecture &amp; mathematical derivations">
                    View Methodology &amp; Derivations &rarr;
                  </button>
                </div>
                <h3>Effective Number of Authors (N<sub>eff</sub>) by Period &amp; Corpus (A, B &amp; Combined)</h3>
                <p>Compares author diversity <strong>N<sub>eff</sub> = 1 / HHI = 1 / &Sigma; p<sub>i</sub><sup>2</sup></strong> across all four historical periods and the full corpus (1798&ndash;1929) for <strong>Corpus A</strong>, <strong>Corpus B</strong>, and the <strong>Combined (A + B)</strong> corpus. Adding Corpus B lifts both early periods past the R2.3 Diversity Gate (<strong>N<sub>eff</sub> &ge; 8.0</strong>, top author share &le; 30%), rising from <strong>{a1:.2f} &rarr; {c1:.2f}</strong> in 1798&ndash;1839 and <strong>{a2:.2f} &rarr; {c2:.2f}</strong> in 1840&ndash;1869.</p>
              </div>
              <div class="panel-actions">
                <div class="zoom-toolbar">
                  <button type="button" class="zoom-btn" onclick="resetNeffControls()" title="Reset controls and selection">↺ Reset</button>
                  <button type="button" class="zoom-btn" onclick="downloadNeffSvg()" title="Download current interactive chart as SVG">💾 SVG</button>
                </div>
              </div>
            </div>

            <div class="neff-controls" aria-label="Effective authors N_eff chart controls">
              <div class="neff-ctrl-row">
                <div class="neff-ctrl-group" role="group" aria-label="Diversity metric">
                  <span class="neff-ctrl-lbl">Metric:</span>
                  <button type="button" class="neff-seg active" data-neff-metric="neff" aria-pressed="true" onclick="setNeffMetric('neff')">N<sub>eff</sub> (1/HHI)</button>
                  <button type="button" class="neff-seg" data-neff-metric="neffShannon" aria-pressed="false" onclick="setNeffMetric('neffShannon')">N<sub>eff</sub> (exp H)</button>
                  <button type="button" class="neff-seg" data-neff-metric="topSharePct" aria-pressed="false" onclick="setNeffMetric('topSharePct')">Top Author Share (%)</button>
                  <button type="button" class="neff-seg" data-neff-metric="evennessPct" aria-pressed="false" onclick="setNeffMetric('evennessPct')">Evenness (N<sub>eff</sub> / Authors)</button>
                </div>
                <div class="neff-ctrl-group" role="group" aria-label="Period scope">
                  <span class="neff-ctrl-lbl">Scope:</span>
                  <button type="button" class="neff-seg active" data-neff-scope="with_overall" aria-pressed="true" onclick="setNeffScope('with_overall')">4 Periods + Overall</button>
                  <button type="button" class="neff-seg" data-neff-scope="periods_only" aria-pressed="false" onclick="setNeffScope('periods_only')">4 Periods Only</button>
                </div>
              </div>

              <div class="neff-ctrl-row">
                <div class="neff-ctrl-group" role="group" aria-label="Visible corpora">
                  <span class="neff-ctrl-lbl">Corpora:</span>
                  <button type="button" class="neff-chip chip-a active" data-neff-corpus="A" aria-pressed="true" onclick="toggleNeffCorpus('A')">Corpus A</button>
                  <button type="button" class="neff-chip chip-b active" data-neff-corpus="B" aria-pressed="true" onclick="toggleNeffCorpus('B')">Corpus B</button>
                  <button type="button" class="neff-chip chip-comb active" data-neff-corpus="Combined" aria-pressed="true" onclick="toggleNeffCorpus('Combined')">Combined (A + B)</button>
                </div>
                <div class="neff-ctrl-group" role="group" aria-label="Reference threshold">
                  <span class="neff-ctrl-lbl">Threshold:</span>
                  <button type="button" class="neff-chip chip-gate active" id="neffGateBtn" aria-pressed="true" onclick="toggleNeffGate()">R2.3 Diversity Gate</button>
                </div>
              </div>
            </div>

            <div class="neff-kpi-strip" id="neffKpiStrip"></div>

            <div class="neff-layout">
              <div class="neff-chart-card">
                <div class="neff-legend" id="neffLegend" aria-label="Chart legend"></div>
                <div class="neff-stage" id="neffChartStage">
                  <svg id="neffChartSvg" viewBox="0 0 880 460" role="img" aria-labelledby="neffSvgTitle neffSvgDesc">
                    <title id="neffSvgTitle">Effective Number of Authors (N_eff) by Period for Corpus A, Corpus B, and Combined Corpus</title>
                    <desc id="neffSvgDesc">Grouped bar chart comparing inverse Simpson effective authors (N_eff = 1/HHI) across four historical periods and the overall corpus for Corpus A, Corpus B, and Combined A+B.</desc>
                  </svg>
                  <div id="neffTooltip" class="neff-tooltip" role="tooltip" hidden></div>
                </div>
                <div class="neff-table-wrap" id="neffSummaryTable"></div>
                <div class="neff-footnote">
                  <strong>Formula:</strong> N<sub>eff</sub> = 1 / &Sigma;<sub>i</sub> p<sub>i</sub><sup>2</sup> (Inverse Simpson / 1/HHI), where p<sub>i</sub> is poet <em>i</em>&rsquo;s share of poems within the selected period and corpus. Click any bar or table value to inspect the top contributing poets driving concentration in that cell.
                </div>
              </div>

              <aside class="neff-inspector" aria-label="Selected period and corpus author concentration breakdown">
                <div class="neff-insp-hdr">
                  <div>
                    <div class="neff-insp-title" id="neffInspTitle">Combined (A + B) &middot; 1798&ndash;1839</div>
                    <div class="neff-insp-sub" id="neffInspSub">Click any bar or table cell to inspect top authors</div>
                  </div>
                </div>
                <div class="neff-insp-stats" id="neffInspStats"></div>
                <div style="font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:0.04em;color:#94A3B8;">Top Contributing Authors (Poem Share)</div>
                <div class="neff-contrib-list" id="neffContribList"></div>
              </aside>
            </div>
            <div id="neffStatus" class="sr-only" role="status" aria-live="polite"></div>
          </div>
          <!-- END CORPUS_AB_NEFF PANEL -->
"""


def build_js_block(data: dict) -> str:
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    payload = payload.replace("</", "<\\/")
    return f"""    /* BEGIN CORPUS_AB_NEFF SCRIPT */
    const CORPUS_AB_NEFF_DATA = {payload};
    let neffInitialized = false;
    const neffState = {{
      metric: 'neff',          // 'neff' | 'neffShannon' | 'topSharePct' | 'evennessPct'
      scope: 'with_overall',   // 'with_overall' | 'periods_only'
      corpora: new Set(['A', 'B', 'Combined']),
      showGate: true,
      selectedCorpus: 'Combined',
      selectedPeriod: '1798–1839',
    }};

    const NEFF_METRIC_META = {{
      neff: {{
        label: 'Effective Authors N_eff (1/HHI)',
        short: 'N_eff (1/HHI)',
        unit: '',
        fmt: (v) => v.toFixed(2),
        gateVal: 8.0,
        gateLabel: 'R2.3 Gate: N_eff ≥ 8.0',
      }},
      neffShannon: {{
        label: 'Shannon Effective Authors exp(H)',
        short: 'N_eff (exp H)',
        unit: '',
        fmt: (v) => v.toFixed(2),
        gateVal: null,
        gateLabel: '',
      }},
      topSharePct: {{
        label: 'Leading Author Poem Share (%)',
        short: 'Top Author %',
        unit: '%',
        fmt: (v) => v.toFixed(1) + '%',
        gateVal: 30.0,
        gateLabel: 'R2.3 Ceiling: Top Share ≤ 30%',
      }},
      evennessPct: {{
        label: 'Author Evenness (N_eff / Authors %)',
        short: 'Evenness %',
        unit: '%',
        fmt: (v) => v.toFixed(1) + '%',
        gateVal: null,
        gateLabel: '',
      }},
    }};

    function initCorpusAbNeffPlot() {{
      if (!neffInitialized) {{
        neffInitialized = true;
        document.addEventListener('keydown', (e) => {{
          if (e.key === 'Escape') hideNeffTooltip();
        }});
      }}
      renderNeffAll();
    }}

    function setNeffMetric(metric) {{
      neffState.metric = metric;
      syncNeffControls();
      renderNeffAll();
    }}

    function setNeffScope(scope) {{
      neffState.scope = scope;
      if (scope === 'periods_only' && neffState.selectedPeriod === CORPUS_AB_NEFF_DATA.overallKey) {{
        neffState.selectedPeriod = CORPUS_AB_NEFF_DATA.periods[0];
      }}
      syncNeffControls();
      renderNeffAll();
    }}

    function toggleNeffCorpus(cKey) {{
      if (neffState.corpora.has(cKey)) {{
        if (neffState.corpora.size === 1) return; // keep at least one corpus visible
        neffState.corpora.delete(cKey);
      }} else {{
        neffState.corpora.add(cKey);
      }}
      if (!neffState.corpora.has(neffState.selectedCorpus)) {{
        neffState.selectedCorpus = Array.from(neffState.corpora)[0];
      }}
      syncNeffControls();
      renderNeffAll();
    }}

    function toggleNeffGate() {{
      neffState.showGate = !neffState.showGate;
      syncNeffControls();
      renderNeffAll();
    }}

    function selectNeffCell(cKey, pKey) {{
      neffState.selectedCorpus = cKey;
      neffState.selectedPeriod = pKey;
      if (!neffState.corpora.has(cKey)) {{
        neffState.corpora.add(cKey);
        syncNeffControls();
      }}
      if (pKey === CORPUS_AB_NEFF_DATA.overallKey && neffState.scope === 'periods_only') {{
        neffState.scope = 'with_overall';
        syncNeffControls();
      }}
      renderNeffAll();
    }}

    function resetNeffControls() {{
      neffState.metric = 'neff';
      neffState.scope = 'with_overall';
      neffState.corpora = new Set(['A', 'B', 'Combined']);
      neffState.showGate = true;
      neffState.selectedCorpus = 'Combined';
      neffState.selectedPeriod = '1798–1839';
      syncNeffControls();
      renderNeffAll();
    }}

    function syncNeffControls() {{
      document.querySelectorAll('#panel-corpus_ab_neff [data-neff-metric]').forEach(b => {{
        const active = b.dataset.neffMetric === neffState.metric;
        b.classList.toggle('active', active);
        b.setAttribute('aria-pressed', String(active));
      }});
      document.querySelectorAll('#panel-corpus_ab_neff [data-neff-scope]').forEach(b => {{
        const active = b.dataset.neffScope === neffState.scope;
        b.classList.toggle('active', active);
        b.setAttribute('aria-pressed', String(active));
      }});
      document.querySelectorAll('#panel-corpus_ab_neff [data-neff-corpus]').forEach(b => {{
        const active = neffState.corpora.has(b.dataset.neffCorpus);
        b.classList.toggle('active', active);
        b.setAttribute('aria-pressed', String(active));
      }});
      const gateBtn = document.getElementById('neffGateBtn');
      if (gateBtn) {{
        gateBtn.classList.toggle('active', neffState.showGate);
        gateBtn.setAttribute('aria-pressed', String(neffState.showGate));
      }}
    }}

    function showNeffTooltip(evt, htmlContent) {{
      const tip = document.getElementById('neffTooltip');
      const stage = document.getElementById('neffChartStage');
      if (!tip || !stage) return;
      tip.innerHTML = htmlContent;
      tip.hidden = false;
      const rect = stage.getBoundingClientRect();
      const x = (evt && evt.clientX ? evt.clientX - rect.left : rect.width * 0.5) + 14;
      const y = (evt && evt.clientY ? evt.clientY - rect.top : rect.height * 0.35) - 10;
      const maxX = Math.max(8, rect.width - 320);
      const maxY = Math.max(8, rect.height - 165);
      tip.style.left = Math.min(Math.max(8, x), maxX) + 'px';
      tip.style.top = Math.min(Math.max(8, y), maxY) + 'px';
    }}

    function hideNeffTooltip() {{
      const tip = document.getElementById('neffTooltip');
      if (tip) tip.hidden = true;
    }}

    function renderNeffKpis() {{
      const el = document.getElementById('neffKpiStrip');
      if (!el) return;
      const cells = CORPUS_AB_NEFF_DATA.cells;
      const ovA = cells.A.Overall;
      const ovB = cells.B.Overall;
      const ovC = cells.Combined.Overall;
      const liftOv = ovA.neff > 0 ? (ovC.neff / ovA.neff) : 0;

      const cards = [
        {{
          lbl: 'Combined Overall N_eff',
          val: `${{ovC.neff.toFixed(2)}}`,
          sub: `A: ${{ovA.neff.toFixed(2)}} &bull; B: ${{ovB.neff.toFixed(2)}} (<span class="neff-pass">${{liftOv.toFixed(2)}}&times; vs A</span>)`,
        }},
      ];

      CORPUS_AB_NEFF_DATA.periods.forEach(pid => {{
        const cA = cells.A[pid];
        const cC = cells.Combined[pid];
        const pctGain = cA.neff > 0 ? ((cC.neff - cA.neff) / cA.neff * 100) : 0;
        const gateHtml = cC.gatePass
          ? '<span class="neff-pass">Gate PASS</span>'
          : '<span class="neff-warn">Below gate</span>';
        cards.push({{
          lbl: `${{pid}} (A &rarr; A+B)`,
          val: `${{cA.neff.toFixed(2)}} &rarr; ${{cC.neff.toFixed(2)}}`,
          sub: `+${{pctGain.toFixed(0)}}% &bull; Top: ${{cC.topSharePct.toFixed(1)}}% &bull; ${{gateHtml}}`,
        }});
      }});

      el.innerHTML = cards.map(c => `
        <div class="neff-kpi">
          <div class="neff-kpi-lbl">${{c.lbl}}</div>
          <div class="neff-kpi-val">${{c.val}}</div>
          <div class="neff-kpi-sub">${{c.sub}}</div>
        </div>
      `).join('');
    }}

    function renderNeffLegend() {{
      const el = document.getElementById('neffLegend');
      if (!el) return;
      const meta = NEFF_METRIC_META[neffState.metric];
      const items = CORPUS_AB_NEFF_DATA.corpora.map(c => {{
        const on = neffState.corpora.has(c.key);
        const ov = CORPUS_AB_NEFF_DATA.cells[c.key].Overall;
        return `<button type="button" class="neff-leg-item${{on ? '' : ' dimmed'}}" onclick="toggleNeffCorpus('${{c.key}}')">
          <span class="neff-swatch" style="background:${{c.color}};border:1px solid ${{c.stroke}};"></span>
          ${{c.label}} (${{ov.authors}} poets, ${{ov.poems.toLocaleString()}} poems)
        </button>`;
      }}).join('');
      const gateNote = (neffState.showGate && meta.gateVal !== null)
        ? `<span style="font-size:11px;color:#F472B6;margin-left:auto;font-weight:600;">--- ${{meta.gateLabel}}</span>`
        : '';
      el.innerHTML = items + gateNote;
    }}

    function renderNeffSvg() {{
      const svg = document.getElementById('neffChartSvg');
      if (!svg) return;
      hideNeffTooltip();

      const W = 880, H = 455;
      svg.setAttribute('viewBox', `0 0 ${{W}} ${{H}}`);
      const padL = 62, padR = 62, padT = 34, padB = 72;
      const plotW = W - padL - padR, plotH = H - padT - padB;

      const meta = NEFF_METRIC_META[neffState.metric];
      const groups = neffState.scope === 'with_overall'
        ? [...CORPUS_AB_NEFF_DATA.periods, CORPUS_AB_NEFF_DATA.overallKey]
        : [...CORPUS_AB_NEFF_DATA.periods];
      const activeCorpora = CORPUS_AB_NEFF_DATA.corpora.filter(c => neffState.corpora.has(c.key));

      let maxVal = meta.gateVal !== null && neffState.showGate ? meta.gateVal * 1.15 : 1;
      groups.forEach(gKey => {{
        activeCorpora.forEach(c => {{
          const v = CORPUS_AB_NEFF_DATA.cells[c.key][gKey][neffState.metric] || 0;
          if (v > maxVal) maxVal = v;
        }});
      }});
      let yMax;
      if (neffState.metric === 'evennessPct') {{
        yMax = 100;
      }} else if (neffState.metric === 'topSharePct') {{
        yMax = Math.min(100, Math.max(40, Math.ceil(maxVal * 1.15 / 10) * 10));
      }} else {{
        const step = maxVal > 40 ? 10 : 5;
        yMax = Math.max(10, Math.ceil(maxVal * 1.14 / step) * step);
      }}

      let out = `<title id="neffSvgTitle">${{meta.label}} by Period and Corpus</title>
        <desc id="neffSvgDesc">Grouped bar chart comparing ${{meta.label}} across Corpus A, Corpus B, and Combined A+B.</desc>`;

      // Horizontal gridlines
      const ticks = 5;
      for (let i = 0; i <= ticks; i++) {{
        const val = (yMax / ticks) * i;
        const y = padT + plotH - (val / yMax) * plotH;
        out += `<line x1="${{padL}}" x2="${{W - padR}}" y1="${{y.toFixed(1)}}" y2="${{y.toFixed(1)}}" stroke="rgba(148,163,184,0.16)" stroke-width="1"/>`;
        const lbl = meta.unit === '%' ? Math.round(val) + '%' : (Number.isInteger(val) ? String(val) : val.toFixed(1));
        out += `<text x="${{padL - 10}}" y="${{(y + 4).toFixed(1)}}" text-anchor="end" fill="#94A3B8" font-size="11">${{lbl}}</text>`;
      }}
      out += `<text x="17" y="${{padT + plotH / 2}}" transform="rotate(-90 17 ${{padT + plotH / 2}})" text-anchor="middle" fill="#94A3B8" font-size="11.5" font-weight="600">${{meta.label}}</text>`;

      // Group geometry (extra subtle visual separation before Overall if shown)
      const hasOverall = neffState.scope === 'with_overall';
      const sepGap = hasOverall ? 18 : 0;
      const grpW = (plotW - sepGap) / groups.length;

      if (hasOverall) {{
        const sepX = padL + grpW * CORPUS_AB_NEFF_DATA.periods.length + sepGap / 2;
        out += `<rect x="${{(sepX + 4).toFixed(1)}}" y="${{padT}}" width="${{(W - padR - sepX - 4).toFixed(1)}}" height="${{plotH}}" rx="6" fill="rgba(16, 185, 129, 0.05)"/>`;
        out += `<line x1="${{sepX.toFixed(1)}}" x2="${{sepX.toFixed(1)}}" y1="${{padT}}" y2="${{padT + plotH + 26}}" stroke="rgba(148, 163, 184, 0.35)" stroke-width="1" stroke-dasharray="4 4"/>`;
      }}

      // Reference Gate Line (draw dashed line behind bar labels, pill tag cleanly in right margin)
      if (neffState.showGate && meta.gateVal !== null && meta.gateVal <= yMax) {{
        const gy = padT + plotH - (meta.gateVal / yMax) * plotH;
        const shortGate = neffState.metric === 'topSharePct' ? '≤ 30%' : '≥ 8.0';
        out += `<line x1="${{padL}}" x2="${{W - padR}}" y1="${{gy.toFixed(1)}}" y2="${{gy.toFixed(1)}}" stroke="#F472B6" stroke-width="1.6" stroke-dasharray="6 4"/>`;
        out += `<rect x="${{(W - padR + 5).toFixed(1)}}" y="${{(gy - 9).toFixed(1)}}" width="50" height="18" rx="4" fill="rgba(15, 23, 42, 0.95)" stroke="#F472B6" stroke-width="1"/>`;
        out += `<text x="${{(W - padR + 30).toFixed(1)}}" y="${{(gy + 3.5).toFixed(1)}}" text-anchor="middle" fill="#FBCFE8" font-size="10" font-weight="700">${{shortGate}}</text>`;
      }}

      // Bars
      const nSeries = activeCorpora.length;
      const barGap = nSeries === 3 ? 6 : (nSeries === 2 ? 10 : 0);
      const maxGroupInner = Math.min(grpW * 0.78, 146);
      const barW = Math.min(48, (maxGroupInner - barGap * (nSeries - 1)) / nSeries);

      let labelsLayer = '';
      groups.forEach((gKey, gi) => {{
        const offset = (hasOverall && gKey === CORPUS_AB_NEFF_DATA.overallKey) ? sepGap : 0;
        const gx = padL + offset + grpW * (gi + 0.5);
        const totalBarsW = nSeries * barW + (nSeries - 1) * barGap;
        const startX = gx - totalBarsW / 2;

        // X-axis group label
        const isOv = gKey === CORPUS_AB_NEFF_DATA.overallKey;
        const isSelPeriod = neffState.selectedPeriod === gKey;
        out += `<text x="${{gx.toFixed(1)}}" y="${{padT + plotH + 24}}" text-anchor="middle" fill="${{isSelPeriod ? '#FBBF24' : (isOv ? '#6EE7B7' : '#F8FAFC')}}" font-size="12.5" font-weight="700">${{isOv ? 'Overall' : gKey}}</text>`;
        const combCell = CORPUS_AB_NEFF_DATA.cells.Combined[gKey];
        out += `<text x="${{gx.toFixed(1)}}" y="${{padT + plotH + 40}}" text-anchor="middle" fill="#64748B" font-size="10">${{isOv ? '1798–1929' : (combCell.authors + ' poets · ' + combCell.poems.toLocaleString() + ' poems')}}</text>`;
        if (isOv) {{
          out += `<text x="${{gx.toFixed(1)}}" y="${{padT + plotH + 53}}" text-anchor="middle" fill="#64748B" font-size="9.5">${{combCell.authors}} poets · ${{combCell.poems.toLocaleString()}} poems</text>`;
        }}

        activeCorpora.forEach((c, ci) => {{
          const cell = CORPUS_AB_NEFF_DATA.cells[c.key][gKey];
          const val = cell[neffState.metric] || 0;
          const bh = Math.max(2, (val / yMax) * plotH);
          const bx = startX + ci * (barW + barGap);
          const by = padT + plotH - bh;
          const isSel = neffState.selectedCorpus === c.key && neffState.selectedPeriod === gKey;
          const stroke = isSel ? '#FBBF24' : c.stroke;
          const sw = isSel ? 2.4 : 1;

          const gateStatus = cell.gatePass
            ? '<span style="color:#34D399;font-weight:700">PASS (N_eff ≥ 8 &amp; Top ≤ 30%)</span>'
            : '<span style="color:#FBBF24;font-weight:700">BELOW GATE</span>';
          const tipHtml = `<strong>${{c.label}} &bull; ${{isOv ? 'Overall (1798–1929)' : gKey}}</strong><br/>`
            + `N<sub>eff</sub> (1/HHI): <strong>${{cell.neff.toFixed(2)}}</strong> &bull; exp(H): <strong>${{cell.neffShannon.toFixed(2)}}</strong><br/>`
            + `HHI: ${{cell.hhi.toFixed(4)}} &bull; Evenness: ${{cell.evennessPct.toFixed(1)}}%<br/>`
            + `Poems: <strong>${{cell.poems.toLocaleString()}}</strong> &bull; Poets: <strong>${{cell.authors}}</strong> &bull; Books: <strong>${{cell.books}}</strong><br/>`
            + `Top Author: <strong>${{escapeHtml(cell.topAuthor)}}</strong> (${{cell.topSharePct.toFixed(1)}}%)<br/>`
            + `Diversity Gate: ${{gateStatus}}<br/>`
            + `<span style="color:#94A3B8">Click bar to inspect top authors</span>`;

          out += `<rect class="neff-bar" tabindex="0" role="button" x="${{bx.toFixed(1)}}" y="${{by.toFixed(1)}}" width="${{barW.toFixed(1)}}" height="${{bh.toFixed(1)}}" rx="4" fill="${{c.color}}" fill-opacity="${{isSel ? '1' : '0.88'}}" stroke="${{stroke}}" stroke-width="${{sw}}"
            aria-label="${{c.label}} ${{gKey}}: ${{meta.short}} ${{meta.fmt(val)}}"
            data-tip="${{escapeHtml(tipHtml)}}" data-corpus="${{c.key}}" data-period="${{gKey}}"/>`;

          // Value label on top of bar (rendered above gate line)
          const valLbl = meta.fmt(val);
          const lblY = Math.max(padT - 5, by - 6);
          labelsLayer += `<text x="${{(bx + barW / 2).toFixed(1)}}" y="${{lblY.toFixed(1)}}" text-anchor="middle" fill="${{isSel ? '#FEF08A' : c.stroke}}" font-size="${{nSeries === 3 ? '10' : '11'}}" font-weight="700" paint-order="stroke" stroke="rgba(15,23,42,0.85)" stroke-width="3">${{valLbl}}</text>`;
        }});
      }});

      out += labelsLayer;

      svg.innerHTML = out;
      svg.querySelectorAll('.neff-bar').forEach(node => {{
        const tip = node.getAttribute('data-tip');
        if (tip) {{
          node.addEventListener('mouseenter', (e) => showNeffTooltip(e, tip));
          node.addEventListener('mousemove', (e) => showNeffTooltip(e, tip));
          node.addEventListener('mouseleave', hideNeffTooltip);
          node.addEventListener('focus', (e) => showNeffTooltip(e, tip));
          node.addEventListener('blur', hideNeffTooltip);
        }}
        const activate = () => selectNeffCell(node.getAttribute('data-corpus'), node.getAttribute('data-period'));
        node.addEventListener('click', activate);
        node.addEventListener('keydown', (e) => {{
          if (e.key === 'Enter' || e.key === ' ') {{
            e.preventDefault();
            activate();
          }}
        }});
      }});
    }}

    function renderNeffSummaryTable() {{
      const wrap = document.getElementById('neffSummaryTable');
      if (!wrap) return;
      const meta = NEFF_METRIC_META[neffState.metric];
      const rows = [...CORPUS_AB_NEFF_DATA.periods, CORPUS_AB_NEFF_DATA.overallKey];
      const cells = CORPUS_AB_NEFF_DATA.cells;

      const body = rows.map(pKey => {{
        const cA = cells.A[pKey];
        const cB = cells.B[pKey];
        const cC = cells.Combined[pKey];
        const isOv = pKey === CORPUS_AB_NEFF_DATA.overallKey;
        const lift = cA.neff > 0 ? (cC.neff / cA.neff) : 0;
        const mkBtn = (cKey, cell, color) => {{
          const active = neffState.selectedCorpus === cKey && neffState.selectedPeriod === pKey;
          return `<button type="button" class="neff-cell-btn${{active ? ' active' : ''}}" style="color:${{color}};" onclick="selectNeffCell('${{cKey}}', '${{pKey}}')" title="Inspect ${{cKey}} · ${{pKey}}">${{meta.fmt(cell[neffState.metric])}}</button>`;
        }};
        const gateCell = cC.gatePass
          ? '<span class="neff-pass">PASS</span>'
          : '<span class="neff-warn">BELOW</span>';
        return `<tr class="${{isOv ? 'neff-row-overall' : ''}}">
          <td><strong>${{isOv ? 'Overall (1798–1929)' : pKey}}</strong></td>
          <td>${{mkBtn('A', cA, '#7DD3FC')}}</td>
          <td>${{mkBtn('B', cB, '#FCD34D')}}</td>
          <td>${{mkBtn('Combined', cC, '#6EE7B7')}}</td>
          <td>${{lift.toFixed(2)}}&times;</td>
          <td>${{escapeHtml(cC.topAuthor)}} (${{cC.topSharePct.toFixed(1)}}%)</td>
          <td>${{gateCell}}</td>
        </tr>`;
      }}).join('');

      wrap.innerHTML = `<table class="neff-table" aria-label="N_eff summary comparison table">
        <thead>
          <tr>
            <th>Period</th>
            <th>Corpus A</th>
            <th>Corpus B</th>
            <th>Combined (A+B)</th>
            <th>N_eff Lift (vs A)</th>
            <th>Combined Top Author</th>
            <th>Gate</th>
          </tr>
        </thead>
        <tbody>${{body}}</tbody>
      </table>`;
    }}

    function renderNeffInspector() {{
      const cKey = neffState.selectedCorpus;
      const pKey = neffState.selectedPeriod;
      const cell = CORPUS_AB_NEFF_DATA.cells[cKey][pKey];
      const corpusMeta = CORPUS_AB_NEFF_DATA.corpora.find(c => c.key === cKey);
      const isOv = pKey === CORPUS_AB_NEFF_DATA.overallKey;

      const titleEl = document.getElementById('neffInspTitle');
      const subEl = document.getElementById('neffInspSub');
      const statsEl = document.getElementById('neffInspStats');
      const listEl = document.getElementById('neffContribList');
      if (!titleEl || !statsEl || !listEl) return;

      titleEl.innerHTML = `<span style="color:${{corpusMeta.color}};">${{corpusMeta.label}}</span> &middot; ${{isOv ? 'Overall (1798–1929)' : pKey}}`;
      subEl.textContent = `${{cell.poems.toLocaleString()}} poems • ${{cell.authors}} distinct authors • ${{cell.books}} books`;

      const gateBadge = cell.gatePass
        ? '<span class="neff-pass">PASS (≥8 &amp; ≤30%)</span>'
        : '<span class="neff-warn">BELOW GATE</span>';

      statsEl.innerHTML = `
        <div class="neff-mini-stat"><div class="neff-mini-lbl">N_eff (1/HHI)</div><div class="neff-mini-val" style="color:${{corpusMeta.color}};">${{cell.neff.toFixed(2)}}</div></div>
        <div class="neff-mini-stat"><div class="neff-mini-lbl">Shannon exp(H)</div><div class="neff-mini-val">${{cell.neffShannon.toFixed(2)}}</div></div>
        <div class="neff-mini-stat"><div class="neff-mini-lbl">HHI / Evenness</div><div class="neff-mini-val">${{cell.hhi.toFixed(4)}} <span style="font-size:11px;color:#94A3B8;font-weight:500;">(${{cell.evennessPct.toFixed(0)}}%)</span></div></div>
        <div class="neff-mini-stat"><div class="neff-mini-lbl">R2.3 Gate</div><div class="neff-mini-val" style="font-size:12px;">${{gateBadge}}</div></div>
      `;

      const maxShare = Math.max(1, ...(cell.topContributors.map(x => x.sharePct)));
      listEl.innerHTML = cell.topContributors.map((item, idx) => {{
        const wPct = Math.max(3, (item.sharePct / maxShare) * 100);
        const srcPill = cKey === 'Combined' ? `<span class="neff-src-pill">${{item.source}}</span>` : '';
        return `<div class="neff-contrib-row">
          <div class="neff-contrib-top">
            <span class="neff-contrib-name">${{idx + 1}}. ${{escapeHtml(item.author)}} ${{srcPill}}</span>
            <span class="neff-contrib-share">${{item.sharePct.toFixed(1)}}%</span>
          </div>
          <div class="neff-contrib-bar-bg"><div class="neff-contrib-bar-fill" style="width:${{wPct.toFixed(1)}}%;background:${{corpusMeta.color}};"></div></div>
          <div class="neff-contrib-meta">
            <span>${{item.poems.toLocaleString()}} poems &bull; ${{item.books}} bk</span>
            <span>Cum: ${{item.cumSharePct.toFixed(1)}}%</span>
          </div>
        </div>`;
      }}).join('');
    }}

    function renderNeffAll() {{
      renderNeffKpis();
      renderNeffLegend();
      renderNeffSvg();
      renderNeffSummaryTable();
      renderNeffInspector();
      const status = document.getElementById('neffStatus');
      if (status) {{
        const cell = CORPUS_AB_NEFF_DATA.cells[neffState.selectedCorpus][neffState.selectedPeriod];
        status.textContent = `Showing ${{NEFF_METRIC_META[neffState.metric].short}}; inspecting ${{neffState.selectedCorpus}} ${{neffState.selectedPeriod}} (N_eff ${{cell.neff.toFixed(2)}}).`;
      }}
    }}

    function downloadNeffSvg() {{
      const svg = document.getElementById('neffChartSvg');
      if (!svg) return;
      const clone = svg.cloneNode(true);
      clone.setAttribute('xmlns', 'http://www.w3.org/2000/svg');
      const bg = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
      bg.setAttribute('width', '100%');
      bg.setAttribute('height', '100%');
      bg.setAttribute('fill', '#0B1220');
      clone.insertBefore(bg, clone.firstChild);
      const blob = new Blob([clone.outerHTML], {{ type: 'image/svg+xml;charset=utf-8' }});
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `corpus_ab_neff_${{neffState.metric}}.svg`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    }}
    /* END CORPUS_AB_NEFF SCRIPT */
"""


def sync_gallery_counts(html: str) -> str:
    pills = re.findall(r'<button class="gallery-pill[^"]*"[^>]*data-pipeline="([^"]+)"', html)
    total = len(pills)
    diag = sum(1 for p in pills if p == "diagnostics")
    html = re.sub(
        r'Visual Analytics Gallery <span class="badge">\d+ Visualizations</span>',
        f'Visual Analytics Gallery <span class="badge">{total} Visualizations</span>',
        html,
        count=1,
    )
    html = re.sub(r"All Visualizations \(\d+\)", f"All Visualizations ({total})", html, count=1)
    html = re.sub(r"📊 Corpus Diagnostics \(\d+\)", f"📊 Corpus Diagnostics ({diag})", html, count=1)
    return html


def inject_into_html(path: Path, data: dict) -> None:
    html = path.read_text(encoding="utf-8")

    # 1. CSS block (idempotent)
    css_start, css_end = "    /* BEGIN CORPUS_AB_NEFF STYLES */", "    /* END CORPUS_AB_NEFF STYLES */"
    if css_start in html and css_end in html:
        s = html.index(css_start)
        e = html.index(css_end, s) + len(css_end)
        html = html[:s] + CSS_BLOCK.rstrip("\n") + html[e:]
    else:
        anchor = "    /* END CORPUS_AB_POETS STYLES */"
        assert html.count(anchor) == 1, f"CSS anchor not unique in {path}"
        html = html.replace(anchor, anchor + "\n\n" + CSS_BLOCK.rstrip("\n"), 1)

    # 2. Gallery pill (idempotent)
    pill_start, pill_end = "          <!-- BEGIN CORPUS_AB_NEFF PILL -->", "          <!-- END CORPUS_AB_NEFF PILL -->"
    if pill_start in html and pill_end in html:
        s = html.index(pill_start)
        e = html.index(pill_end, s) + len(pill_end)
        html = html[:s] + PILL_HTML.rstrip("\n") + html[e:]
    else:
        anchor = "          <!-- END CORPUS_AB_POETS PILL -->"
        assert html.count(anchor) == 1, f"Pill anchor not unique in {path}"
        html = html.replace(anchor, anchor + "\n\n" + PILL_HTML.rstrip("\n"), 1)

    # 3. Panel HTML (idempotent)
    panel_html = build_panel_html(data)
    pan_start, pan_end = "          <!-- BEGIN CORPUS_AB_NEFF PANEL -->", "          <!-- END CORPUS_AB_NEFF PANEL -->"
    if pan_start in html and pan_end in html:
        s = html.index(pan_start)
        e = html.index(pan_end, s) + len(pan_end)
        html = html[:s] + panel_html.rstrip("\n") + html[e:]
    else:
        anchor = "          <!-- END CORPUS_AB_POETS PANEL -->"
        assert html.count(anchor) == 1, f"Panel anchor not unique in {path}"
        html = html.replace(anchor, anchor + "\n\n" + panel_html.rstrip("\n"), 1)

    # 4. JS block (idempotent)
    js_block = build_js_block(data)
    js_start, js_end = "    /* BEGIN CORPUS_AB_NEFF SCRIPT */", "    /* END CORPUS_AB_NEFF SCRIPT */"
    if js_start in html and js_end in html:
        s = html.index(js_start)
        e = html.index(js_end, s) + len(js_end)
        html = html[:s] + js_block.rstrip("\n") + html[e:]
    else:
        anchor = "    /* END CORPUS_AB_POETS SCRIPT */"
        assert html.count(anchor) == 1, f"JS anchor not unique in {path}"
        html = html.replace(anchor, anchor + "\n\n" + js_block.rstrip("\n"), 1)

    # 5. Hook switchGalleryTab (idempotent)
    hook_needle = "} else if (panelKey === 'corpus_ab_neff') {"
    if hook_needle not in html:
        anchor = "} else if (panelKey === 'corpus_ab_poets') {\n            initCorpusAbPoetsPlot();"
        replacement = (
            "} else if (panelKey === 'corpus_ab_poets') {\n"
            "            initCorpusAbPoetsPlot();\n"
            "          } else if (panelKey === 'corpus_ab_neff') {\n"
            "            initCorpusAbNeffPlot();"
        )
        assert html.count(anchor) == 1, f"switchGalleryTab anchor not unique in {path}"
        html = html.replace(anchor, replacement, 1)

    html = sync_gallery_counts(html)
    path.write_text(html, encoding="utf-8")
    ov_a = data["cells"]["A"]["Overall"]["neff"]
    ov_b = data["cells"]["B"]["Overall"]["neff"]
    ov_c = data["cells"]["Combined"]["Overall"]["neff"]
    print(
        f"Updated {path.relative_to(ROOT)} with Effective Authors N_eff chart "
        f"(Overall N_eff: A={ov_a}, B={ov_b}, Combined={ov_c})."
    )


def main() -> None:
    data = build_neff_data()
    for target in TARGETS:
        inject_into_html(target, data)


if __name__ == "__main__":
    main()
