# Instructions for Adding Three Methodology Infographics to `index.html`

**Target File:** `index.html` (`#pane-motifs`, inside the **Literary Evidence & Work Plan** section)

**Prerequisites:** Complete the JSON and copy updates in `index_html_sync_instructions.md` first so `#wmg-data` matches the finalized submission package.

**Core Safeguards:**
* Tag every new card with an explicit **`Planned Design · Pending Execution`** badge so no reader confuses planning scenarios with completed results.
* Do **not** alter any frozen Core A empirical aggregates or expose masked R1 development poem IDs or labels.
* Render all three cards with lightweight vanilla JavaScript and inline SVG driven directly by `#wmg-data` (no external charting libraries required).

---

## Step 1: Add `methodology_visuals` to `<script id="wmg-data">`

Inside `<script id="wmg-data" type="application/json">`, add a new top-level `"methodology_visuals"` object containing the exact figures from Sections 5.1, 7.1, 8.1–8.4, and 9.4 of the finalized proposal:

```json
"methodology_visuals": {
  "status_badge": "Planned Design · Pending Execution",
  "r1_r3_flow": [
    {
      "step": "1. R1 Title-Blind Benchmark",
      "detail": "48 cases × 3 new 12B–14B models (144 runs) vs. Qwen2.5 14B baseline; original codebook frozen."
    },
    {
      "step": "2. Masked Human Review",
      "detail": "48 primary (title-inclusive) + 24 independent second-reader overlap (Gate for independently validated literary assessment) + 14-day repeat."
    },
    {
      "step": "3. Floral Title Ablation & Codebook",
      "detail": "Fixed 16-case floral title-inclusion run on provisional model (same original codebook) + floral codebook diagnostic."
    },
    {
      "step": "4. R1 Candidate Freeze",
      "detail": "Freeze candidate protocol; check ≥85% overall (≥41/48) & ≥75% per-family (≥12/16) usability plus evidence/agreement."
    },
    {
      "step": "5. R3 Held-Out Authorization",
      "detail": "Initial held-out R3 reference check (up to 48 pairs within budget, incl. bell/bird titles) authorizes R4 assisted scaling or triggers researcher-led fallback."
    }
  ],
  "h4_funnel": {
    "regression_gate_per_cell": 50,
    "joint_yield_assumption": 0.65,
    "scenarios": [
      { "label": "500 pairs (Working min)", "total": 500, "audit": 90, "retrieved": 410, "pos_per_cell": 22.2 },
      { "label": "540 pairs (Illustrative)", "total": 540, "audit": 90, "retrieved": 450, "pos_per_cell": 24.4 },
      { "label": "600 pairs (Working max)", "total": 600, "audit": 90, "retrieved": 510, "pos_per_cell": 27.6 },
      { "label": "900 pairs (Conditional ceiling)", "total": 900, "audit": 180, "retrieved": 720, "pos_per_cell": 39.0 }
    ],
    "audit_note": "Initial 90 missed-by-all (30/family; 9.50% one-sided 95% bound). Expansion trigger: ≥1 positive or ≥3/30 (10%) unresolved."
  },
  "corpus_b_waves": {
    "early_baselines": [
      { "period": "1798–1839", "poems": 1650, "authors": 15, "neff": 4.40, "top_author": "Felicia Hemans", "top_share": 41.1, "wave1_candidates": 25 },
      { "period": "1840–1869", "poems": 2806, "authors": 20, "neff": 4.06, "top_author": "Emily Dickinson", "top_share": 45.5, "wave1_candidates": 31 }
    ],
    "targets": {
      "neff_min": 8.0,
      "max_share_pct": 30.0,
      "min_non_uk_ie_authors": 3,
      "wave1_total": 56,
      "wave2_reserve_total": 78,
      "combined_ceiling": 300
    }
  }
}
```

---

## Step 2: Add the HTML Containers in `#pane-motifs`

In the **Literary Evidence & Work Plan** section of `#pane-motifs` (directly above the existing `wmg-phases` R1–R6 timeline card), insert the three new card containers:

```html
<!-- Planned Methodology Infographics (Post-Revision Suite) -->
<div class="wmg-method-grid" id="wmg-methodology-suite">

  <!-- Card A: R1–R3 Validation & Authorization Flow -->
  <div class="wmg-card wmg-card-wide">
    <div class="wmg-card-head">
      <div>
        <h4>R1–R3 Validation &amp; Production Authorization Flow</h4>
        <p class="wmg-sub">Separates freezing the candidate protocol in R1 from authorizing large-scale assisted interpretation in R3.</p>
      </div>
      <span class="wmg-badge-planned">Planned Design · Pending Execution</span>
    </div>
    <div id="wmg-r1r3-flow"></div>
  </div>

  <!-- Card B: Annotation Budget & H4 Precision Funnel -->
  <div class="wmg-card">
    <div class="wmg-card-head">
      <div>
        <h4>Annotation Budget &amp; H4 Precision Funnel</h4>
        <p class="wmg-sub">Assessable positives per family × period cell at 65% joint yield vs. the 50-positive regression gate.</p>
      </div>
      <span class="wmg-badge-planned">Planned Design · Pending Execution</span>
    </div>
    <div id="wmg-h4-funnel"></div>
  </div>

  <!-- Card C: Corpus B Priority Waves & Diversity Gate -->
  <div class="wmg-card">
    <div class="wmg-card-head">
      <div>
        <h4>Corpus B Priority Waves &amp; Motif-Neutral Diversity Gate</h4>
        <p class="wmg-sub">All-poem early-period concentration (Core A baseline) vs. Wave 1 (56) / Wave 2 (78) stopping targets.</p>
      </div>
      <span class="wmg-badge-planned">Planned Design · Pending Execution</span>
    </div>
    <div id="wmg-corpus-b-waves"></div>
  </div>

</div>
```

---

## Step 3: Add Scoped CSS Rules

Add these styles inside your main `<style>` block in `index.html` (adjusting CSS variables if your hub uses custom theme tokens):

```css
.wmg-method-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 1.25rem;
  margin-bottom: 1.5rem;
}
.wmg-method-grid .wmg-card-wide {
  grid-column: 1 / -1;
}
.wmg-card-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 0.75rem;
  margin-bottom: 1rem;
}
.wmg-badge-planned {
  font-size: 0.72rem;
  font-weight: 600;
  letter-spacing: 0.03em;
  text-transform: uppercase;
  padding: 0.25rem 0.6rem;
  border-radius: 999px;
  background: rgba(217, 119, 6, 0.14);
  color: #b45309;
  border: 1px solid rgba(217, 119, 6, 0.35);
  white-space: nowrap;
}
.wmg-flow-track {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 0.75rem;
}
.wmg-flow-step {
  padding: 0.75rem;
  border-radius: 8px;
  border: 1px solid rgba(148, 163, 184, 0.35);
  background: rgba(148, 163, 184, 0.06);
  font-size: 0.82rem;
  line-height: 1.4;
}
.wmg-flow-step strong {
  display: block;
  margin-bottom: 0.35rem;
  font-size: 0.84rem;
}
.wmg-bar-row {
  margin-bottom: 0.75rem;
  font-size: 0.82rem;
}
.wmg-bar-meta {
  display: flex;
  justify-content: space-between;
  margin-bottom: 0.25rem;
}
.wmg-bar-track {
  position: relative;
  height: 14px;
  border-radius: 4px;
  background: rgba(148, 163, 184, 0.2);
  overflow: visible;
}
.wmg-bar-fill {
  height: 100%;
  border-radius: 4px;
  background: #2563eb;
}
.wmg-gate-line {
  position: absolute;
  top: -4px;
  bottom: -4px;
  width: 2px;
  background: #dc2626;
}
.wmg-note-box {
  margin-top: 0.85rem;
  padding: 0.6rem 0.75rem;
  border-radius: 6px;
  background: rgba(148, 163, 184, 0.08);
  font-size: 0.78rem;
  line-height: 1.45;
}
@media (max-width: 960px) {
  .wmg-method-grid, .wmg-flow-track {
    grid-template-columns: 1fr;
  }
}
```

---

## Step 4: Add the Vanilla JS Renderers

Inside your `#pane-motifs` initialization script (right after `const wmgData = JSON.parse(...)`), add and invoke the three rendering functions:

```javascript
function renderMethodologySuite(wmgData) {
  const mv = wmgData.methodology_visuals;
  if (!mv) return;

  // 1. R1–R3 Validation & Authorization Flow
  const flowEl = document.getElementById('wmg-r1r3-flow');
  if (flowEl && mv.r1_r3_flow) {
    flowEl.innerHTML = `
      <div class="wmg-flow-track">
        ${mv.r1_r3_flow.map(s => `
          <div class="wmg-flow-step">
            <strong>${s.step}</strong>
            <span>${s.detail}</span>
          </div>
        `).join('')}
      </div>
      <div class="wmg-note-box">
        <strong>Fallback Rule:</strong> If R1 usability/agreement gates or the R3 held-out reference check fail, retain independent retrieval and shift to researcher-led annotation with descriptive H4 trajectories.
      </div>
    `;
  }

  // 2. Annotation Budget & H4 Precision Funnel
  const funnelEl = document.getElementById('wmg-h4-funnel');
  if (funnelEl && mv.h4_funnel) {
    const gate = mv.h4_funnel.regression_gate_per_cell; // 50
    const maxScale = 60; // scale bars to 60 positives/cell
    const gatePct = (gate / maxScale) * 100;

    funnelEl.innerHTML = `
      ${mv.h4_funnel.scenarios.map(sc => {
        const widthPct = Math.min(100, (sc.pos_per_cell / maxScale) * 100);
        return `
          <div class="wmg-bar-row">
            <div class="wmg-bar-meta">
              <span><strong>${sc.label}</strong> (${sc.retrieved} retrieved / ${sc.audit} audit)</span>
              <span><strong>${sc.pos_per_cell}</strong> / cell</span>
            </div>
            <div class="wmg-bar-track">
              <div class="wmg-bar-fill" style="width:${widthPct.toFixed(1)}%;"></div>
              <div class="wmg-gate-line" style="left:${gatePct.toFixed(1)}%;" title="Regression gate: ${gate} positives/cell"></div>
            </div>
          </div>
        `;
      }).join('')}
      <div class="wmg-note-box">
        <strong>Red line = ${gate} assessable positives/cell (regression gate).</strong> Because ordinary budgets yield ~22–28/cell, <strong>weighted descriptive trajectories + close readings</strong> (with ≤2 prespecified binary contrasts) are the primary H4 deliverables.<br>
        ${mv.h4_funnel.audit_note}
      </div>
    `;
  }

  // 3. Corpus B Priority Waves & Diversity Gate
  const wavesEl = document.getElementById('wmg-corpus-b-waves');
  if (wavesEl && mv.corpus_b_waves) {
    const t = mv.corpus_b_waves.targets;
    wavesEl.innerHTML = `
      ${mv.corpus_b_waves.early_baselines.map(b => `
        <div class="wmg-bar-row">
          <div class="wmg-bar-meta">
            <span><strong>${b.period}</strong> (${b.poems.toLocaleString()} poems · ${b.authors} authors)</span>
            <span>Wave 1: <strong>${b.wave1_candidates}</strong> books</span>
          </div>
          <div class="wmg-note-box" style="margin-top:0.25rem;">
            Core A all-poem $N_{\\text{eff}}$: <strong>${b.neff.toFixed(2)}</strong> (target ≥ ${t.neff_min}) ·
            Top share: <strong>${b.top_share}%</strong> (${b.top_author}; target ≤ ${t.max_share_pct}%)
          </div>
        </div>
      `).join('')}
      <div class="wmg-note-box">
        <strong>Stopping Rule (Motif-Neutral):</strong> Screen <strong>${t.wave1_total} Wave 1 early candidates</strong> first; hold <strong>${t.wave2_reserve_total} Wave 2 candidates</strong> in reserve. Stop when combined Core A + admitted Corpus B all-poem diversity meets targets ($N_{\\text{eff}} \\ge ${t.neff_min}$, max share $\\le ${t.max_share_pct}\\%$, $\\ge ${t.min_non_uk_ie_authors}$ non-British/Irish authors/period) or at the R2 cap (~${t.combined_ceiling} volumes is an upper ceiling, not a quota).
      </div>
    `;
  }
}
```

*(Note: If `index.html` does not load MathJax/KaTeX, replace `$N_{\\text{eff}}$` and `$\\ge$` in the template strings above with plain HTML `<em>N</em><sub>eff</sub>` and `&ge;` / `&le;`.)*

Finally, call `renderMethodologySuite(wmgData);` inside your existing `#pane-motifs` initialization function.

---

## Step 5: Verification Checklist

* [ ] **JSON Parsing:** Confirm `JSON.parse(document.getElementById('wmg-data').textContent).methodology_visuals` returns all three objects without syntax errors.
* [ ] **Visual Check (Desktop & Mobile):** Open `index.html` in a browser, switch to `#pane-motifs`, and confirm the 5-step R1–R3 flow spans full width on desktop and stacks cleanly below 960px.
* [ ] **Badge Visibility:** Verify all three cards display the **`Planned Design · Pending Execution`** pill badge.
* [ ] **Numeric Alignment:** Confirm the H4 funnel displays `22.2`, `24.4`, `27.6`, and `39.0` against the red `50`-positive gate line, and Corpus B displays `4.40` / `41.1%` (1798–1839) and `4.06` / `45.5%` (1840–1869) with `56` Wave 1 and `78` Wave 2 candidates.
* [ ] **Zero Regression:** Confirm all 14 existing cards and frozen Core A charts render identically to before.