# TODO: English Poetry Analytics Pipeline

## Priority Tasks

### 1. Outlier & Abstention Rate Diagnostics per Era and per Author
- [ ] **Decadal & Era Breakdown**:
  - Calculate and report the raw HDBSCAN outlier rate ($t = -1$) and theme abstention rate ($\tau_{\text{abstain}} < 0.45$) broken down across the 4 canonical literary eras:
    - **Romantic** (1790s–1830s)
    - **Early Victorian** (1840s–1860s)
    - **Late Victorian / Decadence** (1870s–1890s)
    - **Modernist** (1900s–1920s)
- [ ] **Author-Level Outlier Census**:
  - Generate a full author-level outlier and abstention census table across all 89 canon authors.
  - Contrast high-conformity poets (who tightly fit genre conventions: Hemans 19.8%, Tennyson 15.9%, Bryant 14.5%, Teasdale) against high-idiosyncrasy / anti-genre poets (Moore 75.0%, Stevens 65.8%, Dickinson 62.4%, Eliot 51.2%, Whitman 48.7%).
  - Include recovery dynamics (e.g. Edward Lear dropping from 87.6% global abstention down to 8.0% in the isolated 19th-century manifold).
- [ ] **UI Presentation & Dashboard Integration**:
  - Add an interactive "Outlier & Abstention Diagnostics" panel or tab in [outputs/topic_discovery/index.html](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/index.html) with:
    - Era-level comparison bar charts / summary cards.
    - Searchable, sortable per-author abstention and entropy table.
- [ ] **Thesis Proposal & Chapter Integration**:
  - Incorporate the author- and era-level outlier metrics into Chapter 4 of [thesis_proposal_dh_metapoetics.md](file:///var/home/nir/workspace/english_poetry_pipeline/thesis_proposal_dh_metapoetics.md) as quantitative evidence of the collapse of shared genre conventions in early Modernism.

---

### 2. Interactive Narrative Arc Enhancements
- [ ] Expand the multi-chunk narrative arc viewer in `index.html` to support side-by-side comparison between Victorian narrative sagas (Morris's *Sigurd the Volsung*) and early Modernist long poems (Eliot's *The Waste Land*, Lowell's polyphonic prose).

---

### 3. Continuous Integration & Regression Testing
- [ ] Run Playwright automated regression test suite on future hub enhancements to verify 0 console errors and clean rendering.
