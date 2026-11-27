# TODO: English Poetry Analytics Pipeline

## Priority Tasks

### 1. Outlier & Abstention Rate Diagnostics per Era and per Author
- [x] **Decadal & Era Breakdown**:
  - Calculate and report the raw HDBSCAN outlier rate ($t = -1$) and theme abstention rate ($\tau_{\text{abstain}} < 0.45$) broken down across the 4 canonical literary eras:
    - **Romantic** (1790s–1830s): N = 1,017, Outliers = 0.29%, Abstentions = 17.50%, Entropy = 2.6958.
    - **Early Victorian** (1840s–1860s): N = 1,033, Outliers = 4.45%, Abstentions = 36.11%, Entropy = 2.5453.
    - **Late Victorian / Decadence** (1870s–1890s): N = 2,489, Outliers = 3.50%, Abstentions = 35.92%, Entropy = 2.6580.
    - **Modernist** (1900s–1920s): N = 4,416, Outliers = 5.07%, Abstentions = 40.85%, Entropy = 2.6919.
- [x] **Author-Level Outlier Census**:
  - Generate a full author-level outlier and abstention census table across all 89 canon authors in `data/topics/era_author_outlier_diagnostics.json`.
  - Contrast high-conformity poets (who tightly fit genre conventions: Hemans 19.8%, Tennyson 15.9%, Bryant 14.5%, Teasdale 23.1%) against high-idiosyncrasy / anti-genre poets (Moore 75.0%, Stevens 65.8%, Dickinson 65.5%, Eliot 51.2%, Whitman 48.7%).
  - Include recovery dynamics (e.g. Edward Lear dropping from 87.6% global abstention down to 8.0% in the isolated 19th-century manifold).
- [x] **UI Presentation & Dashboard Integration**:
  - Add an interactive "Outlier & Abstention Diagnostics" panel in `outputs/topic_discovery/index.html` (View 4 in D-ETM and Gallery item) with:
    - Era-level comparison bar charts / summary cards.
    - Searchable, sortable per-author abstention and entropy table across all 89 poets.
- [x] **Thesis Proposal & Chapter Integration**:
  - Incorporate the author- and era-level outlier metrics into Chapter 4 of [thesis_proposal_dh_metapoetics.md](file:///var/home/nir/workspace/english_poetry_pipeline/thesis_proposal_dh_metapoetics.md) as quantitative evidence of the collapse of shared genre conventions in early Modernism.

---

### 2. Interactive Narrative Arc Enhancements
- [x] Expand the multi-chunk narrative arc viewer in `index.html` to support side-by-side comparison between Victorian narrative sagas (Morris's *Sigurd the Volsung*) and early Modernist long poems (Eliot's *The Waste Land*, Lowell's polyphonic prose):
  - Dual poem selection dropdowns (`detmPoemSelect` and `detmPoemSelectB`) with real-time text filtering.
  - Three canonical presets (Morris vs. Eliot, Tennyson vs. Lowell, Byron vs. Whitman) with analytical structural synthesis prose.

---

### 3. Continuous Integration & Regression Testing
- [x] Run Playwright automated regression test suite (`tests/test_detm_reorganization.py` and `tests/test_browser_cv.py`) on hub enhancements to verify 0 console errors and clean rendering.
