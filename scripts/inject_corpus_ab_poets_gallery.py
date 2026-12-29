#!/usr/bin/env python3
"""Build and inject the interactive Corpus A & Corpus B Poets Explorer into the Visual Analytics Gallery."""
from __future__ import annotations

import json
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


def to_period(year: int) -> str:
    if year <= 1839:
        return "1798–1839"
    if year <= 1869:
        return "1840–1869"
    if year <= 1899:
        return "1870–1899"
    return "1900–1929"


def normalize_sex(raw: str) -> str:
    s = str(raw).strip().lower()
    if s == "male":
        return "Male"
    if s == "female":
        return "Female"
    if "male" in s and "female" in s:
        return "Mixed"
    return "Unknown"


def build_poets_data() -> dict:
    records = []
    country_counts: dict[str, int] = {}

    for corpus_label, pq_path in [("A", PARQUET_A), ("B", PARQUET_B)]:
        df = pd.read_parquet(pq_path)
        df["year_int"] = df["year"].astype(int)
        df["period"] = df["year_int"].map(to_period)

        for author, grp in df.groupby("author", sort=True):
            first = grp.iloc[0]
            sex = normalize_sex(first["sex"])
            country_raw = str(first["country"]).strip()
            countries = [c.strip() for c in country_raw.split("/") if c.strip()]
            for c in countries:
                country_counts[c] = country_counts.get(c, 0) + 1

            norton = int(first["norton_5th_poems"])
            is_canon = norton >= 3
            birth = int(first["birth"]) if pd.notna(first["birth"]) else None
            death = int(first["death"]) if pd.notna(first["death"]) else None

            books_by_period: dict[str, int] = {}
            poems_by_period: dict[str, int] = {}
            for pid in PERIODS:
                sub = grp[grp["period"] == pid]
                if len(sub) > 0:
                    books_by_period[pid] = int(sub["gutenberg_id"].nunique())
                    poems_by_period[pid] = int(len(sub))

            # Primary period: period with most books, tie-broken by most poems, then earliest period
            best_pid = PERIODS[0]
            best_score = (-1, -1, -99)
            for idx, pid in enumerate(PERIODS):
                sc = (books_by_period.get(pid, 0), poems_by_period.get(pid, 0), -idx)
                if sc > best_score:
                    best_score = sc
                    best_pid = pid

            years = grp["year_int"]
            records.append({
                "corpus": corpus_label,
                "author": str(author),
                "birth": birth,
                "death": death,
                "sex": sex,
                "country": country_raw,
                "countries": countries,
                "nortonPoems": norton,
                "isCanon": is_canon,
                "canonLabel": "Canon" if is_canon else "Outside Canon",
                "bookCount": int(grp["gutenberg_id"].nunique()),
                "poemCount": int(len(grp)),
                "minYear": int(years.min()),
                "maxYear": int(years.max()),
                "repYear": round(float(years.median()), 1),
                "primaryPeriod": best_pid,
                "activePeriods": [pid for pid in PERIODS if pid in books_by_period],
                "booksByPeriod": books_by_period,
                "poemsByPeriod": poems_by_period,
            })

    sorted_countries = sorted(country_counts.keys(), key=lambda c: (-country_counts[c], c))
    return {
        "periods": list(PERIODS),
        "countries": [{"name": c, "count": country_counts[c]} for c in sorted_countries],
        "poets": records,
    }


CSS_BLOCK = """    /* BEGIN CORPUS_AB_POETS STYLES */
    .cab-controls {
      display: flex;
      flex-direction: column;
      gap: 10px;
      margin: 14px 0;
      padding: 12px 14px;
      background: rgba(15, 23, 42, 0.72);
      border: 1px solid rgba(56, 189, 248, 0.22);
      border-radius: 10px;
    }
    .cab-ctrl-row {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 10px 14px;
    }
    .cab-ctrl-group {
      display: inline-flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 5px;
    }
    .cab-ctrl-lbl {
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 0.04em;
      text-transform: uppercase;
      color: #94A3B8;
      margin-right: 3px;
    }
    .cab-seg, .cab-chip {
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
    .cab-chip { border-radius: 999px; }
    .cab-seg:hover, .cab-chip:hover {
      border-color: rgba(56, 189, 248, 0.65);
      color: #FFFFFF;
    }
    .cab-seg:focus-visible, .cab-chip:focus-visible, .cab-select:focus-visible, .cab-search:focus-visible {
      outline: 2px solid #38BDF8;
      outline-offset: 2px;
    }
    .cab-seg.active, .cab-chip.active {
      background: rgba(56, 189, 248, 0.22);
      border-color: #38BDF8;
      color: #FFFFFF;
      font-weight: 650;
    }
    .cab-chip.chip-corpus-a.active { background: rgba(56, 189, 248, 0.28); border-color: #38BDF8; }
    .cab-chip.chip-corpus-b.active { background: rgba(245, 158, 11, 0.28); border-color: #F59E0B; color: #FEF3C7; }
    .cab-chip.chip-male.active { background: rgba(56, 189, 248, 0.25); border-color: #38BDF8; }
    .cab-chip.chip-female.active { background: rgba(244, 114, 182, 0.25); border-color: #F472B6; }
    .cab-chip.chip-mixed.active { background: rgba(167, 139, 250, 0.25); border-color: #A78BFA; }
    .cab-chip.chip-canon.active { background: rgba(16, 185, 129, 0.24); border-color: #34D399; }
    .cab-chip.chip-out.active { background: rgba(148, 163, 184, 0.26); border-color: #CBD5E1; }
    .cab-chip.chip-country.active { background: rgba(245, 158, 11, 0.24); border-color: #FBBF24; color: #FEF3C7; }
    .cab-country-count { font-weight: 600; color: #38BDF8; text-transform: none; letter-spacing: 0; }
    .cab-select, .cab-search {
      background: rgba(15, 23, 42, 0.92);
      color: #F8FAFC;
      border: 1px solid rgba(148, 163, 184, 0.35);
      border-radius: 6px;
      padding: 5px 9px;
      font-size: 11.5px;
    }
    .cab-kpi-strip {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(145px, 1fr));
      gap: 10px;
      margin: 0 0 14px;
    }
    .cab-kpi {
      background: rgba(19, 30, 51, 0.85);
      border: 1px solid rgba(148, 163, 184, 0.18);
      border-radius: 8px;
      padding: 10px 12px;
    }
    .cab-kpi-lbl { font-size: 10.5px; text-transform: uppercase; letter-spacing: 0.05em; color: #94A3B8; font-weight: 600; }
    .cab-kpi-val { font-size: 20px; font-weight: 750; color: #F8FAFC; margin-top: 2px; line-height: 1.2; }
    .cab-kpi-sub { font-size: 11px; color: #94A3B8; margin-top: 2px; }
    .cab-layout {
      display: grid;
      grid-template-columns: minmax(0, 1.85fr) minmax(290px, 1fr);
      gap: 14px;
      align-items: start;
    }
    @media (max-width: 1060px) {
      .cab-layout { grid-template-columns: 1fr; }
    }
    .cab-chart-card {
      background: rgba(15, 23, 42, 0.8);
      border: 1px solid rgba(148, 163, 184, 0.18);
      border-radius: 10px;
      padding: 14px;
      min-width: 0;
    }
    .cab-legend {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-bottom: 10px;
      align-items: center;
    }
    .cab-leg-btn {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 4px 9px;
      border-radius: 999px;
      border: 1px solid rgba(148, 163, 184, 0.25);
      background: rgba(30, 41, 59, 0.65);
      color: #CBD5E1;
      font-size: 11px;
      cursor: pointer;
    }
    .cab-leg-btn:hover { border-color: #38BDF8; color: #FFFFFF; }
    .cab-leg-btn.active { border-color: #FBBF24; background: rgba(245, 158, 11, 0.2); color: #FFFFFF; font-weight: 600; }
    .cab-leg-btn.dimmed { opacity: 0.42; }
    .cab-swatch { width: 12px; height: 12px; border-radius: 3px; display: inline-block; flex-shrink: 0; }
    .cab-sw-a { background: #38BDF8; border: 1px solid #BAE6FD; }
    .cab-sw-b { background: #F59E0B; border: 1px solid #FDE68A; }
    .cab-sw-mixed { background: #A78BFA; border: 1px solid #DDD6FE; }
    .cab-stage { position: relative; width: 100%; }
    #cabPoetsSvg { width: 100%; height: auto; display: block; user-select: none; }
    .cab-mark { cursor: pointer; transition: opacity 0.15s ease, filter 0.15s ease; }
    .cab-mark:hover, .cab-mark:focus-visible { filter: brightness(1.18) drop-shadow(0 0 6px rgba(255,255,255,0.35)); outline: none; }
    .cab-tooltip {
      position: absolute;
      z-index: 30;
      pointer-events: none;
      max-width: 300px;
      background: rgba(9, 13, 24, 0.97);
      border: 1px solid rgba(56, 189, 248, 0.55);
      border-radius: 8px;
      padding: 10px 12px;
      box-shadow: 0 12px 30px rgba(0,0,0,0.55);
      color: #E2E8F0;
      font-size: 11.5px;
      line-height: 1.45;
    }
    .cab-footnote { font-size: 11.5px; color: #94A3B8; margin-top: 10px; line-height: 1.5; }
    .cab-roster {
      background: rgba(15, 23, 42, 0.8);
      border: 1px solid rgba(148, 163, 184, 0.18);
      border-radius: 10px;
      padding: 12px;
      display: flex;
      flex-direction: column;
      gap: 10px;
      max-height: 620px;
    }
    .cab-roster-hdr { display: flex; justify-content: space-between; align-items: flex-start; gap: 8px; flex-wrap: wrap; }
    .cab-roster-title { font-size: 13.5px; font-weight: 700; color: #F8FAFC; }
    .cab-roster-sub { font-size: 11px; color: #94A3B8; margin-top: 2px; }
    .cab-roster-tools { display: flex; gap: 6px; width: 100%; }
    .cab-roster-tools .cab-search { flex: 1 1 120px; min-width: 0; }
    .cab-roster-list { overflow-y: auto; display: flex; flex-direction: column; gap: 6px; padding-right: 4px; }
    .cab-poet-row {
      width: 100%;
      text-align: left;
      background: rgba(30, 41, 59, 0.65);
      border: 1px solid rgba(148, 163, 184, 0.18);
      border-radius: 8px;
      padding: 8px 10px;
      color: #E2E8F0;
      cursor: pointer;
      font: inherit;
    }
    .cab-poet-row:hover { border-color: rgba(56, 189, 248, 0.55); background: rgba(30, 41, 59, 0.92); }
    .cab-poet-row.selected { border-color: #FBBF24; background: rgba(245, 158, 11, 0.14); }
    .cab-poet-top { display: flex; justify-content: space-between; align-items: center; gap: 6px; }
    .cab-poet-name { font-size: 12.5px; font-weight: 650; color: #F8FAFC; }
    .cab-badge {
      display: inline-block;
      padding: 1px 6px;
      border-radius: 999px;
      font-size: 10px;
      font-weight: 700;
      white-space: nowrap;
    }
    .cab-badge-a { background: rgba(56, 189, 248, 0.2); color: #7DD3FC; border: 1px solid rgba(56, 189, 248, 0.45); }
    .cab-badge-b { background: rgba(245, 158, 11, 0.2); color: #FCD34D; border: 1px solid rgba(245, 158, 11, 0.45); }
    .cab-badge-canon { background: rgba(16, 185, 129, 0.18); color: #6EE7B7; border: 1px solid rgba(16, 185, 129, 0.4); }
    .cab-badge-out { background: rgba(148, 163, 184, 0.14); color: #CBD5E1; border: 1px solid rgba(148, 163, 184, 0.3); }
    .cab-poet-meta { font-size: 11px; color: #94A3B8; margin-top: 3px; display: flex; flex-wrap: wrap; gap: 4px 8px; }
    /* END CORPUS_AB_POETS STYLES */
"""

PILL_HTML = """          <!-- BEGIN CORPUS_AB_POETS PILL -->
          <button class="gallery-pill" data-key="corpus_ab_poets" data-pipeline="diagnostics" onclick="switchGalleryTab('corpus_ab_poets', this)">
            <span class="gallery-pill-pipeline-badge diagnostics">📊 Corpus Diagnostics</span>
            <span class="gallery-pill-title">Corpus A &amp; B Poets (Period, Sex, Canon &amp; Country)</span>
          </button>
          <!-- END CORPUS_AB_POETS PILL -->
"""


def build_panel_html(data: dict) -> str:
    poets_a = [p for p in data["poets"] if p["corpus"] == "A"]
    poets_b = [p for p in data["poets"] if p["corpus"] == "B"]
    n_poets_a, n_books_a, n_poems_a = len(poets_a), sum(p["bookCount"] for p in poets_a), sum(p["poemCount"] for p in poets_a)
    n_poets_b, n_books_b, n_poems_b = len(poets_b), sum(p["bookCount"] for p in poets_b), sum(p["poemCount"] for p in poets_b)
    n_poets_tot = n_poets_a + n_poets_b
    n_books_tot = n_books_a + n_books_b
    n_poems_tot = n_poems_a + n_poems_b

    country_chips = [
        '<button type="button" class="cab-chip active" data-cab-country="All" aria-pressed="true" onclick="clearCabCountries()">All Countries</button>'
    ]
    for item in data["countries"]:
        name = item["name"]
        cnt = item["count"]
        safe_js = name.replace("\\", "\\\\").replace("'", "\\'")
        country_chips.append(
            f'<button type="button" class="cab-chip chip-country" data-cab-country="{name}" aria-pressed="false" onclick="toggleCabCountry(\'{safe_js}\')">{name} ({cnt})</button>'
        )
    country_chips_html = "\n                  ".join(country_chips)

    return f"""          <!-- BEGIN CORPUS_AB_POETS PANEL -->
          <div id="panel-corpus_ab_poets" class="gallery-svg-panel" data-pipeline="diagnostics" style="display: none;">
            <div class="panel-header">
              <div>
                <div class="gallery-pipeline-provenance diagnostics">
                  <span class="provenance-pill">📊 Corpus Diagnostics</span>
                  <span class="provenance-text"><strong>Pipeline Derivation:</strong> Enriched Corpus A (all_poems.parquet, 89 poets / 166 books) &amp; Corpus B (corpus_b_poems.parquet, 121 poets / 134 books) &times; Norton 5th Ed.</span>
                  <button class="provenance-jump-btn" onclick="navigateToPipeline('diagnostics')" title="Inspect pipeline architecture &amp; mathematical derivations">
                    View Methodology &amp; Derivations &rarr;
                  </button>
                </div>
                <h3>Corpus A &amp; Corpus B Poets Explorer (Period, Sex, Canon &amp; Country)</h3>
                <p>Interactive cross-corpus comparison of <strong>Corpus A</strong> ({n_poets_a} poets, {n_books_a} books, {n_poems_a:,} poems) and <strong>Corpus B</strong> ({n_poets_b} poets, {n_books_b} books, {n_poems_b:,} poems). Filter by Corpus, Historical Period, Sex, Canon vs. Outside Canon (Norton &ge; 3 vs. &lt; 3), and multi-select Countries, and switch between Period Comparison, Country Breakdown, and Poet Timeline Scatter views.</p>
              </div>
              <div class="panel-actions">
                <div class="zoom-toolbar">
                  <button type="button" class="zoom-btn" onclick="resetCabFilters()" title="Reset all filters and selections">↺ Reset</button>
                  <button type="button" class="zoom-btn" onclick="downloadCabSvg()" title="Download current interactive chart as SVG">💾 SVG</button>
                </div>
              </div>
            </div>

            <div class="cab-controls" aria-label="Corpus A and B poets chart controls">
              <div class="cab-ctrl-row">
                <div class="cab-ctrl-group" role="group" aria-label="Chart view">
                  <span class="cab-ctrl-lbl">View:</span>
                  <button type="button" class="cab-seg active" data-cab-view="period" aria-pressed="true" onclick="setCabView('period', this)">By Period (A vs B)</button>
                  <button type="button" class="cab-seg" data-cab-view="country" aria-pressed="false" onclick="setCabView('country', this)">By Country (A vs B)</button>
                  <button type="button" class="cab-seg" data-cab-view="scatter" aria-pressed="false" onclick="setCabView('scatter', this)">Timeline Scatter</button>
                </div>
                <div class="cab-ctrl-group" id="cabMetricGroup" role="group" aria-label="Metric">
                  <span class="cab-ctrl-lbl">Metric:</span>
                  <button type="button" class="cab-seg active" data-cab-metric="poets" aria-pressed="true" onclick="setCabMetric('poets', this)">Poets</button>
                  <button type="button" class="cab-seg" data-cab-metric="books" aria-pressed="false" onclick="setCabMetric('books', this)">Books</button>
                  <button type="button" class="cab-seg" data-cab-metric="poems" aria-pressed="false" onclick="setCabMetric('poems', this)">Poems</button>
                </div>
                <div class="cab-ctrl-group" id="cabScaleGroup" role="group" aria-label="Scale">
                  <span class="cab-ctrl-lbl">Scale:</span>
                  <button type="button" class="cab-seg active" data-cab-scale="count" aria-pressed="true" onclick="setCabScale('count', this)">Counts</button>
                  <button type="button" class="cab-seg" data-cab-scale="share" aria-pressed="false" onclick="setCabScale('share', this)">% Share</button>
                </div>
              </div>

              <div class="cab-ctrl-row">
                <div class="cab-ctrl-group" role="group" aria-label="Filter by Corpus">
                  <span class="cab-ctrl-lbl">Corpus:</span>
                  <button type="button" class="cab-chip active" data-cab-corpus="All" aria-pressed="true" onclick="setCabFilter('corpus', 'All', this)">All (A + B)</button>
                  <button type="button" class="cab-chip chip-corpus-a" data-cab-corpus="A" aria-pressed="false" onclick="setCabFilter('corpus', 'A', this)">Corpus A</button>
                  <button type="button" class="cab-chip chip-corpus-b" data-cab-corpus="B" aria-pressed="false" onclick="setCabFilter('corpus', 'B', this)">Corpus B</button>
                </div>
                <div class="cab-ctrl-group" role="group" aria-label="Filter by Period">
                  <span class="cab-ctrl-lbl">Period:</span>
                  <button type="button" class="cab-chip active" data-cab-period="All" aria-pressed="true" onclick="setCabFilter('period', 'All', this)">All Periods</button>
                  <button type="button" class="cab-chip" data-cab-period="1798–1839" aria-pressed="false" onclick="setCabFilter('period', '1798–1839', this)">1798–1839</button>
                  <button type="button" class="cab-chip" data-cab-period="1840–1869" aria-pressed="false" onclick="setCabFilter('period', '1840–1869', this)">1840–1869</button>
                  <button type="button" class="cab-chip" data-cab-period="1870–1899" aria-pressed="false" onclick="setCabFilter('period', '1870–1899', this)">1870–1899</button>
                  <button type="button" class="cab-chip" data-cab-period="1900–1929" aria-pressed="false" onclick="setCabFilter('period', '1900–1929', this)">1900–1929</button>
                </div>
              </div>

              <div class="cab-ctrl-row">
                <div class="cab-ctrl-group" role="group" aria-label="Filter by Sex">
                  <span class="cab-ctrl-lbl">Sex:</span>
                  <button type="button" class="cab-chip active" data-cab-sex="All" aria-pressed="true" onclick="setCabFilter('sex', 'All', this)">All</button>
                  <button type="button" class="cab-chip chip-male" data-cab-sex="Male" aria-pressed="false" onclick="setCabFilter('sex', 'Male', this)">Male</button>
                  <button type="button" class="cab-chip chip-female" data-cab-sex="Female" aria-pressed="false" onclick="setCabFilter('sex', 'Female', this)">Female</button>
                  <button type="button" class="cab-chip chip-mixed" data-cab-sex="Mixed" aria-pressed="false" onclick="setCabFilter('sex', 'Mixed', this)" title="Mixed-sex co-authored volume (Charles Lamb and Mary Lamb)">Mixed</button>
                </div>
                <div class="cab-ctrl-group" role="group" aria-label="Filter by Canon status">
                  <span class="cab-ctrl-lbl">Canon:</span>
                  <button type="button" class="cab-chip active" data-cab-canon="All" aria-pressed="true" onclick="setCabFilter('canon', 'All', this)">All</button>
                  <button type="button" class="cab-chip chip-canon" data-cab-canon="Canon" aria-pressed="false" onclick="setCabFilter('canon', 'Canon', this)">Canon (&ge; 3)</button>
                  <button type="button" class="cab-chip chip-out" data-cab-canon="Outside Canon" aria-pressed="false" onclick="setCabFilter('canon', 'Outside Canon', this)">Outside Canon (&lt; 3)</button>
                </div>
              </div>

              <div class="cab-ctrl-row">
                <div class="cab-ctrl-group" role="group" aria-label="Filter by Country (multi-select)">
                  <span class="cab-ctrl-lbl">Country <span id="cabCountryCount" class="cab-country-count">(multi-select)</span>:</span>
                  {country_chips_html}
                </div>
              </div>
            </div>

            <div class="cab-kpi-strip" id="cabKpiStrip"></div>

            <div class="cab-layout">
              <div class="cab-chart-card">
                <div class="cab-legend" id="cabLegend" aria-label="Interactive chart legend"></div>
                <div class="cab-stage" id="cabChartStage">
                  <svg id="cabPoetsSvg" viewBox="0 0 880 470" role="img" aria-labelledby="cabSvgTitle cabSvgDesc">
                    <title id="cabSvgTitle">Corpus A and Corpus B Poets by Period, Sex, Canon Status, and Country</title>
                    <desc id="cabSvgDesc">Interactive chart comparing Corpus A (89 poets) and Corpus B (121 poets) filterable by historical period, sex, Norton Anthology canon status, and multi-select country.</desc>
                  </svg>
                  <div id="cabTooltip" class="cab-tooltip" role="tooltip" hidden></div>
                </div>
                <div class="cab-footnote" id="cabFootnote">
                  Click any bar segment, country bar, or scatter point to filter and inspect matching poets. Select multiple country chips (or click multiple bars in Country view) to combine countries. Solid fills denote Canon (&ge; 3 poems in Norton 5th ed.); hatched/ringed fills denote Outside Canon (&lt; 3 poems). Dual-country poets match any selected constituent country.
                </div>
              </div>

              <aside class="cab-roster" aria-label="Matching Corpus A and B poets roster">
                <div class="cab-roster-hdr">
                  <div>
                    <div class="cab-roster-title" id="cabRosterTitle">All Corpus A &amp; B Poets</div>
                    <div class="cab-roster-sub" id="cabRosterSub">{n_poets_tot} poet records &bull; {n_books_tot} books &bull; {n_poems_tot:,} poems</div>
                  </div>
                </div>
                <div class="cab-roster-tools">
                  <input type="search" id="cabRosterSearch" class="cab-search" placeholder="Filter by poet or country..." aria-label="Search matching poets" oninput="renderCabRoster()" />
                  <select id="cabRosterSort" class="cab-select" aria-label="Sort matching poets" onchange="renderCabRoster()">
                    <option value="norton_desc">Norton Poems ↓</option>
                    <option value="year_asc">Year ↑</option>
                    <option value="corpus_asc">Corpus A → B</option>
                    <option value="books_desc">Books ↓</option>
                    <option value="poems_desc">Poems ↓</option>
                    <option value="name_asc">Author A–Z</option>
                  </select>
                </div>
                <div class="cab-roster-list" id="cabRosterList"></div>
              </aside>
            </div>
            <div id="cabStatus" class="sr-only" role="status" aria-live="polite"></div>
          </div>
          <!-- END CORPUS_AB_POETS PANEL -->
"""


def build_js_block(data: dict) -> str:
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    payload = payload.replace("</", "<\\/")
    return f"""    /* BEGIN CORPUS_AB_POETS SCRIPT */
    const CORPUS_AB_POETS_DATA = {payload};
    let cabInitialized = false;
    const cabState = {{
      view: 'period',      // 'period' | 'country' | 'scatter'
      metric: 'poets',     // 'poets' | 'books' | 'poems'
      scale: 'count',      // 'count' | 'share'
      corpus: 'All',       // 'All' | 'A' | 'B'
      period: 'All',       // 'All' | period id
      sex: 'All',          // 'All' | 'Male' | 'Female' | 'Mixed'
      canon: 'All',        // 'All' | 'Canon' | 'Outside Canon'
      countries: new Set(), // empty = All Countries; otherwise multi-selected country names
      selectedKey: null,   // 'A::Author' | 'B::Author'
    }};

    const CAB_SLICE_ORDER = [
      {{ key: 'Male|Canon',          sex: 'Male',   canon: 'Canon',         label: 'Male · Canon (≥3)',         fill: '#38BDF8', stroke: '#BAE6FD', pattern: null }},
      {{ key: 'Male|Outside Canon',  sex: 'Male',   canon: 'Outside Canon', label: 'Male · Outside Canon (<3)', fill: 'url(#cabHatchMale)',   stroke: '#60A5FA', pattern: 'cabHatchMale' }},
      {{ key: 'Female|Canon',        sex: 'Female', canon: 'Canon',         label: 'Female · Canon (≥3)',       fill: '#F472B6', stroke: '#FBCFE8', pattern: null }},
      {{ key: 'Female|Outside Canon',sex: 'Female', canon: 'Outside Canon', label: 'Female · Outside Canon (<3)',fill: 'url(#cabHatchFemale)', stroke: '#F472B6', pattern: 'cabHatchFemale' }},
      {{ key: 'Mixed|Outside Canon', sex: 'Mixed',  canon: 'Outside Canon', label: 'Mixed · Outside Canon',     fill: 'url(#cabHatchMixed)',  stroke: '#C4B5FD', pattern: 'cabHatchMixed' }},
    ];

    function initCorpusAbPoetsPlot() {{
      if (!cabInitialized) {{
        cabInitialized = true;
        document.addEventListener('keydown', (e) => {{
          if (e.key === 'Escape') hideCabTooltip();
        }});
      }}
      renderCabAll();
    }}

    function cabMatchesFilters(p, ignore) {{
      const ig = ignore || {{}};
      if (!ig.corpus && cabState.corpus !== 'All' && p.corpus !== cabState.corpus) return false;
      if (!ig.period && cabState.period !== 'All' && p.primaryPeriod !== cabState.period) return false;
      if (!ig.sex && cabState.sex !== 'All' && p.sex !== cabState.sex) return false;
      if (!ig.canon && cabState.canon !== 'All' && p.canonLabel !== cabState.canon) return false;
      if (!ig.country && cabState.countries.size > 0) {{
        const pc = p.countries || [];
        if (!pc.some(c => cabState.countries.has(c))) return false;
      }}
      return true;
    }}

    function cabMetricValue(p) {{
      if (cabState.metric === 'books') return p.bookCount;
      if (cabState.metric === 'poems') return p.poemCount;
      return 1;
    }}

    function cabMetricUnit() {{
      if (cabState.metric === 'books') return 'books';
      if (cabState.metric === 'poems') return 'poems';
      return 'poets';
    }}

    function setCabView(view, btn) {{
      cabState.view = view;
      document.querySelectorAll('#panel-corpus_ab_poets [data-cab-view]').forEach(b => {{
        const active = b.dataset.cabView === view;
        b.classList.toggle('active', active);
        b.setAttribute('aria-pressed', String(active));
      }});
      const mGrp = document.getElementById('cabMetricGroup');
      const sGrp = document.getElementById('cabScaleGroup');
      if (mGrp) mGrp.style.display = view === 'scatter' ? 'none' : 'inline-flex';
      if (sGrp) sGrp.style.display = view === 'scatter' ? 'none' : 'inline-flex';
      renderCabAll();
    }}

    function setCabMetric(metric, btn) {{
      cabState.metric = metric;
      document.querySelectorAll('#panel-corpus_ab_poets [data-cab-metric]').forEach(b => {{
        const active = b.dataset.cabMetric === metric;
        b.classList.toggle('active', active);
        b.setAttribute('aria-pressed', String(active));
      }});
      renderCabAll();
    }}

    function setCabScale(scale, btn) {{
      cabState.scale = scale;
      document.querySelectorAll('#panel-corpus_ab_poets [data-cab-scale]').forEach(b => {{
        const active = b.dataset.cabScale === scale;
        b.classList.toggle('active', active);
        b.setAttribute('aria-pressed', String(active));
      }});
      renderCabAll();
    }}

    function setCabFilter(key, val) {{
      cabState[key] = val;
      cabState.selectedKey = null;
      syncCabFilterUI();
      renderCabAll();
    }}

    function toggleCabCountry(val) {{
      if (!val || val === 'All') {{
        cabState.countries.clear();
      }} else if (cabState.countries.has(val)) {{
        cabState.countries.delete(val);
      }} else {{
        cabState.countries.add(val);
      }}
      cabState.selectedKey = null;
      syncCabFilterUI();
      renderCabAll();
    }}

    function clearCabCountries() {{
      cabState.countries.clear();
      cabState.selectedKey = null;
      syncCabFilterUI();
      renderCabAll();
    }}

    function setCabCountry(val) {{
      toggleCabCountry(val);
    }}

    function toggleCabSlice(sex, canon) {{
      if (cabState.sex === sex && cabState.canon === canon) {{
        cabState.sex = 'All';
        cabState.canon = 'All';
      }} else {{
        cabState.sex = sex;
        cabState.canon = canon;
      }}
      cabState.selectedKey = null;
      syncCabFilterUI();
      renderCabAll();
    }}

    function resetCabFilters() {{
      cabState.corpus = 'All';
      cabState.period = 'All';
      cabState.sex = 'All';
      cabState.canon = 'All';
      cabState.countries.clear();
      cabState.selectedKey = null;
      const searchEl = document.getElementById('cabRosterSearch');
      if (searchEl) searchEl.value = '';
      syncCabFilterUI();
      renderCabAll();
    }}

    function syncCabFilterUI() {{
      ['corpus', 'period', 'sex', 'canon'].forEach(key => {{
        const attr = 'cab' + key.charAt(0).toUpperCase() + key.slice(1);
        document.querySelectorAll(`#panel-corpus_ab_poets [data-cab-${{key}}]`).forEach(b => {{
          const active = b.dataset[attr] === cabState[key];
          b.classList.toggle('active', active);
          b.setAttribute('aria-pressed', String(active));
        }});
      }});
      const anyCountry = cabState.countries.size > 0;
      document.querySelectorAll('#panel-corpus_ab_poets [data-cab-country]').forEach(b => {{
        const cVal = b.dataset.cabCountry;
        const active = cVal === 'All' ? !anyCountry : cabState.countries.has(cVal);
        b.classList.toggle('active', active);
        b.setAttribute('aria-pressed', String(active));
      }});
      const cntEl = document.getElementById('cabCountryCount');
      if (cntEl) {{
        cntEl.textContent = anyCountry ? `(${{cabState.countries.size}} selected)` : '(multi-select)';
      }}
    }}

    function showCabTooltip(evt, htmlContent) {{
      const tip = document.getElementById('cabTooltip');
      const stage = document.getElementById('cabChartStage');
      if (!tip || !stage) return;
      tip.innerHTML = htmlContent;
      tip.hidden = false;
      const rect = stage.getBoundingClientRect();
      const x = (evt && evt.clientX ? evt.clientX - rect.left : rect.width * 0.5) + 14;
      const y = (evt && evt.clientY ? evt.clientY - rect.top : rect.height * 0.35) - 10;
      const maxX = Math.max(8, rect.width - 310);
      const maxY = Math.max(8, rect.height - 150);
      tip.style.left = Math.min(Math.max(8, x), maxX) + 'px';
      tip.style.top = Math.min(Math.max(8, y), maxY) + 'px';
    }}

    function hideCabTooltip() {{
      const tip = document.getElementById('cabTooltip');
      if (tip) tip.hidden = true;
    }}

    function renderCabLegend() {{
      const leg = document.getElementById('cabLegend');
      if (!leg) return;
      if (cabState.view === 'country') {{
        leg.innerHTML = `
          <button type="button" class="cab-leg-btn ${{cabState.corpus === 'A' ? 'active' : (cabState.corpus === 'B' ? 'dimmed' : '')}}" onclick="setCabFilter('corpus', cabState.corpus === 'A' ? 'All' : 'A')">
            <span class="cab-swatch cab-sw-a"></span> Corpus A (Core, 89 poets)
          </button>
          <button type="button" class="cab-leg-btn ${{cabState.corpus === 'B' ? 'active' : (cabState.corpus === 'A' ? 'dimmed' : '')}}" onclick="setCabFilter('corpus', cabState.corpus === 'B' ? 'All' : 'B')">
            <span class="cab-swatch cab-sw-b"></span> Corpus B (Extension, 121 poets)
          </button>
        `;
      }} else {{
        const shapeNote = cabState.view === 'scatter'
          ? '<span style="font-size:11px;color:#94A3B8;margin-left:auto;">● Circle = Corpus A &nbsp;|&nbsp; ◆ Diamond = Corpus B</span>'
          : '<span style="font-size:11px;color:#94A3B8;margin-left:auto;">Left bar = Corpus A &nbsp;|&nbsp; Right bar = Corpus B</span>';
        leg.innerHTML = CAB_SLICE_ORDER.map(s => {{
          const sMatch = cabState.sex === 'All' || cabState.sex === s.sex;
          const cMatch = cabState.canon === 'All' || cabState.canon === s.canon;
          const exact = cabState.sex === s.sex && cabState.canon === s.canon;
          const swClass = s.sex === 'Male' ? (s.canon === 'Canon' ? 'sw-male-canon' : 'sw-male-out')
                        : s.sex === 'Female' ? (s.canon === 'Canon' ? 'sw-female-canon' : 'sw-female-out')
                        : 'cab-sw-mixed';
          return `<button type="button" class="cab-leg-btn ${{exact ? 'active' : (!sMatch || !cMatch ? 'dimmed' : '')}}" onclick="toggleCabSlice('${{s.sex}}', '${{s.canon}}')">
            <span class="cab-swatch ${{swClass}}"></span> ${{s.label}}
          </button>`;
        }}).join('') + shapeNote;
      }}
    }}

    function renderCabKpis(filtered) {{
      const strip = document.getElementById('cabKpiStrip');
      if (!strip) return;
      const nA = filtered.filter(p => p.corpus === 'A').length;
      const nB = filtered.filter(p => p.corpus === 'B').length;
      const booksA = filtered.filter(p => p.corpus === 'A').reduce((s, p) => s + p.bookCount, 0);
      const booksB = filtered.filter(p => p.corpus === 'B').reduce((s, p) => s + p.bookCount, 0);
      const poemsA = filtered.filter(p => p.corpus === 'A').reduce((s, p) => s + p.poemCount, 0);
      const poemsB = filtered.filter(p => p.corpus === 'B').reduce((s, p) => s + p.poemCount, 0);
      const nFem = filtered.filter(p => p.sex === 'Female').length;
      const nCan = filtered.filter(p => p.isCanon).length;
      const cSet = new Set();
      filtered.forEach(p => (p.countries || []).forEach(c => cSet.add(c)));
      const selCountries = Array.from(cabState.countries);
      const countrySub = selCountries.length === 0
        ? 'All represented'
        : (selCountries.length <= 2
            ? escapeHtml(selCountries.join(', '))
            : `${{selCountries.length}} selected: ${{escapeHtml(selCountries.slice(0, 2).join(', '))}}…`);
      const tot = filtered.length || 1;
      strip.innerHTML = `
        <div class="cab-kpi"><div class="cab-kpi-lbl">Matching Poets</div><div class="cab-kpi-val">${{filtered.length.toLocaleString()}}</div><div class="cab-kpi-sub">Core A: ${{nA}} &bull; Corpus B: ${{nB}}</div></div>
        <div class="cab-kpi"><div class="cab-kpi-lbl">Books</div><div class="cab-kpi-val">${{(booksA + booksB).toLocaleString()}}</div><div class="cab-kpi-sub">Core A: ${{booksA}} &bull; Corpus B: ${{booksB}}</div></div>
        <div class="cab-kpi"><div class="cab-kpi-lbl">Poems</div><div class="cab-kpi-val">${{(poemsA + poemsB).toLocaleString()}}</div><div class="cab-kpi-sub">Core A: ${{poemsA.toLocaleString()}} &bull; B: ${{poemsB.toLocaleString()}}</div></div>
        <div class="cab-kpi"><div class="cab-kpi-lbl">Female Poets</div><div class="cab-kpi-val">${{filtered.length ? (100 * nFem / tot).toFixed(1) + '%' : '0%'}}</div><div class="cab-kpi-sub">${{nFem}} of ${{filtered.length}} records</div></div>
        <div class="cab-kpi"><div class="cab-kpi-lbl">Canon (Norton ≥3)</div><div class="cab-kpi-val">${{filtered.length ? (100 * nCan / tot).toFixed(1) + '%' : '0%'}}</div><div class="cab-kpi-sub">${{nCan}} canon &bull; ${{filtered.length - nCan}} outside</div></div>
        <div class="cab-kpi"><div class="cab-kpi-lbl">Countries</div><div class="cab-kpi-val">${{cSet.size}}</div><div class="cab-kpi-sub">${{countrySub}}</div></div>
      `;
    }}

    function cabSvgDefs() {{
      return `<defs>
        <pattern id="cabHatchMale" width="6" height="6" patternTransform="rotate(-45 0 0)" patternUnits="userSpaceOnUse">
          <rect width="6" height="6" fill="rgba(15, 35, 66, 0.92)"/>
          <line x1="0" y1="0" x2="0" y2="6" stroke="#60A5FA" stroke-width="2.4"/>
        </pattern>
        <pattern id="cabHatchFemale" width="6" height="6" patternTransform="rotate(-45 0 0)" patternUnits="userSpaceOnUse">
          <rect width="6" height="6" fill="rgba(74, 21, 52, 0.92)"/>
          <line x1="0" y1="0" x2="0" y2="6" stroke="#F472B6" stroke-width="2.4"/>
        </pattern>
        <pattern id="cabHatchMixed" width="6" height="6" patternTransform="rotate(-45 0 0)" patternUnits="userSpaceOnUse">
          <rect width="6" height="6" fill="rgba(46, 16, 101, 0.92)"/>
          <line x1="0" y1="0" x2="0" y2="6" stroke="#C4B5FD" stroke-width="2.4"/>
        </pattern>
      </defs>`;
    }}

    function renderCabSvg(filtered) {{
      const svg = document.getElementById('cabPoetsSvg');
      if (!svg) return;
      hideCabTooltip();
      if (cabState.view === 'period') {{
        renderCabPeriodChart(svg, filtered);
      }} else if (cabState.view === 'country') {{
        renderCabCountryChart(svg, filtered);
      }} else {{
        renderCabScatterChart(svg, filtered);
      }}
    }}

    function renderCabPeriodChart(svg, filtered) {{
      const W = 880, H = 470;
      svg.setAttribute('viewBox', `0 0 ${{W}} ${{H}}`);
      const padL = 62, padR = 26, padT = 36, padB = 76;
      const plotW = W - padL - padR, plotH = H - padT - padB;
      const periods = CORPUS_AB_POETS_DATA.periods;
      const corpora = cabState.corpus === 'All' ? ['A', 'B'] : [cabState.corpus];
      const unit = cabMetricUnit();

      // Build totals per (period, corpus, slice)
      const bars = [];
      let maxVal = 1;
      periods.forEach(pid => {{
        corpora.forEach(c => {{
          const subset = filtered.filter(p => p.primaryPeriod === pid && p.corpus === c);
          const total = subset.reduce((s, p) => s + cabMetricValue(p), 0);
          const slices = CAB_SLICE_ORDER.map(sl => {{
            const grp = subset.filter(p => p.sex === sl.sex && p.canonLabel === sl.canon);
            return {{ slice: sl, val: grp.reduce((s, p) => s + cabMetricValue(p), 0), countPoets: grp.length }};
          }}).filter(x => x.val > 0);
          bars.push({{ pid, corpus: c, total, slices }});
          if (total > maxVal) maxVal = total;
        }});
      }});

      const isShare = cabState.scale === 'share';
      const yMax = isShare ? 100 : Math.max(5, Math.ceil(maxVal * 1.15 / 5) * 5);

      let out = `<title id="cabSvgTitle">Corpus A and B Poets by Historical Period</title>
        <desc id="cabSvgDesc">Side-by-side stacked bars comparing Corpus A and Corpus B across four historical periods.</desc>` + cabSvgDefs();

      // Gridlines
      const ticks = 5;
      for (let i = 0; i <= ticks; i++) {{
        const val = (yMax / ticks) * i;
        const y = padT + plotH - (val / yMax) * plotH;
        out += `<line x1="${{padL}}" x2="${{W - padR}}" y1="${{y.toFixed(1)}}" y2="${{y.toFixed(1)}}" stroke="rgba(148,163,184,0.16)" stroke-width="1"/>`;
        out += `<text x="${{padL - 10}}" y="${{(y + 4).toFixed(1)}}" text-anchor="end" fill="#94A3B8" font-size="11">${{isShare ? Math.round(val) + '%' : Math.round(val).toLocaleString()}}</text>`;
      }}
      out += `<text x="16" y="${{padT + plotH / 2}}" transform="rotate(-90 16 ${{padT + plotH / 2}})" text-anchor="middle" fill="#94A3B8" font-size="11.5" font-weight="600">${{isShare ? '% within Corpus × Period' : unit.charAt(0).toUpperCase() + unit.slice(1)}}</text>`;

      const grpW = plotW / periods.length;
      const barW = corpora.length === 2 ? Math.min(62, grpW * 0.34) : Math.min(92, grpW * 0.48);
      const gap = corpora.length === 2 ? 10 : 0;

      periods.forEach((pid, pi) => {{
        const gx = padL + grpW * (pi + 0.5);
        const dimPeriod = cabState.period !== 'All' && cabState.period !== pid;
        out += `<text x="${{gx.toFixed(1)}}" y="${{H - 22}}" text-anchor="middle" fill="${{dimPeriod ? '#64748B' : '#F8FAFC'}}" font-size="12.5" font-weight="700">${{pid}}</text>`;

        corpora.forEach((c, ci) => {{
          const barData = bars.find(b => b.pid === pid && b.corpus === c);
          const bx = corpora.length === 2
            ? gx + (ci === 0 ? -barW - gap / 2 : gap / 2)
            : gx - barW / 2;
          const cx = bx + barW / 2;
          const badgeColor = c === 'A' ? '#38BDF8' : '#F59E0B';

          // Corpus tag underneath bar
          out += `<text x="${{cx.toFixed(1)}}" y="${{padT + plotH + 18}}" text-anchor="middle" fill="${{badgeColor}}" font-size="11" font-weight="700">Corpus ${{c}}</text>`;

          let yCursor = padT + plotH;
          barData.slices.forEach(item => {{
            const hVal = isShare ? (barData.total > 0 ? (100 * item.val / barData.total) : 0) : item.val;
            const segH = Math.max(0, (hVal / yMax) * plotH);
            const segY = yCursor - segH;
            yCursor = segY;
            const pctStr = barData.total > 0 ? (100 * item.val / barData.total).toFixed(1) + '%' : '0%';
            const tipHtml = `<strong>Corpus ${{c}} &bull; ${{pid}}</strong><br/>${{item.slice.label}}<br/><strong>${{item.val.toLocaleString()}}</strong> ${{unit}} (${{pctStr}}) &bull; ${{item.countPoets}} poets<br/><span style="color:#94A3B8">Click to filter</span>`;
            out += `<rect class="cab-mark" tabindex="0" role="button" x="${{bx.toFixed(1)}}" y="${{segY.toFixed(1)}}" width="${{barW.toFixed(1)}}" height="${{Math.max(1.5, segH).toFixed(1)}}" rx="3" fill="${{item.slice.fill}}" stroke="${{item.slice.stroke}}" stroke-width="1"
              aria-label="Corpus ${{c}} ${{pid}} ${{item.slice.label}}: ${{item.val}} ${{unit}}"
              data-tip="${{escapeHtml(tipHtml)}}"
              data-click-corpus="${{c}}" data-click-period="${{pid}}" data-click-sex="${{item.slice.sex}}" data-click-canon="${{item.slice.canon}}"/>`;
          }});

          // Total label on top of bar
          const topY = isShare ? (barData.total > 0 ? padT - 6 : padT + plotH - 6) : Math.max(padT - 6, yCursor - 7);
          const lbl = barData.total > 0 ? (isShare ? `${{barData.total.toLocaleString()}}` : barData.total.toLocaleString()) : '0';
          out += `<text x="${{cx.toFixed(1)}}" y="${{topY.toFixed(1)}}" text-anchor="middle" fill="${{badgeColor}}" font-size="11" font-weight="700">${{lbl}}</text>`;
        }});
      }});

      svg.innerHTML = out;
      attachCabSvgHandlers(svg);
    }}

    function renderCabCountryChart(svg, filtered) {{
      const W = 880;
      const countries = CORPUS_AB_POETS_DATA.countries.map(c => c.name);
      const unit = cabMetricUnit();
      const corpora = cabState.corpus === 'All' ? ['A', 'B'] : [cabState.corpus];
      // Show all countries matching non-country filters so users can click multiple bars to multi-select
      const basePool = CORPUS_AB_POETS_DATA.poets.filter(p => cabMatchesFilters(p, {{ country: true }}));
      const hasSel = cabState.countries.size > 0;
      const rows = countries.map(cname => {{
        const subA = basePool.filter(p => p.corpus === 'A' && (p.countries || []).includes(cname));
        const subB = basePool.filter(p => p.corpus === 'B' && (p.countries || []).includes(cname));
        const valA = subA.reduce((s, p) => s + cabMetricValue(p), 0);
        const valB = subB.reduce((s, p) => s + cabMetricValue(p), 0);
        return {{ cname, valA, valB, nA: subA.length, nB: subB.length, total: valA + valB }};
      }}).filter(r => r.total > 0 || cabState.countries.has(r.cname)).sort((a, b) => b.total - a.total || a.cname.localeCompare(b.cname));

      const rowH = corpora.length === 2 ? 44 : 34;
      const padL = 130, padR = 64, padT = 30, padB = 34;
      const H = Math.max(240, padT + padB + rows.length * rowH);
      svg.setAttribute('viewBox', `0 0 ${{W}} ${{H}}`);
      const plotW = W - padL - padR;

      const sumAllA = Math.max(1, basePool.filter(p => p.corpus === 'A').reduce((s, p) => s + cabMetricValue(p), 0));
      const sumAllB = Math.max(1, basePool.filter(p => p.corpus === 'B').reduce((s, p) => s + cabMetricValue(p), 0));
      const isShare = cabState.scale === 'share';

      let maxVal = 1;
      rows.forEach(r => {{
        const a = isShare ? 100 * r.valA / sumAllA : r.valA;
        const b = isShare ? 100 * r.valB / sumAllB : r.valB;
        maxVal = Math.max(maxVal, a, b);
      }});
      const xMax = isShare ? Math.min(100, Math.ceil(maxVal / 10) * 10 || 100) : Math.max(5, Math.ceil(maxVal * 1.15 / 5) * 5);

      let out = `<title id="cabSvgTitle">Corpus A and B Poets by Country</title>
        <desc id="cabSvgDesc">Horizontal grouped bar chart comparing Corpus A and Corpus B across countries. Click bars to multi-select countries.</desc>`;

      for (let i = 0; i <= 5; i++) {{
        const v = (xMax / 5) * i;
        const x = padL + (v / xMax) * plotW;
        out += `<line x1="${{x.toFixed(1)}}" x2="${{x.toFixed(1)}}" y1="${{padT}}" y2="${{H - padB}}" stroke="rgba(148,163,184,0.16)"/>`;
        out += `<text x="${{x.toFixed(1)}}" y="${{H - 12}}" text-anchor="middle" fill="#94A3B8" font-size="10.5">${{isShare ? Math.round(v) + '%' : Math.round(v).toLocaleString()}}</text>`;
      }}

      rows.forEach((r, idx) => {{
        const yTop = padT + idx * rowH;
        const isSel = cabState.countries.has(r.cname);
        const dim = hasSel && !isSel;
        const rowOpacity = dim ? '0.32' : '1';
        out += `<text x="${{padL - 10}}" y="${{(yTop + rowH / 2 + 4).toFixed(1)}}" text-anchor="end" fill="${{isSel ? '#FBBF24' : (dim ? '#64748B' : '#F8FAFC')}}" font-size="12" font-weight="${{isSel ? '750' : '600'}}">${{isSel ? '✓ ' : ''}}${{escapeHtml(r.cname)}}</text>`;
        const bh = corpora.length === 2 ? 15 : 20;
        corpora.forEach((c, ci) => {{
          const rawV = c === 'A' ? r.valA : r.valB;
          const pctV = c === 'A' ? (100 * r.valA / sumAllA) : (100 * r.valB / sumAllB);
          const dispV = isShare ? pctV : rawV;
          const bw = Math.max(0, (dispV / xMax) * plotW);
          const by = corpora.length === 2 ? (yTop + 5 + ci * (bh + 4)) : (yTop + 7);
          const fill = c === 'A' ? '#38BDF8' : '#F59E0B';
          const clickHint = isSel ? `Click to remove ${{escapeHtml(r.cname)}} from selection` : `Click to add ${{escapeHtml(r.cname)}} to multi-select`;
          const tipHtml = `<strong>${{escapeHtml(r.cname)}} &bull; Corpus ${{c}}</strong><br/><strong>${{rawV.toLocaleString()}}</strong> ${{unit}} (${{pctV.toFixed(1)}}% of matching Corpus ${{c}})<br/><span style="color:#94A3B8">${{clickHint}}</span>`;
          out += `<rect class="cab-mark" tabindex="0" role="button" x="${{padL}}" y="${{by.toFixed(1)}}" width="${{Math.max(rawV > 0 ? 3 : 0, bw).toFixed(1)}}" height="${{bh}}" rx="3" fill="${{fill}}" fill-opacity="${{rowOpacity}}" stroke="${{isSel ? '#FEF08A' : 'none'}}" stroke-width="${{isSel ? '1.2' : '0'}}"
            aria-label="${{r.cname}} Corpus ${{c}}: ${{rawV}} ${{unit}}${{isSel ? ' (selected)' : ''}}"
            data-tip="${{escapeHtml(tipHtml)}}" data-click-country="${{escapeHtml(r.cname)}}"/>`;
          if (rawV > 0) {{
            const txt = isShare ? `${{pctV.toFixed(1)}}% (${{rawV.toLocaleString()}})` : rawV.toLocaleString();
            out += `<text x="${{(padL + bw + 6).toFixed(1)}}" y="${{(by + bh - 3).toFixed(1)}}" fill="${{fill}}" fill-opacity="${{rowOpacity}}" font-size="10.5" font-weight="650">${{txt}}</text>`;
          }}
        }});
      }});

      if (!rows.length) {{
        out += `<text x="${{W / 2}}" y="${{H / 2}}" text-anchor="middle" fill="#94A3B8" font-size="13">No poets match the active filters.</text>`;
      }}
      svg.innerHTML = out;
      attachCabSvgHandlers(svg);
    }}

    function renderCabScatterChart(svg, filtered) {{
      const W = 880, H = 470;
      svg.setAttribute('viewBox', `0 0 ${{W}} ${{H}}`);
      const padL = 58, padR = 26, padT = 32, padB = 54;
      const plotW = W - padL - padR, plotH = H - padT - padB;
      const minYr = 1794, maxYr = 1930;

      // Non-linear y-scale using sqrt(nortonPoems + 0.35) so 0-2 (Outside Canon) and 3-41 (Canon) separate clearly
      const maxN = 42;
      const yMap = (n) => padT + plotH - (Math.sqrt(Math.max(0, n) + 0.35) / Math.sqrt(maxN + 0.35)) * plotH;
      const xMap = (yr) => padL + ((Math.min(maxYr, Math.max(minYr, yr)) - minYr) / (maxYr - minYr)) * plotW;

      let out = `<title id="cabSvgTitle">Corpus A and B Poet Timeline Scatter</title>
        <desc id="cabSvgDesc">Scatter plot of Corpus A (circles) and Corpus B (diamonds) poets by median publication year and Norton Anthology poem count.</desc>`;

      // Period shading bands
      const pBounds = [[1798, 1839, '1798–1839'], [1840, 1869, '1840–1869'], [1870, 1899, '1870–1899'], [1900, 1929, '1900–1929']];
      pBounds.forEach(([a, b, lbl], idx) => {{
        const x1 = xMap(a), x2 = xMap(b);
        out += `<rect x="${{x1.toFixed(1)}}" y="${{padT}}" width="${{(x2 - x1).toFixed(1)}}" height="${{plotH}}" fill="${{idx % 2 === 0 ? 'rgba(30,41,59,0.28)' : 'rgba(15,23,42,0.12)'}}"/>`;
        out += `<text x="${{((x1 + x2) / 2).toFixed(1)}}" y="${{padT + 14}}" text-anchor="middle" fill="#64748B" font-size="10.5" font-weight="600">${{lbl}}</text>`;
      }});

      // Y ticks
      [0, 1, 2, 3, 5, 10, 20, 30, 40].forEach(nv => {{
        const y = yMap(nv);
        out += `<line x1="${{padL}}" x2="${{W - padR}}" y1="${{y.toFixed(1)}}" y2="${{y.toFixed(1)}}" stroke="rgba(148,163,184,0.14)"/>`;
        out += `<text x="${{padL - 8}}" y="${{(y + 3.5).toFixed(1)}}" text-anchor="end" fill="#94A3B8" font-size="10">${{nv}}</text>`;
      }});
      // Canon threshold line at 2.5
      const yGate = yMap(2.5);
      out += `<line x1="${{padL}}" x2="${{W - padR}}" y1="${{yGate.toFixed(1)}}" y2="${{yGate.toFixed(1)}}" stroke="#34D399" stroke-width="1.5" stroke-dasharray="5 4"/>`;
      out += `<text x="${{W - padR - 4}}" y="${{(yGate - 5).toFixed(1)}}" text-anchor="end" fill="#6EE7B7" font-size="10" font-weight="650">Canon threshold (Norton ≥ 3)</text>`;

      // X ticks
      for (let yr = 1800; yr <= 1930; yr += 20) {{
        const x = xMap(yr);
        out += `<text x="${{x.toFixed(1)}}" y="${{H - 26}}" text-anchor="middle" fill="#94A3B8" font-size="10.5">${{yr}}</text>`;
      }}
      out += `<text x="${{padL + plotW / 2}}" y="${{H - 6}}" text-anchor="middle" fill="#94A3B8" font-size="11" font-weight="600">Median Poem Publication Year</text>`;
      out += `<text x="15" y="${{padT + plotH / 2}}" transform="rotate(-90 15 ${{padT + plotH / 2}})" text-anchor="middle" fill="#94A3B8" font-size="11" font-weight="600">Norton 5th Ed. Poems (√ scale)</text>`;

      // Deterministic jitter for overlapping 0-Norton points
      filtered.forEach((p, idx) => {{
        const key = `${{p.corpus}}::${{p.author}}`;
        const jx = ((idx * 17) % 11 - 5) * 0.65;
        const jy = p.nortonPoems === 0 ? (((idx * 29) % 15) - 7) * 1.4 : (((idx * 13) % 7) - 3) * 0.7;
        const cx = xMap(p.repYear) + jx;
        const cy = Math.min(padT + plotH - 6, Math.max(padT + 8, yMap(p.nortonPoems) + jy));
        const r = Math.min(11, 4.2 + Math.sqrt(p.bookCount) * 1.6);
        const baseCol = p.sex === 'Male' ? '#38BDF8' : (p.sex === 'Female' ? '#F472B6' : '#A78BFA');
        const fill = p.isCanon ? baseCol : 'rgba(15, 23, 42, 0.85)';
        const isSel = cabState.selectedKey === key;
        const stroke = isSel ? '#FBBF24' : baseCol;
        const sw = isSel ? 2.8 : (p.isCanon ? 1.2 : 2.0);
        const lifespan = (p.birth || p.death) ? ` (${{p.birth || '?'}}–${{p.death || '?'}})` : '';
        const tipHtml = `<strong>${{escapeHtml(p.author)}}</strong>${{lifespan}}<br/>Corpus ${{p.corpus}} &bull; ${{escapeHtml(p.country)}} &bull; ${{p.sex}}<br/>${{p.canonLabel}} (Norton: <strong>${{p.nortonPoems}}</strong>)<br/>Period: ${{p.primaryPeriod}} (median ${{Math.round(p.repYear)}}) &bull; ${{p.bookCount}} book(s), ${{p.poemCount.toLocaleString()}} poems`;

        if (p.corpus === 'A') {{
          out += `<circle class="cab-mark" tabindex="0" role="button" cx="${{cx.toFixed(1)}}" cy="${{cy.toFixed(1)}}" r="${{r.toFixed(1)}}" fill="${{fill}}" stroke="${{stroke}}" stroke-width="${{sw}}" fill-opacity="${{p.isCanon ? '0.88' : '0.9'}}"
            aria-label="${{p.author}} (Corpus A, ${{p.country}}, ${{p.sex}}, ${{p.canonLabel}})"
            data-tip="${{escapeHtml(tipHtml)}}" data-select-key="${{escapeHtml(key)}}"/>`;
        }} else {{
          const d = r * 1.22;
          const pts = `${{cx.toFixed(1)}},${{(cy - d).toFixed(1)}} ${{(cx + d).toFixed(1)}},${{cy.toFixed(1)}} ${{cx.toFixed(1)}},${{(cy + d).toFixed(1)}} ${{(cx - d).toFixed(1)}},${{cy.toFixed(1)}}`;
          out += `<polygon class="cab-mark" tabindex="0" role="button" points="${{pts}}" fill="${{fill}}" stroke="${{stroke}}" stroke-width="${{sw}}" fill-opacity="${{p.isCanon ? '0.88' : '0.9'}}"
            aria-label="${{p.author}} (Corpus B, ${{p.country}}, ${{p.sex}}, ${{p.canonLabel}})"
            data-tip="${{escapeHtml(tipHtml)}}" data-select-key="${{escapeHtml(key)}}"/>`;
        }}
      }});

      svg.innerHTML = out;
      attachCabSvgHandlers(svg);
    }}

    function attachCabSvgHandlers(svg) {{
      svg.querySelectorAll('.cab-mark').forEach(node => {{
        const tip = node.getAttribute('data-tip');
        if (tip) {{
          node.addEventListener('mouseenter', (e) => showCabTooltip(e, tip));
          node.addEventListener('mousemove', (e) => showCabTooltip(e, tip));
          node.addEventListener('mouseleave', hideCabTooltip);
          node.addEventListener('focus', (e) => showCabTooltip(e, tip));
          node.addEventListener('blur', hideCabTooltip);
        }}
        const onActivate = () => {{
          const selKey = node.getAttribute('data-select-key');
          const cCountry = node.getAttribute('data-click-country');
          const cCorpus = node.getAttribute('data-click-corpus');
          if (selKey) {{
            cabState.selectedKey = cabState.selectedKey === selKey ? null : selKey;
            renderCabAll();
          }} else if (cCountry) {{
            toggleCabCountry(cCountry);
          }} else if (cCorpus) {{
            const cPeriod = node.getAttribute('data-click-period');
            const cSex = node.getAttribute('data-click-sex');
            const cCanon = node.getAttribute('data-click-canon');
            const same = cabState.corpus === cCorpus && cabState.period === cPeriod && cabState.sex === cSex && cabState.canon === cCanon;
            if (same) {{
              resetCabFilters();
            }} else {{
              cabState.corpus = cCorpus;
              cabState.period = cPeriod;
              cabState.sex = cSex;
              cabState.canon = cCanon;
              syncCabFilterUI();
              renderCabAll();
            }}
          }}
        }};
        node.addEventListener('click', onActivate);
        node.addEventListener('keydown', (e) => {{
          if (e.key === 'Enter' || e.key === ' ') {{
            e.preventDefault();
            onActivate();
          }}
        }});
      }});
    }}

    function toggleCabRosterPoet(key) {{
      cabState.selectedKey = cabState.selectedKey === key ? null : key;
      renderCabAll();
    }}

    function renderCabRoster() {{
      const listEl = document.getElementById('cabRosterList');
      const titleEl = document.getElementById('cabRosterTitle');
      const subEl = document.getElementById('cabRosterSub');
      if (!listEl) return;

      const q = (document.getElementById('cabRosterSearch')?.value || '').trim().toLowerCase();
      const sortBy = document.getElementById('cabRosterSort')?.value || 'norton_desc';
      let rows = CORPUS_AB_POETS_DATA.poets.filter(p => cabMatchesFilters(p));
      if (q) {{
        rows = rows.filter(p => p.author.toLowerCase().includes(q) || p.country.toLowerCase().includes(q));
      }}

      rows.sort((a, b) => {{
        if (sortBy === 'norton_desc') return b.nortonPoems - a.nortonPoems || b.poemCount - a.poemCount || a.author.localeCompare(b.author);
        if (sortBy === 'year_asc') return a.repYear - b.repYear || a.author.localeCompare(b.author);
        if (sortBy === 'corpus_asc') return a.corpus.localeCompare(b.corpus) || a.author.localeCompare(b.author);
        if (sortBy === 'books_desc') return b.bookCount - a.bookCount || b.poemCount - a.poemCount || a.author.localeCompare(b.author);
        if (sortBy === 'poems_desc') return b.poemCount - a.poemCount || a.author.localeCompare(b.author);
        return a.author.localeCompare(b.author);
      }});

      const totBooks = rows.reduce((s, p) => s + p.bookCount, 0);
      const totPoems = rows.reduce((s, p) => s + p.poemCount, 0);
      if (titleEl) {{
        const parts = [];
        if (cabState.corpus !== 'All') parts.push('Corpus ' + cabState.corpus);
        if (cabState.period !== 'All') parts.push(cabState.period);
        if (cabState.sex !== 'All') parts.push(cabState.sex);
        if (cabState.canon !== 'All') parts.push(cabState.canon);
        if (cabState.countries.size > 0) {{
          const cs = Array.from(cabState.countries);
          parts.push(cs.length <= 3 ? cs.join(' + ') : `${{cs.slice(0, 2).join(' + ')}} +${{cs.length - 2}}`);
        }}
        titleEl.textContent = parts.length ? parts.join(' · ') : 'All Corpus A & B Poets';
      }}
      if (subEl) {{
        subEl.textContent = `${{rows.length}} poet record(s) • ${{totBooks}} books • ${{totPoems.toLocaleString()}} poems`;
      }}

      if (!rows.length) {{
        listEl.innerHTML = '<div style="padding:14px;color:#94A3B8;font-size:12px;">No poets match the active filters.</div>';
        return;
      }}

      listEl.innerHTML = rows.map(p => {{
        const key = `${{p.corpus}}::${{p.author}}`;
        const sel = cabState.selectedKey === key ? ' selected' : '';
        const dates = (p.birth || p.death) ? `${{p.birth || '?'}}–${{p.death || '?'}}` : 'dates n/a';
        const cBadge = p.corpus === 'A' ? '<span class="cab-badge cab-badge-a">Corpus A</span>' : '<span class="cab-badge cab-badge-b">Corpus B</span>';
        const canonBadge = p.isCanon
          ? `<span class="cab-badge cab-badge-canon">Canon (${{p.nortonPoems}})</span>`
          : `<span class="cab-badge cab-badge-out">Outside (${{p.nortonPoems}})</span>`;
        return `<button type="button" class="cab-poet-row${{sel}}" data-poet-key="${{escapeHtml(key)}}" onclick="toggleCabRosterPoet(this.dataset.poetKey)">
          <div class="cab-poet-top"><span class="cab-poet-name">${{escapeHtml(p.author)}}</span><span>${{cBadge}} ${{canonBadge}}</span></div>
          <div class="cab-poet-meta">
            <span>${{dates}}</span>
            <span>${{escapeHtml(p.country)}}</span>
            <span>${{p.sex}}</span>
            <span>${{p.primaryPeriod}}</span>
            <span>${{p.bookCount}} bk &bull; ${{p.poemCount.toLocaleString()}} poems</span>
          </div>
        </button>`;
      }}).join('');
    }}

    function renderCabAll() {{
      const filtered = CORPUS_AB_POETS_DATA.poets.filter(p => cabMatchesFilters(p));
      renderCabLegend();
      renderCabKpis(filtered);
      renderCabSvg(filtered);
      renderCabRoster();
      const status = document.getElementById('cabStatus');
      if (status) {{
        status.textContent = `Showing ${{filtered.length}} poet records across Corpus A and Corpus B.`;
      }}
    }}

    function downloadCabSvg() {{
      const svg = document.getElementById('cabPoetsSvg');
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
      a.download = `corpus_ab_poets_${{cabState.view}}.svg`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    }}
    /* END CORPUS_AB_POETS SCRIPT */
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
    css_start, css_end = "    /* BEGIN CORPUS_AB_POETS STYLES */", "    /* END CORPUS_AB_POETS STYLES */"
    if css_start in html and css_end in html:
        s = html.index(css_start)
        e = html.index(css_end, s) + len(css_end)
        html = html[:s] + CSS_BLOCK.rstrip("\n") + html[e:]
    else:
        anchor = "    #poetDemoSvg {"
        assert html.count(anchor) == 1, f"CSS anchor not unique in {path}"
        html = html.replace(anchor, CSS_BLOCK + "\n" + anchor, 1)

    # 3. Gallery pill (idempotent)
    pill_start, pill_end = "          <!-- BEGIN CORPUS_AB_POETS PILL -->", "          <!-- END CORPUS_AB_POETS PILL -->"
    if pill_start in html and pill_end in html:
        s = html.index(pill_start)
        e = html.index(pill_end, s) + len(pill_end)
        html = html[:s] + PILL_HTML.rstrip("\n") + html[e:]
    else:
        anchor = '          <button class="gallery-pill " data-key="avian_dominance"'
        assert html.count(anchor) == 1, f"Pill anchor not unique in {path}"
        html = html.replace(anchor, PILL_HTML + "\n" + anchor, 1)

    # 4. Panel HTML (idempotent)
    panel_html = build_panel_html(data)
    pan_start, pan_end = "          <!-- BEGIN CORPUS_AB_POETS PANEL -->", "          <!-- END CORPUS_AB_POETS PANEL -->"
    if pan_start in html and pan_end in html:
        s = html.index(pan_start)
        e = html.index(pan_end, s) + len(pan_end)
        html = html[:s] + panel_html.rstrip("\n") + html[e:]
    else:
        anchor = '          <div id="panel-avian_dominance"'
        assert html.count(anchor) == 1, f"Panel anchor not unique in {path}"
        html = html.replace(anchor, panel_html + "\n" + anchor, 1)

    # 5. JS block (idempotent)
    js_block = build_js_block(data)
    js_start, js_end = "    /* BEGIN CORPUS_AB_POETS SCRIPT */", "    /* END CORPUS_AB_POETS SCRIPT */"
    if js_start in html and js_end in html:
        s = html.index(js_start)
        e = html.index(js_end, s) + len(js_end)
        html = html[:s] + js_block.rstrip("\n") + html[e:]
    else:
        anchor = "    function initPoetDemographicsPlot() {"
        assert html.count(anchor) == 1, f"JS anchor not unique in {path}"
        html = html.replace(anchor, js_block + "\n" + anchor, 1)

    # 6. Hook switchGalleryTab (idempotent)
    hook_needle = "} else if (panelKey === 'corpus_ab_poets') {"
    if hook_needle not in html:
        anchor = "} else if (panelKey === 'poet_demographics') {\n            initPoetDemographicsPlot();"
        replacement = (
            "} else if (panelKey === 'poet_demographics') {\n"
            "            initPoetDemographicsPlot();\n"
            "          } else if (panelKey === 'corpus_ab_poets') {\n"
            "            initCorpusAbPoetsPlot();"
        )
        assert html.count(anchor) == 1, f"switchGalleryTab anchor not unique in {path}"
        html = html.replace(anchor, replacement, 1)

    html = sync_gallery_counts(html)
    path.write_text(html, encoding="utf-8")
    print(f"Updated {path.relative_to(ROOT)} with Corpus A & B Poets Explorer ({len(data['poets'])} records).")


def main() -> None:
    data = build_poets_data()
    for target in TARGETS:
        inject_into_html(target, data)


if __name__ == "__main__":
    main()
