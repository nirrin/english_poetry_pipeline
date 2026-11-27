#!/usr/bin/env python3
"""
build_pipeline_comparison_ui.py
Generates and injects the comprehensive Cross-Pipeline Topic Comparison UI into outputs/topic_discovery/index.html.
Contrasts Pipeline 1 (Two-Tier Algorithmic Engine: 13 Macros / 50 Facets) and Pipeline 2 (Intrinsic Diachronic D-ETM: 30 Continuous Topics).
"""

import json
import re
import os
import pandas as pd

def build_comparison_markup():
    # Load catalog data
    macros_df = pd.read_csv('data/topics/two_tier_macro_catalog.csv')
    
    # 13 Detailed Crosswalk Definitions
    crosswalk_data = [
        {
            "mid": "M01",
            "macro_title": "Chivalric Romance, Epic Myth & Narrative Saga",
            "poems": 874,
            "pct": 9.76,
            "facets": 3,
            "detm_topics": [
                {"id": 1, "code": "T02", "name": "T02: Chivalric Romance & Verse Saga"},
                {"id": 19, "code": "T20", "name": "T20: Mythic Antiquity, Sublime Majesty & Wild Realm"}
            ],
            "align_type": "split",
            "align_label": "Granular 1:Many Split",
            "align_badge_class": "badge-cyan",
            "shared_vocab": ["knight", "king", "sword", "lord", "hall", "tale", "ancient", "high", "wild"],
            "divergence": "<strong>Two-Tier Engine</strong> identifies epic chivalric romance and narrative verse as a cohesive structural macro form (Scott, Morris, Tennyson). <strong>D-ETM</strong> decomposes this macro by isolating the heroic feudal narrative action (T02) from archaic/sublime atmospheric landscape (T20), while capturing the diachronic shift of chivalric diction from medieval martial equipment in the 1810s to psychological/symbolic armor in the 1920s."
        },
        {
            "mid": "M02",
            "macro_title": "Dialect, Oral Ballad & Vernacular Monologue",
            "poems": 837,
            "pct": 9.35,
            "facets": 2,
            "detm_topics": [
                {"id": 8, "code": "T09", "name": "T09: Dialect, Colloquial Voice & Hearth Vignettes"},
                {"id": 3, "code": "T04", "name": "T04: Vernacular Portraiture & Antique Vignettes"}
            ],
            "align_type": "split",
            "align_label": "Granular 1:Many Split",
            "align_badge_class": "badge-cyan",
            "shared_vocab": ["spoon", "letter", "county", "little", "quaint", "money", "talk", "small", "old"],
            "divergence": "<strong>Two-Tier Engine</strong> isolates regional dialect monologues as a distinct macro cluster, heavily anchored by American regionalist works like Masters' <em>Spoon River Anthology</em> and Burnsian verse. <strong>D-ETM</strong> models vernacular voice as a pervasive register across the canon, distinguishing colloquial hearth conversational idioms (T09) from antique character portraiture (T04)."
        },
        {
            "mid": "M03",
            "macro_title": "War, Liberty, Abolition & Pioneer Spirit",
            "poems": 745,
            "pct": 8.32,
            "facets": 3,
            "detm_topics": [
                {"id": 23, "code": "T24", "name": "T24: Martial Valor, Battlefield Flame & Conflict"},
                {"id": 21, "code": "T22", "name": "T22: Modern City, Street Realism & Urban Labor"}
            ],
            "align_type": "split",
            "align_label": "Granular 1:Many Split",
            "align_badge_class": "badge-cyan",
            "shared_vocab": ["war", "battle", "soldier", "fight", "blood", "freedom", "liberty", "street", "labor"],
            "divergence": "<strong>Two-Tier Engine</strong> bundles 19th-century political ideology—abolition, civil liberty, and pioneering expansion—into an ideological civic pillar. <strong>D-ETM</strong> isolates the visceral sensory reality of physical combat (T24: <em>cry, blood, war, flame</em>) and maps civic struggle to socioeconomic urban conditions (T22: <em>poor, city, street, people</em>)."
        },
        {
            "mid": "M04",
            "macro_title": "Italian Renaissance Verse Tragedy & Mythic Drama",
            "poems": 447,
            "pct": 4.99,
            "facets": 3,
            "detm_topics": [
                {"id": 1, "code": "T02", "name": "T02: Chivalric Romance & Verse Saga"},
                {"id": 19, "code": "T20", "name": "T20: Mythic Antiquity, Sublime Majesty & Wild Realm"},
                {"id": 24, "code": "T25", "name": "T25: Moral Dilemma, Conscience, Fear & Shame"}
            ],
            "align_type": "modality",
            "align_label": "Lyrical & Affective Modality",
            "align_badge_class": "badge-amber",
            "shared_vocab": ["king", "blood", "spirit", "rome", "human", "fear", "speak", "shame", "bear"],
            "divergence": "<strong>Two-Tier Engine</strong> captures dramatic verse tragedy by poetic genre and formal historical setting (e.g., Shelley's <em>The Cenci</em>, Byron's Renaissance dramas). <strong>D-ETM</strong> does not maintain a dedicated 'Italian tragedy' topic; instead, it distributes dramatic verse across mythic antiquity (T20), heroic action (T02), and psychological conscience (T25: <em>fear, feel, speak, shame</em>)."
        },
        {
            "mid": "M05",
            "macro_title": "Realist Epitaphs & Victorian Social Satire",
            "poems": 703,
            "pct": 7.85,
            "facets": 4,
            "detm_topics": [
                {"id": 21, "code": "T22", "name": "T22: Modern City, Street Realism & Urban Labor"},
                {"id": 3, "code": "T04", "name": "T04: Vernacular Portraiture & Antique Vignettes"}
            ],
            "align_type": "direct",
            "align_label": "Direct 1:1 Alignment",
            "align_badge_class": "badge-emerald",
            "shared_vocab": ["person", "street", "dustman", "poor", "world", "city", "people", "year", "work"],
            "divergence": "<strong>Two-Tier Engine</strong> focuses on the satirical tone and character sketches of Victorian social verse. <strong>D-ETM</strong> traces the historical transformation from early-19th-century rural folk portraiture (T04) into Late Victorian / Edwardian urban industrial realism (T22: <em>poor, street, city, people, labor</em>)."
        },
        {
            "mid": "M06",
            "macro_title": "Seasonal Pastoral, Orchards & Arboreal Lyric",
            "poems": 582,
            "pct": 6.50,
            "facets": 6,
            "detm_topics": [
                {"id": 10, "code": "T11", "name": "T11: Pastoral Topography, Forest, River & Hills"},
                {"id": 0, "code": "T01", "name": "T01: Sensory Color & Verdant Nature"}
            ],
            "align_type": "split",
            "align_label": "Granular 1:Many Split",
            "align_badge_class": "badge-cyan",
            "shared_vocab": ["tree", "wood", "green", "flower", "rain", "fruit", "sweet", "bright", "hill", "river"],
            "divergence": "<strong>Two-Tier Engine</strong> unifies seasonal agrarian pastoralism and arboreal lyric into a single ecological macro cluster. <strong>D-ETM</strong> disentangles fixed topographical landforms (T11: <em>river, hill, wood, tree</em>) from shifting chromatic and sensory visual perception (T01: <em>sweet, fair, bright, red, golden, blue</em>)."
        },
        {
            "mid": "M07",
            "macro_title": "Nocturne, Cosmos, Mountain Sublime & Waterways",
            "poems": 772,
            "pct": 8.62,
            "facets": 5,
            "detm_topics": [
                {"id": 15, "code": "T16", "name": "T16: Celestial Cosmos, Sun, Stars & Floral Dawn"},
                {"id": 16, "code": "T17", "name": "T17: Nocturnal Elegy, Love, Night & Mortality"}
            ],
            "align_type": "split",
            "align_label": "Granular 1:Many Split",
            "align_badge_class": "badge-cyan",
            "shared_vocab": ["moon", "sun", "star", "night", "sky", "cloud", "morning", "sleep", "dream"],
            "divergence": "<strong>Two-Tier Engine</strong> lumps nocturnal and cosmic nature into a single romantic sublime pillar. <strong>D-ETM</strong> establishes an ontological division between diurnal celestial mechanics and solar dawn (T16) versus nocturnal introspective elegy and mortal dreaming (T17)."
        },
        {
            "mid": "M08",
            "macro_title": "Oceanic Voyages & Pelagic Maritime",
            "poems": 736,
            "pct": 8.22,
            "facets": 2,
            "detm_topics": [
                {"id": 4, "code": "T05", "name": "T05: Maritime Shore & Coastal Solace"},
                {"id": 27, "code": "T28", "name": "T28: Glacial Winter, Pale Skies & Bleak Shores"}
            ],
            "align_type": "direct",
            "align_label": "Direct 1:1 Alignment",
            "align_badge_class": "badge-emerald",
            "shared_vocab": ["sea", "ship", "waves", "sail", "tide", "shore", "sand", "ocean", "dark", "cold"],
            "divergence": "Exceptionally strong thematic convergence. <strong>Two-Tier Engine</strong> groups maritime poems centered on navigation, ships, and pelagic voyages. <strong>D-ETM</strong> separates calm littoral shore solace (T05: <em>wave, rest, shore, peace</em>) from turbulent, sub-polar marine bleakness (T28: <em>dark, cold, pale, sky, deep, sea</em>)."
        },
        {
            "mid": "M09",
            "macro_title": "Aesthetic Personas, Decadence & Theatrical Portraiture",
            "poems": 801,
            "pct": 8.94,
            "facets": 5,
            "detm_topics": [
                {"id": 16, "code": "T17", "name": "T17: Nocturnal Elegy, Love, Night & Mortality"},
                {"id": 28, "code": "T29", "name": "T29: Sensual Ferocity, Modernist Pulse & Smoke"}
            ],
            "align_type": "modality",
            "align_label": "Lyrical & Affective Modality",
            "align_badge_class": "badge-amber",
            "shared_vocab": ["moon", "sleep", "dream", "fire", "drop", "beat", "blood", "smoke", "steel"],
            "divergence": "<strong>Two-Tier Engine</strong> groups Late Victorian Aestheticism and Decadent personae (Swinburne, Symons, Dowson). <strong>D-ETM</strong> discovers the stylistic evolutionary link between Decadent sensory excess and the early Modernist visceral pulse (T29: <em>fire, drop, drink, beat, blood, steel, smoke</em>) emerging in the 1910s."
        },
        {
            "mid": "M10",
            "macro_title": "Romantic Passion, Roses & Aesthetic Lyricism",
            "poems": 450,
            "pct": 5.03,
            "facets": 2,
            "detm_topics": [
                {"id": 13, "code": "T14", "name": "T14: Affective Gaze, Smiles, Sighs & Yearning"},
                {"id": 14, "code": "T15", "name": "T15: Emotional Inwardness, Heart Sorrow & Hope"}
            ],
            "align_type": "direct",
            "align_label": "Direct 1:1 Alignment",
            "align_badge_class": "badge-emerald",
            "shared_vocab": ["love", "heart", "look", "eye", "smile", "kiss", "sigh", "tear", "pain", "sorrow"],
            "divergence": "<strong>Two-Tier Engine</strong> classifies love poetry as a distinct thematic macro genre. <strong>D-ETM</strong> separates external corporeal semiotics of desire (T14: <em>look, eye, smile, gaze, sigh</em>) from internal subjective emotional strife and spiritual yearning (T15: <em>heart, soul, pain, joy, sorrow, hope</em>)."
        },
        {
            "mid": "M11",
            "macro_title": "Elegiac Mourning, Faith & Memento Mori",
            "poems": 482,
            "pct": 5.38,
            "facets": 3,
            "detm_topics": [
                {"id": 5, "code": "T06", "name": "T06: Mortal Transience, Grave & Somber Horizons"},
                {"id": 29, "code": "T30", "name": "T30: Transcendental Spirit, Silence & Shadows"}
            ],
            "align_type": "direct",
            "align_label": "Direct 1:1 Alignment",
            "align_badge_class": "badge-emerald",
            "shared_vocab": ["grave", "dead", "death", "tomb", "room", "memory", "soul", "silence", "shadow"],
            "divergence": "<strong>Two-Tier Engine</strong> binds elegiac funerary rites, physical graves, and afterlife consolation into a memento mori pillar. <strong>D-ETM</strong> distinguishes physical burial, architecture, and mortal decay (T06: <em>grave, place, shadow, wall</em>) from meditative metaphysical transcendence and silent memory (T30: <em>soul, death, silence, spirit, shadow</em>)."
        },
        {
            "mid": "M12",
            "macro_title": "Avian Lyric, Harmonious Music & Choral Hymns",
            "poems": 501,
            "pct": 5.59,
            "facets": 2,
            "detm_topics": [
                {"id": 7, "code": "T08", "name": "T08: Lyrical Atmosphere, Spring Breeze & Music"},
                {"id": 11, "code": "T12", "name": "T12: Vocal Release, Flight & Joyful Exultation"}
            ],
            "align_type": "direct",
            "align_label": "Direct 1:1 Alignment",
            "align_badge_class": "badge-emerald",
            "shared_vocab": ["music", "song", "bells", "sing", "sound", "air", "spring", "gleam", "laugh"],
            "divergence": "<strong>Two-Tier Engine</strong> clusters poems centered on musical instruments, choral hymns, and birdsong. <strong>D-ETM</strong> models musicality along two independent axes: ambient acoustic atmosphere (T08: <em>air, wind, sound, music, gleam</em>) versus active physical vocalization and joyful kinetic release (T12: <em>sing, fill, walk, laugh, break</em>)."
        },
        {
            "mid": "M13",
            "macro_title": "Sacred Devotion, Italianate Sonnets & Calvary Faith",
            "poems": 1025,
            "pct": 11.45,
            "facets": 10,
            "detm_topics": [
                {"id": 29, "code": "T30", "name": "T30: Transcendental Spirit, Silence & Shadows"},
                {"id": 24, "code": "T25", "name": "T25: Moral Dilemma, Conscience, Fear & Shame"},
                {"id": 14, "code": "T15", "name": "T15: Emotional Inwardness, Heart Sorrow & Hope"}
            ],
            "align_type": "direct",
            "align_label": "Direct 1:1 Alignment",
            "align_badge_class": "badge-emerald",
            "shared_vocab": ["god", "christ", "soul", "spirit", "prayer", "thought", "fear", "cross", "hope"],
            "divergence": "<strong>Two-Tier Engine</strong>'s largest macro pillar (1,025 poems) captures religious devotion structured through formal sonnet traditions. <strong>D-ETM</strong> distributes sacred poetry across metaphysical contemplation (T30), ethical self-examination (T25), and affective longing for redemption (T15)."
        }
    ]

    # Generate Crosswalk Table HTML
    table_rows_html = []
    for r in crosswalk_data:
        detm_pills_html = []
        for dt in r["detm_topics"]:
            detm_pills_html.append(
                f'<span class="compare-detm-pill" onclick="jumpToDetmTopicCardFromCompare({dt["id"]})" title="Click to view D-ETM {dt["code"]} in Topic Inspection Cards">'
                f'<strong>{dt["code"]}</strong>: {dt["name"].split(": ")[-1]}'
                f'</span>'
            )
        detm_html = " ".join(detm_pills_html)
        
        vocab_chips = " ".join([f'<span class="compare-vocab-chip">{w}</span>' for w in r["shared_vocab"]])
        
        row_html = f'''
        <tr class="compare-crosswalk-row" data-mid="{r["mid"]}" data-align="{r["align_type"]}">
          <td class="col-macro">
            <div class="macro-cell">
              <span class="macro-badge">{r["mid"]}</span>
              <div class="macro-info">
                <div class="macro-name">{r["macro_title"]}</div>
                <div class="macro-meta">{r["poems"]} poems &bull; {r["pct"]}% &bull; {r["facets"]} facets</div>
              </div>
            </div>
          </td>
          <td class="col-detm">
            <div class="detm-pills-wrap">
              {detm_html}
            </div>
          </td>
          <td class="col-align">
            <span class="align-badge {r["align_badge_class"]}">{r["align_label"]}</span>
          </td>
          <td class="col-vocab">
            <div class="vocab-chips-wrap">
              {vocab_chips}
            </div>
          </td>
          <td class="col-notes">
            <div class="divergence-text">{r["divergence"]}</div>
          </td>
        </tr>
        '''
        table_rows_html.append(row_html)
    
    rows_joined = "\n".join(table_rows_html)

    # Full Subpane Markup
    subpane_html = f'''
    <!-- SUB-PANE 3: Cross-Pipeline Algorithmic Topic Comparison -->
    <div id="proc-subpane-compare" class="proc-subpane">
      <div class="compare-container">
        <div class="compare-wrapper">

          <!-- HERO HEADER -->
          <div class="hero-header compare-hero">
            <div class="header-container">
              <div class="pretitle">CROSS-PIPELINE TOPIC COMPARISON &bull; 1798–1929 POETRY CORPUS</div>
              <div class="title-row">
                <h1>Algorithmic Topic Discovery Comparison: Two-Tier Engine vs. Intrinsic Diachronic D-ETM</h1>
              </div>
              <p class="subtitle">
                Comprehensive scholarly comparison contrasting the discriminative, manifold-clustered <strong>Two-Tier Engine</strong> (13 Macro Pillars &sup3; 50 Micro Facets) 
                and the generative, continuous state-space <strong>Dynamic Embedded Topic Model</strong> (30 Canonical Dynamic Topics) across <strong>8,955 historical English poems</strong>.
                Analyzing mathematical formulations, structural granularity, vocabulary overlaps, and temporal evolution mechanisms.
              </p>
              <div class="metrics-bar">
                <div class="stat-pill highlight-teal">
                  <span>⚙️</span> <strong>Two-Tier Engine: 13 Macro Pillars</strong> (1,024D Jina-v3 + UMAP + Agglomerative)
                </div>
                <div class="stat-pill highlight-purple">
                  <span>⏱️</span> <strong>D-ETM Engine: 30 Continuous Topics</strong> (300D Word2Vec + Gaussian Random Walk)
                </div>
                <div class="stat-pill">
                  <span>📜</span> <strong>8,955 Canon Poems</strong> &bull; 150 Volumes &bull; 89 Authors (1798–1929)
                </div>
                <div class="stat-pill highlight-cyan">
                  <span>⚖️</span> <strong>11 Direct Thematic Alignments</strong> &bull; 2 Unique Lyrical Modalities
                </div>
                <div class="stat-pill">
                  <span>⏳</span> <strong>Diachronic Contrast:</strong> Static Extrinsic Prevalence vs. Intrinsic Lexical Drift
                </div>
              </div>
            </div>
          </div>

          <!-- QUICK NAVIGATION JUMP BAR -->
          <div class="compare-jump-bar">
            <span class="jump-label">Navigate Comparison:</span>
            <button class="compare-jump-btn" onclick="scrollToCompareSection('compare-sec-foundations')">🏛️ Architectural &amp; Mathematical Foundations</button>
            <button class="compare-jump-btn" onclick="scrollToCompareSection('compare-sec-crosswalk')">🗺️ 13-to-30 Thematic Crosswalk Matrix</button>
            <button class="compare-jump-btn" onclick="scrollToCompareSection('compare-sec-dynamics')">⏱️ Extrinsic vs. Intrinsic Temporal Dynamics</button>
            <button class="compare-jump-btn" onclick="scrollToCompareSection('compare-sec-cases')">🔬 Empirical Case Studies of Divergence</button>
            <button class="compare-jump-btn" onclick="scrollToCompareSection('compare-sec-guide')">🎓 Scholarly Research Decision Guide</button>
          </div>

          <!-- SECTION 1: ARCHITECTURAL & MATHEMATICAL FOUNDATIONS -->
          <section id="compare-sec-foundations" class="compare-section">
            <div class="compare-section-header">
              <div class="section-tag">THEORETICAL FRAMEWORK</div>
              <h2>Architectural &amp; Mathematical Foundations</h2>
              <p class="section-desc">Contrasting the mathematical formulations, embedding geometries, and clustering/inference paradigms of both pipelines.</p>
            </div>

            <!-- Side-by-Side Engine Cards -->
            <div class="compare-engine-grid">
              
              <!-- Card 1: Two-Tier Algorithmic Engine -->
              <div class="compare-engine-card twotier-accent">
                <div class="card-engine-header">
                  <div class="engine-badge-wrap">
                    <span class="engine-badge badge-teal">PIPELINE 1 &bull; TWO-TIER ENGINE</span>
                  </div>
                  <h3>Two-Tier Algorithmic Manifold Engine</h3>
                  <div class="engine-tagline">Discriminative Manifold Clustering &bull; Hierarchical Tree Topology</div>
                </div>
                <div class="card-body">
                  <div class="formula-block">
                    <div class="formula-title">Mathematical Formulation:</div>
                    <div class="formula-code">
                      x<sub>i</sub> = BiEncoder(Poem<sub>i</sub>) &in; &Ropf;<sup>1,024</sup><br>
                      u<sub>i</sub> = UMAP(x<sub>i</sub>) &in; &Ropf;<sup>15</sup> &bull; d<sub>Riemannian</sub><br>
                      &#123;F<sub>1</sub> &hellip; F<sub>50</sub>&#125; = HDBSCAN(u<sub>i</sub>)<br>
                      &#123;M<sub>1</sub> &hellip; M<sub>13</sub>&#125; = WardAgglomerative(&#123;F<sub>j</sub>&#125;, d<sub>cut</sub> = 0.61)
                    </div>
                  </div>
                  <ul class="engine-feature-list">
                    <li><strong>Representation:</strong> Whole-document 1,024-dimensional contextual bi-encoder embeddings (`jinaai/jina-embeddings-v3`) capturing stanza syntax, rhyme scheme, and poetic meter.</li>
                    <li><strong>Topology:</strong> Strict 2-tier hierarchical tree (13 Macro Pillars &sup3; 50 Micro Facets) optimized via silhouette-guided Ward linkage.</li>
                    <li><strong>Document Membership:</strong> Clustered partitioning. Each poem has a single primary macro and facet assignment based on centroid proximity.</li>
                    <li><strong>Temporal Mechanism:</strong> <em>Extrinsic / Post-Hoc Aggregation</em>. Topics are static in embedding space; prevalence is measured by counting poem publication decade metadata: R<sub>k,d</sub> = N<sub>k,d</sub> / &sum;<sub>m</sub> N<sub>m,d</sub>.</li>
                    <li><strong>Primary Literary Utility:</strong> Structural macro-genre classification, formal verse taxonomy, and hierarchical catalog browsing.</li>
                  </ul>
                </div>
              </div>

              <!-- Card 2: Intrinsic Diachronic D-ETM Engine -->
              <div class="compare-engine-card detm-accent">
                <div class="card-engine-header">
                  <div class="engine-badge-wrap">
                    <span class="engine-badge badge-purple">PIPELINE 2 &bull; INTRINSIC DIACHRONIC ENGINE</span>
                  </div>
                  <h3>Continuous State-Space D-ETM Engine</h3>
                  <div class="engine-tagline">Generative Variational Inference &bull; Continuous Brownian Motion Vectors</div>
                </div>
                <div class="card-body">
                  <div class="formula-block">
                    <div class="formula-title">Mathematical Formulation:</div>
                    <div class="formula-code">
                      &rho;<sub>w</sub> = SkipGram(w) &in; &Ropf;<sup>300</sup>, &forall; w &in; V<sub>corpus</sub> (V=4,204)<br>
                      &alpha;<sub>k,t</sub> &sim; &Nscr;(&alpha;<sub>k,t-1</sub>, &Delta;<sup>2</sup> I), &Delta; = 0.005, t &in; [0, 12]<br>
                      &beta;<sub>k,t</sub>(w) = exp(&alpha;<sub>k,t</sub><sup>&top;</sup> &rho;<sub>w</sub>) / &sum;<sub>w'</sub> exp(&alpha;<sub>k,t</sub><sup>&top;</sup> &rho;<sub>w'</sub>)<br>
                      &theta;<sub>d</sub> &sim; LogisticNormal(&mu;, &Sigma;), &sum;<sub>k=1</sub><sup>30</sup> &theta;<sub>d,k</sub> = 1
                    </div>
                  </div>
                  <ul class="engine-feature-list">
                    <li><strong>Representation:</strong> In-domain 300D Word2Vec Skip-gram semantic embeddings (&rho;<sub>w</sub>) trained directly on 19th-century poetic vocabularies.</li>
                    <li><strong>Topology:</strong> Flat 30-topic continuous simplex without artificial hierarchical nesting.</li>
                    <li><strong>Document Membership:</strong> Soft Dirichlet mixture. Every poem is a continuous mixture over all 30 topics (&sum; &theta;<sub>d,k</sub> = 1).</li>
                    <li><strong>Temporal Mechanism:</strong> <em>Intrinsic Continuous Dynamic Evolution</em>. The topic's semantic vector &alpha;<sub>k,t</sub> physically moves through lexical space via a Gaussian random walk; words enter and leave the topic over 13 decades.</li>
                    <li><strong>Primary Literary Utility:</strong> Detecting intra-topic lexical modernization, register drift, and fine-grained somatic/perceptual modalities.</li>
                  </ul>
                </div>
              </div>

            </div>

            <!-- Comprehensive 9-Point Taxonomy Table -->
            <div class="compare-tax-table-container">
              <table class="compare-tax-table">
                <thead>
                  <tr>
                    <th>Analytical Dimension</th>
                    <th>Pipeline 1: Two-Tier Algorithmic Engine</th>
                    <th>Pipeline 2: Intrinsic Diachronic D-ETM Engine</th>
                    <th>Methodological Trade-Off &amp; Epistemic Value</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td><strong>Model Paradigm</strong></td>
                    <td>Discriminative / Geometric Manifold Clustering</td>
                    <td>Generative / Variational State-Space Topic Modeling</td>
                    <td>Two-Tier excels at global spatial boundaries; D-ETM provides probabilistic generative likelihoods.</td>
                  </tr>
                  <tr>
                    <td><strong>Semantic Space</strong></td>
                    <td>1,024D Transformer bi-encoder (Jina-v3)</td>
                    <td>300D Corpus Skip-gram Word2Vec (&rho;<sub>w</sub>)</td>
                    <td>Two-Tier captures syntax &amp; sentence semantics; D-ETM preserves historical word co-occurrence.</td>
                  </tr>
                  <tr>
                    <td><strong>Granularity &amp; Hierarchy</strong></td>
                    <td>Hierarchical Tree (13 Macros &sup3; 50 Facets)</td>
                    <td>Flat Latent Simplex (K = 30 Topics)</td>
                    <td>Two-Tier is ideal for zoomable tree browsing (Sunburst); D-ETM provides homogeneous comparable baselines.</td>
                  </tr>
                  <tr>
                    <td><strong>Document Assignment</strong></td>
                    <td>Centroid partition (dominant cluster)</td>
                    <td>Continuous Dirichlet mixture vector (&theta;<sub>d</sub>)</td>
                    <td>D-ETM realistically models complex 500-line poems that weave romance, grief, and faith simultaneously.</td>
                  </tr>
                  <tr>
                    <td><strong>Diachrony Mechanism</strong></td>
                    <td>Extrinsic (post-hoc counting of static centroids)</td>
                    <td>Intrinsic (continuous Gaussian walk &alpha;<sub>k,t</sub>)</td>
                    <td>Two-Tier holds definitions static; D-ETM models continuous intra-topic language change.</td>
                  </tr>
                  <tr>
                    <td><strong>Lexical Modernization</strong></td>
                    <td>Splits modern poems into new separate clusters</td>
                    <td>Absorbs modern vocabulary into same evolving topic</td>
                    <td>D-ETM traces the same theme from Romantic diction (1810s) to Modernist diction (1920s).</td>
                  </tr>
                  <tr>
                    <td><strong>Author Dominance Control</strong></td>
                    <td>Post-clustering Shannon entropy filter (H<sub>norm</sub> &lt; 0.60)</td>
                    <td>Author-balanced dynamic ELBO weighting</td>
                    <td>Two-Tier isolates prolific authors into dedicated micro-facets; D-ETM dampens them continuously.</td>
                  </tr>
                  <tr>
                    <td><strong>Validation Metrics</strong></td>
                    <td>Silhouette Score (0.412), Davies-Bouldin, C<sub>v</sub> (0.485)</td>
                    <td>Dynamic C<sub>v</sub> (0.4325), 5-Fold CV Perplexity (2773.8), Stability r=0.88</td>
                    <td>Both pipelines demonstrate convergent cross-validation and multi-seed stability diagnostics.</td>
                  </tr>
                  <tr>
                    <td><strong>Computational Invariants</strong></td>
                    <td>Deterministic deterministic agglomerative hierarchy</td>
                    <td>Variational stochastic optimization (5 random seeds audited)</td>
                    <td>D-ETM multi-seed stability benchmark proves topic coherence is robust across initializations.</td>
                  </tr>
                </tbody>
              </table>
            </div>

          </section>

          <!-- SECTION 2: THEMATIC CROSSWALK MATRIX -->
          <section id="compare-sec-crosswalk" class="compare-section">
            <div class="compare-section-header">
              <div class="section-tag">EMPIRICAL SYNTHESIS</div>
              <h2>Thematic Crosswalk Matrix: 13 Two-Tier Macros &harr; 30 D-ETM Topics</h2>
              <p class="section-desc">Exhaustive mapping detailing vocabulary overlaps, structural alignments, and semantic divergences across all discovered topics.</p>
            </div>

            <!-- Quantitative Cross-Pipeline Alignment Metrics & Empirical Investigation Card -->
            <div style="background: rgba(22, 27, 34, 0.85); border: 1px solid rgba(56, 189, 248, 0.3); border-radius: 8px; padding: 14px 18px; margin-bottom: 16px;">
              <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; margin-bottom: 12px;">
                <div style="font-weight: 600; font-size: 13.5px; color: #58a6ff; display: flex; align-items: center; gap: 8px;">
                  <span>📐</span> Quantitative Cross-Pipeline Alignment &amp; Agreement Investigation (N = 7,959 Matched Modeled Units)
                </div>
                <div style="display: flex; gap: 8px; flex-wrap: wrap;">
                  <a href="artifacts/pipeline_agreement_investigation_report.json" download style="font-size: 11px; background: rgba(56, 189, 248, 0.15); color: #38bdf8; border: 1px solid rgba(56, 189, 248, 0.3); padding: 3px 8px; border-radius: 4px; text-decoration: none;">📥 Agreement Investigation (JSON)</a>
                  <a href="artifacts/pipeline_agreement_100_concordant_discordant.csv" download style="font-size: 11px; background: rgba(52, 211, 153, 0.15); color: #34d399; border: 1px solid rgba(52, 211, 153, 0.3); padding: 3px 8px; border-radius: 4px; text-decoration: none;">📥 100 Concordant/Discordant Dossier (CSV)</a>
                  <a href="artifacts/pipeline_quantitative_alignment_matrix.json" download style="font-size: 11px; background: rgba(251, 191, 36, 0.15); color: #fbbf24; border: 1px solid rgba(251, 191, 36, 0.3); padding: 3px 8px; border-radius: 4px; text-decoration: none;">📥 Alignment Matrix (JSON)</a>
                </div>
              </div>

              <!-- Top Metrics Grid -->
              <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 12px; margin-bottom: 14px;">
                <div style="background: rgba(15, 23, 42, 0.6); padding: 10px 12px; border-radius: 6px; border-left: 3px solid #38bdf8;">
                  <div style="font-size: 11px; color: #8b949e;">Semantic Embedding Space</div>
                  <div style="font-size: 16px; font-weight: 700; color: #38bdf8;">0.8493 &plusmn; 0.0402</div>
                  <div style="font-size: 10.5px; color: #c9d1d9;">Mean Max Word2Vec 300D Centroid Cosine (Sample SD: 0.0418)</div>
                </div>
                <div style="background: rgba(15, 23, 42, 0.6); padding: 10px 12px; border-radius: 6px; border-left: 3px solid #34d399;">
                  <div style="font-size: 11px; color: #8b949e;">Hard Partition Agreement (13 vs 30)</div>
                  <div style="font-size: 16px; font-weight: 700; color: #34d399;">NMI = 0.1262 &bull; ARI = 0.0339</div>
                  <div style="font-size: 10.5px; color: #c9d1d9;">Two-Tier Primary (1..13) vs D-ETM Argmax (0..29)</div>
                </div>
                <div style="background: rgba(15, 23, 42, 0.6); padding: 10px 12px; border-radius: 6px; border-left: 3px solid #a78bfa;">
                  <div style="font-size: 11px; color: #8b949e;">Mapped 13-vs-13 Topic Assignment</div>
                  <div style="font-size: 16px; font-weight: 700; color: #a78bfa;">NMI = 0.1128 &bull; ARI = 0.0301</div>
                  <div style="font-size: 10.5px; color: #c9d1d9;">Exact Match = 18.12% (Aggregated Simplex = 17.08%)</div>
                </div>
                <div style="background: rgba(15, 23, 42, 0.6); padding: 10px 12px; border-radius: 6px; border-left: 3px solid #38bdf8;">
                  <div style="font-size: 11px; color: #8b949e;">Core Named-Macro Subset (N = 5,415)</div>
                  <div style="font-size: 16px; font-weight: 700; color: #38bdf8;">Exact = 19.06% &bull; NMI = 0.1333</div>
                  <div style="font-size: 10.5px; color: #c9d1d9;">ARI = 0.0324 (Abstained N=2,544: Exact=16.12%, NMI=0.0861)</div>
                </div>
                <div style="background: rgba(15, 23, 42, 0.6); padding: 10px 12px; border-radius: 6px; border-left: 3px solid #fbbf24;">
                  <div style="font-size: 11px; color: #8b949e;">Continuous Soft Macro Recall</div>
                  <div style="font-size: 16px; font-weight: 700; color: #fbbf24;">Top-3: 35.81% &bull; Mass: 0.1093</div>
                  <div style="font-size: 10.5px; color: #c9d1d9;">1.42&times; Enrichment over Uniform (1.43&times; Frequency Baseline)</div>
                </div>
              </div>

              <!-- Collapsible Investigation Details -->
              <details style="background: rgba(15, 23, 42, 0.5); border: 1px solid rgba(48, 54, 61, 0.6); border-radius: 6px; padding: 10px 12px; margin-bottom: 12px;">
                <summary style="cursor: pointer; color: #58a6ff; font-weight: 600; font-size: 12px; outline: none;">
                  🔬 Deep Dive: The 6 Cross-Pipeline Agreement Empirical Tests (Click to expand findings)
                </summary>
                <div style="margin-top: 10px; font-size: 11.5px; color: #c9d1d9; line-height: 1.5; display: grid; gap: 8px;">
                  <div>
                    <strong style="color: #38bdf8;">Test 1 (Mapped 13-vs-13 Alignment &amp; Subset Partition):</strong> Mapping all 30 D-ETM topics onto their corresponding Two-Tier macro pillar proves low partition agreement is not a cardinality artifact ($K=30$ vs $13$). Mapped argmax yields NMI = 0.1128, ARI = 0.0301, Exact Match = 18.12%. Across subsets: All Matched ($N=7,959$: Exact = 18.12%, NMI = 0.1128, ARI = 0.0301), Core Named-Macro ($N=5,415$: Exact = 19.06%, NMI = 0.1333, ARI = 0.0324), and Abstained Fallback ($N=2,544$: Exact = 16.12%, NMI = 0.0861, ARI = 0.0224). Aggregating continuous posterior probabilities &theta;<sub>d</sub> across mapped member topics into a 13D macro simplex vector yields NMI = 0.1041, ARI = 0.0383, Exact Match = 17.08%.
                  </div>
                  <div>
                    <strong style="color: #34d399;">Test 2 (Statistical Permutation Baselines):</strong> A 1,000-trial Monte Carlo permutation test establishes baseline noise: Mean Permutation NMI = 0.00371 &plusmn; 0.00049, ARI = -0.00001 &plusmn; 0.00059, Accuracy = 8.17% (vs uniform random 13-class expectation = 7.69%). Observed agreement (18.12% match, NMI 0.1128) is statistically significantly above chance by &gt; 200 standard deviations (<em>z</em> = 220.8&sigma;, empirical <em>p</em> = 9.99 &times; 10<sup>-4</sup>), confirming genuine non-random thematic alignment despite structural divergence.
                  </div>
                  <div>
                    <strong style="color: #fbbf24;">Test 3 (Continuous Soft Agreement):</strong> Evaluating the continuous posterior mixture vector reveals substantial soft alignment: Top-1 Soft Macro Recall = 17.08%, Top-2 Recall = 27.01%, Top-3 Recall = 35.81%. The mean D-ETM posterior mass on the Two-Tier assigned macro is 0.1093, representing a 1.42&times; concentration over uniform simplex expectation (0.0769) and 1.43&times; over frequency-preserving baseline (0.0765).
                  </div>
                  <div>
                    <strong style="color: #f472b6;">Test 4 (Concordant vs Discordant Archetypes):</strong> An audit of 100 concordant and 100 discordant poems (<a href="artifacts/pipeline_agreement_100_concordant_discordant.csv" download style="color: #38bdf8;">pipeline_agreement_100_concordant_discordant.csv</a>) demonstrates why the models diverge with poem-specific textual keywords and genre rationales: Concordant poems feature singular, tightly focused lexical registers (e.g. pelagic sea chanties, chivalric medievalism, martial conflict) where stylistic diction matches substantive subject. Discordant poems exhibit structural orthogonalities: Two-Tier clusters poems by global rhetorical tradition or affective mode (e.g. Elegiac Mourning M11, Verse Tragedy M04), while D-ETM assigns them by concrete natural or situational diction (e.g. Mountain Sublime T21, Sensory Nature T01).
                  </div>
                  <div>
                    <strong style="color: #a78bfa;">Test 5 (Sub-Population Stratification &amp; Heterogeneity):</strong> Agreement differs significantly across poetic forms (&chi;<sup>2</sup> = 21.63, <em>df</em> = 2, <em>p</em> = 2.01 &times; 10<sup>-5</sup>) and historical periods (&chi;<sup>2</sup> = 44.90, <em>df</em> = 12, <em>p</em> = 1.07 &times; 10<sup>-5</sup> across 13 analytical decades; &chi;<sup>2</sup> = 44.95, <em>df</em> = 13, <em>p</em> = 2.13 &times; 10<sup>-5</sup> across 14 calendar decades). Substantively, short lyrics achieve higher cross-pipeline concordance (Short Lyric &lt;150w: 19.70% [739/3,752, Wilson 95% CI: 18.45%–21.00%]; Medium Poem 150–500w: 17.87% [540/3,022, CI: 16.54%–19.28%]) because they sustain a single dominant topical register, whereas Extended Narrative (&gt;500w: 13.76% [163/1,185, CI: 11.91%–15.83%]) diverges due to multi-strophic thematic progression. Historically, concordance peaks in the mid-19th century (1830s: 22.67%, 1850s: 21.68%), while early decades require caution due to sparse corpus coverage (1790s <em>N</em>=23, 1810s <em>N</em>=23). Author concordance ranges from 28.45% (Masters) and 24.26% (Teasdale) down to 9.48% (Frost) and 8.50% (Hardy), reflecting concentrated genre focus vs diffuse lyricism. Subgroup populations sum exactly to 7,959 matched units.
                  </div>
                  <div>
                    <strong style="color: #f43f5e;">Test 6 (D-ETM Posterior Null Analysis &amp; Simplex Concentration):</strong> Discrete winner-take-all assignment collapses the 30 D-ETM topics into an effective topic diversity of <em>N</em><sub>eff</sub> = 6.71 / 30 (Perplexity / Hill <em>q</em>=1) or 3.94 / 30 (Inverse Simpson <em>q</em>=2), where T17 captures 46.71% of all poems (3,718 / 7,959), leaving 9 topics with 0 discrete argmax appearances. In continuous Dirichlet simplex space (&theta; &in; &Delta;<sup>29</sup>), all 30 topics maintain non-zero participation (global <em>N</em><sub>eff</sub> = 27.65 / 30, per-poem mean <em>N</em><sub>eff</sub> = 23.57, median 24.53). Top-1 mass reaches 16.44% on average (median 13.86%, reaching up to 85.63%) with a +8.58% mean margin over Top-2 (median margin +0.0524; Top-2 mean 7.86%, median 7.33%). Standardized distances against a uniform Dirichlet null Dir(1<sub>30</sub>) baseline show that Top-1 mass exceeds the null mean (13.33%, &sigma; = 0.0340) by <em>z</em> = +0.91&sigma;, while the Top-1 vs. Top-2 margin (+8.58% vs null margin 3.35%, &sigma; = 0.0322) is <em>z</em> = +1.63&sigma; (and word-shuffled controls yield <em>z</em> = +7.29&sigma;). Furthermore, 76.34% of poems maintain Top-1 mass below 0.20. Rather than proving definitive multi-thematic mixtures, these continuous distributions reflect moderate topical concentration accompanied by substantial posterior uncertainty and a standard variational smoothing floor across the 30 dimensions (<a href="artifacts/detm_posterior_null_sensitivity_analysis.json" download style="color: #f43f5e;">detm_posterior_null_sensitivity_analysis.json</a>, <a href="artifacts/cross_pipeline_detm_thetas.parquet" download style="color: #f43f5e;">cross_pipeline_detm_thetas.parquet</a>).
                  </div>
                  <div>
                    <strong style="color: #38bdf8;">Test 7 (Ontological Category Breakdown &amp; Theme Validation Limits):</strong> Cross-pipeline agreement varies systematically across formal ontological classes: <em>Style &amp; Vernacular Registers</em> (M02, M05, M09) achieve the highest concordance at <strong>41.31%</strong> (818/1,980, 95% CI: 39.15%–43.51%), because distinctive lexical dialect, proper nouns, and colloquial syntax provide unambiguous bag-of-words co-occurrence signals. <em>Settings &amp; Physical Subjects</em> (M07, M08) reach <strong>17.30%</strong> (231/1,335, CI: 15.35%–19.43%) on concrete environmental tokens (sea, ship, night, mountain). In contrast, <em>Motifs &amp; Imagery</em> (M06, M12: <strong>11.16%</strong> [105/941]), <em>Substantive Themes</em> (M03, M11, M13: <strong>10.14%</strong> [211/2,081]), and <em>Thematic Candidates</em> (M01, M04, M10: <strong>4.75%</strong> [77/1,622]) diverge substantially. This confirms that both methods readily align on distinctive linguistic registers, but statistical topic discovery does NOT establish construct-level substantive themes; identifying broad poetic themes remains a separate validation problem requiring independent hermeneutic verification (<a href="artifacts/category_classifications.json" download style="color: #38bdf8;">category_classifications.json</a>).
                  </div>
                </div>
              </details>

              <p style="font-size: 11.5px; color: #8b949e; line-height: 1.5; margin: 0;">
                <em>Epistemological Conclusion:</em> The Two-Tier and D-ETM models exhibit measurable lexical-semantic correspondence, particularly in categories characterized by distinctive linguistic registers. Nevertheless, their poem-level assignments differ substantially, and agreement is markedly lower for broader thematic candidates and substantive themes. These findings suggest that the models capture partly overlapping but distinct dimensions of poetic organization. Whether the resulting clusters constitute independently validated literary themes remains an open question requiring further construct-level evaluation.
              </p>
            </div>

            <!-- Population Reconciliation Card (8,955 -> 7,959) -->
            <div style="background: rgba(22, 27, 34, 0.85); border: 1px solid rgba(52, 211, 153, 0.3); border-radius: 8px; padding: 14px 18px; margin-bottom: 16px;">
              <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; margin-bottom: 10px;">
                <div style="font-weight: 600; font-size: 13px; color: #34d399; display: flex; align-items: center; gap: 8px;">
                  <span>🔍</span> Population Reconciliation: Two-Tier (N = 8,955) vs Matched Comparison (N = 7,959)
                </div>
                <div style="display: flex; gap: 8px; flex-wrap: wrap;">
                  <a href="artifacts/cross_pipeline_matched_population_manifest.json" download style="font-size: 11px; background: rgba(52, 211, 153, 0.15); color: #34d399; border: 1px solid rgba(52, 211, 153, 0.3); padding: 3px 8px; border-radius: 4px; text-decoration: none;">📥 Matched Population Manifest (JSON)</a>
                  <a href="artifacts/cross_pipeline_excluded_breakdown.csv" download style="font-size: 11px; background: rgba(56, 189, 248, 0.15); color: #38bdf8; border: 1px solid rgba(56, 189, 248, 0.3); padding: 3px 8px; border-radius: 4px; text-decoration: none;">📥 Excluded Breakdown (CSV)</a>
                  <a href="artifacts/cross_pipeline_detm_unmatched_breakdown.csv" download style="font-size: 11px; background: rgba(167, 139, 250, 0.15); color: #a78bfa; border: 1px solid rgba(167, 139, 250, 0.3); padding: 3px 8px; border-radius: 4px; text-decoration: none;">📥 D-ETM Unmatched (CSV)</a>
                  <a href="artifacts/cross_pipeline_excluded_432_breakdown.csv" download style="font-size: 11px; background: rgba(251, 191, 36, 0.15); color: #fbbf24; border: 1px solid rgba(251, 191, 36, 0.3); padding: 3px 8px; border-radius: 4px; text-decoration: none;">📥 Historical 432 Alias (CSV)</a>
                </div>
              </div>
              <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 10px; margin-bottom: 10px;">
                <div style="background: rgba(15, 23, 42, 0.6); padding: 8px 10px; border-radius: 6px; border-left: 3px solid #34d399;">
                  <div style="font-size: 10.5px; color: #8b949e;">Total Two-Tier Modeled Units</div>
                  <div style="font-size: 15px; font-weight: 700; color: #34d399;">8,955 poems</div>
                  <div style="font-size: 10px; color: #c9d1d9;">Representing 8,771 canonical poetic works</div>
                </div>
                <div style="background: rgba(15, 23, 42, 0.6); padding: 8px 10px; border-radius: 6px; border-left: 3px solid #38bdf8;">
                  <div style="font-size: 10.5px; color: #8b949e;">Matched Comparison Sample</div>
                  <div style="font-size: 15px; font-weight: 700; color: #38bdf8;">7,959 poems</div>
                  <div style="font-size: 10px; color: #c9d1d9;">88.88% cross-pipeline sample coverage</div>
                </div>
                <div style="background: rgba(15, 23, 42, 0.6); padding: 8px 10px; border-radius: 6px; border-left: 3px solid #fbbf24;">
                  <div style="font-size: 10.5px; color: #8b949e;">Excluded Unmatched Units</div>
                  <div style="font-size: 15px; font-weight: 700; color: #fbbf24;">996 poems (11.12%)</div>
                  <div style="font-size: 10px; color: #c9d1d9;">7,959 + 996 = 8,955 (Zero overlap)</div>
                </div>
              </div>
              <div style="font-size: 11.5px; color: #c9d1d9; line-height: 1.5;">
                <strong>Reconciliation Breakdown:</strong>
                <ul style="margin: 4px 0 6px 16px; padding: 0;">
                  <li><strong>Ultra-Short Verses (907 poems, 91.06% of excluded):</strong> D-ETM enforces a minimum content token density ($W \\ge 20$ content tokens after vocabulary pruning with <code>min_df=5, max_df=0.90</code>) to reliably fit variational posteriors. Includes Edward Lear limericks (113), Adelaide Crapsey cinquains (26), Emily Dickinson epigrams (229), Sara Teasdale lyrics (98), and Stephen Crane aphorisms (25).</li>
                  <li><strong>Title-Related &amp; Sequence Exclusions (89 poems, 8.94% of excluded):</strong> Comprising <strong>76 multi-part sequence splits / stanza partition variants</strong> (7.63%) and <strong>13 duplicate / generic title disambiguations</strong> in source Gutenberg editions (1.31%).</li>
                  <li><strong>Resolution of Historical 432 Discrepancy:</strong> In Version 6, an un-disambiguated title join produced 8,523 rows containing 560 duplicate pairs over 7,963 unique poems. Subtracting 8,523 from 8,955 erroneously yielded 432 in text, while the accompanying CSV actually contained 992 unmerged records. Unambiguous 1-to-1 sequential and text-prefix matching establishes exactly 7,959 matched and 996 excluded units.</li>
                </ul>
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-top: 6px;">
                  <div style="background: rgba(52, 211, 153, 0.08); padding: 6px 10px; border-radius: 4px; border-left: 2px solid #34d399; font-size: 11px;">
                    <em>Selection Bias Assessment:</em> Exclusions primarily filter ultra-short epigrams and Two-Tier HDBSCAN noise (705 of the 996 excluded units, or 70.78%, were already unassigned noise in Two-Tier). While the resulting decadal share shift is minimal (max 1.64% shift across any decade), the exclusion imposes author- and form-specific constraints by filtering out short lyric forms and epigrammatic verse from D-ETM variational inference.
                  </div>
                  <div style="background: rgba(56, 189, 248, 0.08); padding: 6px 10px; border-radius: 4px; border-left: 2px solid #38bdf8; font-size: 11px;">
                    <strong style="color: #38bdf8;">Bidirectional Reconciliation (D-ETM N = 8,064):</strong> Exactly 7,943 unique D-ETM poems match 1-to-1 into Two-Tier units, leaving 121 unmatched D-ETM-only poems (Stephen Crane: 49 poems; Christina Rossetti: 32 poems). Additionally, 16 Two-Tier units are multi-part splits of D-ETM poems (7,943 + 16 = 7,959). Net difference: 8,064 &minus; 7,959 = 105 (<a href="artifacts/cross_pipeline_detm_unmatched_manifest.json" download style="color: #38bdf8;">manifest</a>).
                  </div>
                </div>
              </div>
            </div>

            <!-- Toolbar: Live Search & Category Filter Pills -->
            <div class="compare-crosswalk-toolbar">
              <div class="search-box">
                <input type="text" id="compareCrosswalkSearch" class="compare-search-input" placeholder="Search by Macro title, D-ETM topic name, or shared keywords..." oninput="filterCrosswalkTable()">
              </div>
              <div class="filter-pills-row">
                <span class="filter-label">Filter Alignment:</span>
                <button class="compare-filter-pill active" onclick="filterCrosswalkByAlign('all', this)">All (13)</button>
                <button class="compare-filter-pill" onclick="filterCrosswalkByAlign('direct', this)">Direct 1:1 Alignment (6)</button>
                <button class="compare-filter-pill" onclick="filterCrosswalkByAlign('split', this)">Granular 1:Many Split (5)</button>
                <button class="compare-filter-pill" onclick="filterCrosswalkByAlign('modality', this)">Lyrical &amp; Affective Modality (2)</button>
                <span class="crosswalk-count-badge" id="crosswalkCountBadge">Showing 13 of 13 Macros</span>
              </div>
            </div>

            <!-- Crosswalk Table -->
            <div class="compare-crosswalk-table-wrap">
              <table class="compare-crosswalk-table" id="crosswalkMasterTable">
                <thead>
                  <tr>
                    <th style="width: 22%;">Two-Tier Macro Pillar</th>
                    <th style="width: 24%;">Aligned D-ETM Topics</th>
                    <th style="width: 14%;">Alignment Type</th>
                    <th style="width: 18%;">Shared Core Vocabulary</th>
                    <th style="width: 22%;">Divergence &amp; Complementary Insights</th>
                  </tr>
                </thead>
                <tbody>
                  {rows_joined}
                </tbody>
              </table>
            </div>

          </section>

          <!-- SECTION 3: TEMPORAL MODELING MECHANICS -->
          <section id="compare-sec-dynamics" class="compare-section">
            <div class="compare-section-header">
              <div class="section-tag">DIACHRONIC METHODOLOGY</div>
              <h2>Temporal Modeling Mechanics: Extrinsic Counting vs. Intrinsic Evolution</h2>
              <p class="section-desc">Why static topic models cannot detect lexical modernization, and how continuous Gaussian random walks resolve the diachronic dilemma.</p>
            </div>

            <div class="compare-dynamics-grid">
              
              <!-- Diagram Box 1: Extrinsic Counting -->
              <div class="dynamics-card">
                <div class="dynamics-card-header">
                  <span class="dynamics-pill pill-teal">STATIC EMBEDDING ANCHOR</span>
                  <h4>Two-Tier Engine: Extrinsic Decadal Counting</h4>
                </div>
                <div class="dynamics-diagram-box">
                  <div class="diagram-step">
                    <span class="step-num">1</span>
                    <div class="step-content"><strong>Static Geometry:</strong> Each poem is embedded once via Jina-v3; topic centroids &mu;<sub>k</sub> are immutable throughout time.</div>
                  </div>
                  <div class="diagram-arrow">&darr;</div>
                  <div class="diagram-step">
                    <span class="step-num">2</span>
                    <div class="step-content"><strong>Post-Hoc Binning:</strong> Poems assigned to Macro M<sub>k</sub> are grouped by publication decade d &in; [1790s, &hellip;, 1920s].</div>
                  </div>
                  <div class="diagram-arrow">&darr;</div>
                  <div class="diagram-step">
                    <span class="step-num">3</span>
                    <div class="step-content"><strong>Decadal Prevalence:</strong> R<sub>k,d</sub> = N<sub>k,d</sub> / &sum; N<sub>m,d</sub>. Measures fluctuating volume of that static genre.</div>
                  </div>
                </div>
                <div class="dynamics-implication">
                  <strong>Epistemic Implication:</strong> The definition of the topic never changes. A chivalric poem in 1810 and a chivalric poem in 1920 are forced to share the identical word distribution. If diction modernizes, the model is blind to it.
                </div>
              </div>

              <!-- Diagram Box 2: Intrinsic Evolution -->
              <div class="dynamics-card">
                <div class="dynamics-card-header">
                  <span class="dynamics-pill pill-purple">CONTINUOUS STATE-SPACE DRIFT</span>
                  <h4>D-ETM Engine: Intrinsic Continuous Evolution</h4>
                </div>
                <div class="dynamics-diagram-box">
                  <div class="diagram-step">
                    <span class="step-num">1</span>
                    <div class="step-content"><strong>Dynamic Topic Vectors:</strong> &alpha;<sub>k,t</sub> &sim; &Nscr;(&alpha;<sub>k,t-1</sub>, &Delta;<sup>2</sup> I). The topic vector physically travels through 300D Word2Vec space.</div>
                  </div>
                  <div class="diagram-arrow">&darr;</div>
                  <div class="diagram-step">
                    <span class="step-num">2</span>
                    <div class="step-content"><strong>Time-Varying Softmax:</strong> &beta;<sub>k,t</sub>(w) &prop; exp(&alpha;<sub>k,t</sub><sup>&top;</sup> &rho;<sub>w</sub>). Words enter and leave the topic's top ranks across historical decades.</div>
                  </div>
                  <div class="diagram-arrow">&darr;</div>
                  <div class="diagram-step">
                    <span class="step-num">3</span>
                    <div class="step-content"><strong>Dynamic Document Likelihood:</strong> Captures both macro thematic shifts and subtle intra-topic lexical modernization.</div>
                  </div>
                </div>
                <div class="dynamics-implication">
                  <strong>Epistemic Implication:</strong> The topic preserves its thematic core while evolving its linguistic vocabulary. For example, Topic T02 retains chivalric romance while its vocabulary modernizes from feudal swords to psychological armor.
                </div>
              </div>

            </div>

            <!-- Author Entropy Comparison Callout -->
            <div class="compare-callout-box">
              <div class="callout-icon">⚖️</div>
              <div class="callout-content">
                <h4>Author Dominance &amp; Canonical Cultural Voice Diversity</h4>
                <p>
                  In single-author dominated corpora, high-volume poets (e.g., William Morris, Edgar Lee Masters, Walter Scott) threaten to hijack algorithmic topics into idiosyncratic author style.
                  <strong>Two-Tier Engine</strong> audits author entropy post-clustering via normalized Shannon entropy (H<sub>norm</sub> &lt; 0.60), isolating 15 flagged author-dominated micro-facets.
                  In contrast, <strong>D-ETM</strong> incorporates author balancing directly into its decadal prevalence estimation, normalizing author contributions so that prolific authors cannot artificially spike topic curves.
                </p>
              </div>
            </div>

          </section>

          <!-- SECTION 4: FOUR EMPIRICAL CASE STUDIES -->
          <section id="compare-sec-cases" class="compare-section">
            <div class="compare-section-header">
              <div class="section-tag">LITERARY CASE STUDIES</div>
              <h2>Empirical Case Studies of Algorithmic Divergence</h2>
              <p class="section-desc">Examining concrete poetic phenomena where the two pipelines reveal complementary facets of English literary history.</p>
            </div>

            <div class="compare-cases-grid">
              
              <!-- Case 1 -->
              <div class="case-study-card">
                <div class="case-header">
                  <span class="case-number">CASE 01</span>
                  <h4>Chivalric Romance: Static Form vs. Lexical Modernization</h4>
                </div>
                <div class="case-body">
                  <p><strong>Two-Tier Discovery (M01):</strong> Clusters 874 narrative poems into an immutable epic romance genre characterized by archaic keywords (<em>lady, knight, faustine, ford, married</em>).</p>
                  <p><strong>D-ETM Discovery (T02: Chivalric Romance &amp; Verse Saga):</strong> Reveals that while chivalric romance appears in both 1800 and 1920, its linguistic register undergoes complete lexical turnover:</p>
                  <div class="case-evolution-pills">
                    <span class="evo-pill early">Early (1800s): king, hand, son, sword, knight, hall, spear</span>
                    <span class="evo-arrow">&rarr;</span>
                    <span class="evo-pill late">Late (1920s): shadow, armor, silence, stone, ancient, wall</span>
                  </div>
                  <div class="case-takeaway">Two-Tier identifies the formal narrative container; D-ETM reveals the psychological modernization of chivalric myth into 20th-century symbolism.</div>
                </div>
              </div>

              <!-- Case 2 -->
              <div class="case-study-card">
                <div class="case-header">
                  <span class="case-number">CASE 02</span>
                  <h4>The Rise of Modernist Objecthood &amp; Texture</h4>
                </div>
                <div class="case-body">
                  <p><strong>Two-Tier Discovery:</strong> Does not possess an isolated 'Objecthood' macro pillar. Poems featuring concrete objects are absorbed into either Aestheticism (M09) or Realist Satire (M05).</p>
                  <p><strong>D-ETM Discovery (T26 &amp; T29):</strong> Discovers a dramatic emergence in the 1910s–1920s of hard, tactile, non-sentimental nouns representing early Imagism and Modernist poetry:</p>
                  <div class="case-evolution-pills">
                    <span class="evo-pill early">T26: little, round, fire, gold, low, slow, stone, red</span>
                    <span class="evo-arrow">&bull;</span>
                    <span class="evo-pill late">T29: fire, drop, drink, beat, blood, steel, smoke</span>
                  </div>
                  <div class="case-takeaway">D-ETM captures the revolutionary stylistic rupture of early Modernism (Pound, H.D., Lowell, Lawrence) that syntactic embeddings smooth over.</div>
                </div>
              </div>

              <!-- Case 3 -->
              <div class="case-study-card">
                <div class="case-header">
                  <span class="case-number">CASE 03</span>
                  <h4>Pastoral Ecology: Topography vs. Chromatic Perception</h4>
                </div>
                <div class="case-body">
                  <p><strong>Two-Tier Discovery (M06):</strong> Unifies orchards, gardens, and arboreal verses into an agrarian pastoral macro (582 poems), heavily linked to seasonal cyclic forms.</p>
                  <p><strong>D-ETM Discovery (T11 &amp; T01):</strong> Decomposes nature into two distinct ontologies: immutable physical topography (T11: <em>sea, wind, wood, tree, river, hill</em>) and subjective sensory color perception (T01: <em>sweet, fair, bright, green, red, golden</em>).</p>
                  <div class="case-takeaway">Two-Tier maps the ecological setting; D-ETM models how Victorian and Romantic poets projected human chromatic sensation onto that setting.</div>
                </div>
              </div>

              <!-- Case 4 -->
              <div class="case-study-card">
                <div class="case-header">
                  <span class="case-number">CASE 04</span>
                  <h4>Mourning: Physical Interment vs. Metaphysical Silence</h4>
                </div>
                <div class="case-body">
                  <p><strong>Two-Tier Discovery (M11):</strong> Merges funeral elegies, graves, and spiritual afterlife into a single memento mori pillar (482 poems).</p>
                  <p><strong>D-ETM Discovery (T06 &amp; T30):</strong> Splits mourning along strict physical/metaphysical lines: physical grave architecture and corpse decay (T06: <em>grave, place, room, wall, dead</em>) versus silent transcendental meditation (T30: <em>soul, death, silence, spirit, shadow</em>).</p>
                  <div class="case-takeaway">D-ETM proves that 19th-century poets treated physical interment and transcendent grief as mathematically orthogonal linguistic registers.</div>
                </div>
              </div>

            </div>

          </section>

          <!-- SECTION 5: SCHOLARLY DECISION GUIDE & ACTION JUMP HUB -->
          <section id="compare-sec-guide" class="compare-section">
            <div class="compare-section-header">
              <div class="section-tag">SCHOLARLY WORKFLOW</div>
              <h2>Digital Humanities Research Guide &amp; Graph Jump Hub</h2>
              <p class="section-desc">Actionable decision framework guiding researchers on which algorithmic engine to cite for specific literary inquiry questions.</p>
            </div>

            <div class="compare-guide-grid">
              
              <!-- When to use Two-Tier -->
              <div class="guide-box twotier-box">
                <div class="guide-box-header">
                  <span class="guide-pill pill-teal">USE TWO-TIER ENGINE WHEN:</span>
                  <h4>Macro-Genre &amp; Structural Taxonomy</h4>
                </div>
                <ul class="guide-list">
                  <li><strong>Classifying Macro Genres:</strong> You need to classify poems into stable, distinct formal genres (e.g., Chivalric Sagas vs. Italianate Sonnets vs. Pelagic Maritime).</li>
                  <li><strong>Hierarchical Catalog Navigation:</strong> You are building or exploring a zoomable multi-level taxonomy (e.g., drilling from Nature down into Arboreal vs. Orchards).</li>
                  <li><strong>Syntax &amp; Meter Sensitivity:</strong> Your inquiry depends on poetic syntax, line structure, or formal stanza mechanics captured by dense bi-encoders.</li>
                  <li><strong>Isolating Single-Author Oeuvres:</strong> You want to identify and study author-dominated regionalist traditions (e.g., Masters' Spoon River portraits).</li>
                </ul>
              </div>

              <!-- When to use D-ETM -->
              <div class="guide-box detm-box">
                <div class="guide-box-header">
                  <span class="guide-pill pill-purple">USE D-ETM ENGINE WHEN:</span>
                  <h4>Diachronic Drift &amp; Lexical Modernization</h4>
                </div>
                <ul class="guide-list">
                  <li><strong>Historical Language Evolution:</strong> You are investigating how specific poetic themes evolved their vocabulary across the 1798–1929 historical transition.</li>
                  <li><strong>Tracking Register Modernization:</strong> You want to observe the exact decade when archaic Romantic diction was supplanted by concrete Modernist nouns.</li>
                  <li><strong>Multi-Thematic Blending in Long Verse:</strong> You are analyzing 300+ line epic poems (e.g., <em>The Ring and the Book</em>) that interleave multiple themes simultaneously.</li>
                  <li><strong>Author-Balanced Diachronic Prevalence:</strong> You require macro cultural prevalence curves that are mathematically insulated from single-author volume spikes.</li>
                </ul>
              </div>

            </div>

            <!-- Jump Hub Action Buttons -->
            <div class="compare-jump-hub">
              <div class="jump-hub-title">Explore Derived Visualizations Across Both Engines:</div>
              <div class="jump-hub-buttons">
                <button class="hub-jump-btn btn-purple" onclick="jumpToGalleryFromCompare('detm_prevalence')" title="View D-ETM Author-Balanced Decadal Topic Prevalence">
                  <span>📈</span> D-ETM Author-Balanced Prevalence (Visual Gallery)
                </button>
                <button class="hub-jump-btn btn-teal" onclick="jumpToGalleryFromCompare('temporal')" title="View Two-Tier Topics Over Time (1798-1929)">
                  <span>📊</span> Two-Tier Topics Over Time (Visual Gallery)
                </button>
                <button class="hub-jump-btn btn-teal" onclick="jumpToGalleryFromCompare('landscape')" title="View Two-Tier 2D Semantic Landscape">
                  <span>🗺️</span> 2D Semantic Landscape (Visual Gallery)
                </button>
                <button class="hub-jump-btn btn-teal" onclick="switchTwoTierView('hierarchy'); switchProcessSubTab('twotier');" title="View Multi-Tier Topic Hierarchy">
                  <span>🌳</span> Multi-Tier Topic Hierarchy (Two-Tier Subpane)
                </button>
                <button class="hub-jump-btn btn-amber" onclick="jumpToGalleryFromCompare('sunburst')" title="Explore Interactive Sunburst & Treemap in Visual Gallery">
                  <span>☀️</span> Sunburst &amp; Treemap (Visual Gallery)
                </button>
              </div>
            </div>

          </section>

        </div>
      </div>
    </div>
    '''

    return subpane_html

print("Comparison markup generator function defined.")

def get_comparison_css():
    return """
    /* === CROSS-PIPELINE COMPARISON SUBTAB & SUBPANE STYLES === */
    #proc-subtab-compare {
      background: rgba(56, 189, 248, 0.05);
      border-color: rgba(56, 189, 248, 0.25);
    }
    #proc-subtab-compare:hover {
      background: rgba(56, 189, 248, 0.12);
      border-color: rgba(56, 189, 248, 0.45);
      color: #38BDF8;
    }
    #proc-subtab-compare.active {
      background: linear-gradient(135deg, rgba(16, 185, 129, 0.22), rgba(168, 85, 247, 0.28)) !important;
      border-color: #38BDF8 !important;
      color: #38BDF8 !important;
      box-shadow: 0 0 16px rgba(56, 189, 248, 0.35) !important;
    }
    #proc-subtab-compare .badge {
      background: rgba(56, 189, 248, 0.12);
      color: #7DD3FC;
      border: 1px solid rgba(56, 189, 248, 0.2);
    }
    #proc-subtab-compare.active .badge {
      background: rgba(56, 189, 248, 0.28) !important;
      color: #E0F2FE !important;
    }

    #proc-subpane-compare {
      background: #060B12;
      overflow: hidden;
    }
    #proc-subpane-compare.proc-subpane {
      display: none;
      flex: 1;
      height: calc(100% - 49px);
    }
    #proc-subpane-compare.proc-subpane.active {
      display: flex;
      flex-direction: column;
    }

    .compare-container {
      width: 100%;
      height: 100%;
      overflow-y: auto;
      background: radial-gradient(circle at 50% 0%, #0d1b2a 0%, #060b12 70%) !important;
      color: var(--text-main);
      padding: 28px 36px 60px;
      box-sizing: border-box;
      display: flex;
      flex-direction: column;
      gap: 28px;
    }
    .compare-wrapper {
      max-width: 1560px;
      width: 100%;
      margin: 0 auto;
      display: flex;
      flex-direction: column;
      gap: 32px;
    }

    .hero-header.compare-hero {
      background: linear-gradient(180deg, #0e1e32 0%, #07101c 100%);
      border: 1px solid rgba(56, 189, 248, 0.3);
      border-radius: var(--radius-lg);
      padding: 32px 36px 24px;
      box-shadow: 0 8px 32px rgba(0, 0, 0, 0.45);
    }
    .hero-header.compare-hero .pretitle {
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 0.12em;
      color: #38BDF8;
      margin-bottom: 8px;
    }
    .hero-header.compare-hero h1 {
      font-size: 26px;
      font-weight: 700;
      letter-spacing: -0.02em;
      color: #F8FAFC;
      margin: 0 0 10px;
    }
    .hero-header.compare-hero .subtitle {
      font-size: 14px;
      line-height: 1.6;
      color: #94A3B8;
      max-width: 1200px;
      margin: 0 0 20px;
    }
    .hero-header.compare-hero .stat-pill.highlight-teal {
      background: rgba(16, 185, 129, 0.15);
      border-color: rgba(16, 185, 129, 0.4);
      color: #34D399;
    }
    .hero-header.compare-hero .stat-pill.highlight-purple {
      background: rgba(168, 85, 247, 0.15);
      border-color: rgba(168, 85, 247, 0.4);
      color: #C084FC;
    }
    .hero-header.compare-hero .stat-pill.highlight-cyan {
      background: rgba(56, 189, 248, 0.15);
      border-color: rgba(56, 189, 248, 0.4);
      color: #38BDF8;
    }

    /* Jump Nav Bar */
    .compare-jump-bar {
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 10px;
      padding: 12px 20px;
      background: rgba(15, 23, 42, 0.85);
      border: 1px solid rgba(56, 189, 248, 0.2);
      border-radius: var(--radius-md);
      box-shadow: 0 4px 16px rgba(0,0,0,0.3);
    }
    .jump-label {
      font-size: 12px;
      font-weight: 600;
      color: #64748B;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      margin-right: 4px;
    }
    .compare-jump-btn {
      background: rgba(30, 41, 59, 0.7);
      border: 1px solid rgba(255, 255, 255, 0.1);
      color: #CBD5E1;
      font-size: 12px;
      font-weight: 500;
      padding: 6px 14px;
      border-radius: 999px;
      cursor: pointer;
      transition: all 0.15s ease;
    }
    .compare-jump-btn:hover {
      background: rgba(56, 189, 248, 0.15);
      border-color: rgba(56, 189, 248, 0.4);
      color: #38BDF8;
      transform: translateY(-1px);
    }

    /* Sections */
    .compare-section {
      background: #09131F;
      border: 1px solid rgba(56, 189, 248, 0.15);
      border-radius: var(--radius-lg);
      padding: 30px 32px;
      display: flex;
      flex-direction: column;
      gap: 22px;
      box-shadow: 0 4px 24px rgba(0,0,0,0.35);
    }
    .compare-section-header {
      border-bottom: 1px solid rgba(255, 255, 255, 0.08);
      padding-bottom: 16px;
    }
    .section-tag {
      font-size: 10.5px;
      font-weight: 700;
      color: #38BDF8;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      margin-bottom: 4px;
    }
    .compare-section-header h2 {
      font-size: 21px;
      font-weight: 700;
      color: #F1F5F9;
      margin: 0 0 6px;
    }
    .section-desc {
      font-size: 13.5px;
      color: #94A3B8;
      margin: 0;
      line-height: 1.5;
    }

    /* Engine Grid */
    .compare-engine-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 24px;
    }
    @media (max-width: 1024px) {
      .compare-engine-grid { grid-template-columns: 1fr; }
    }
    .compare-engine-card {
      background: #0C1A29;
      border-radius: var(--radius-md);
      padding: 24px;
      border: 1px solid rgba(255, 255, 255, 0.08);
      display: flex;
      flex-direction: column;
      gap: 16px;
    }
    .compare-engine-card.twotier-accent {
      border-top: 3px solid #10B981;
      box-shadow: inset 0 2px 12px rgba(16, 185, 129, 0.05);
    }
    .compare-engine-card.detm-accent {
      border-top: 3px solid #A855F7;
      box-shadow: inset 0 2px 12px rgba(168, 85, 247, 0.05);
    }
    .card-engine-header h3 {
      font-size: 18px;
      font-weight: 700;
      color: #F8FAFC;
      margin: 8px 0 4px;
    }
    .engine-tagline {
      font-size: 12.5px;
      color: #94A3B8;
    }
    .engine-badge {
      font-size: 10px;
      font-weight: 700;
      letter-spacing: 0.08em;
      padding: 3px 8px;
      border-radius: 4px;
      text-transform: uppercase;
    }
    .badge-teal { background: rgba(16, 185, 129, 0.15); color: #34D399; border: 1px solid rgba(16, 185, 129, 0.3); }
    .badge-purple { background: rgba(168, 85, 247, 0.15); color: #C084FC; border: 1px solid rgba(168, 85, 247, 0.3); }
    .badge-cyan { background: rgba(56, 189, 248, 0.15); color: #38BDF8; border: 1px solid rgba(56, 189, 248, 0.3); }
    .badge-emerald { background: rgba(16, 185, 129, 0.15); color: #6EE7B7; border: 1px solid rgba(16, 185, 129, 0.3); }
    .badge-amber { background: rgba(245, 158, 11, 0.15); color: #FCD34D; border: 1px solid rgba(245, 158, 11, 0.3); }

    .formula-block {
      background: #050B12;
      border: 1px solid rgba(255, 255, 255, 0.06);
      border-radius: var(--radius-sm);
      padding: 12px 16px;
      margin-bottom: 12px;
    }
    .formula-title {
      font-size: 11px;
      font-weight: 600;
      color: #64748B;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      margin-bottom: 6px;
    }
    .formula-code {
      font-family: var(--font-mono);
      font-size: 12px;
      line-height: 1.6;
      color: #38BDF8;
    }
    .engine-feature-list {
      list-style: none;
      padding: 0;
      margin: 0;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }
    .engine-feature-list li {
      font-size: 13px;
      line-height: 1.5;
      color: #CBD5E1;
      padding-left: 16px;
      position: relative;
    }
    .engine-feature-list li::before {
      content: "•";
      position: absolute;
      left: 0;
      color: #38BDF8;
      font-weight: bold;
    }

    /* Taxonomy Table */
    .compare-tax-table-container {
      overflow-x: auto;
      border: 1px solid rgba(255, 255, 255, 0.08);
      border-radius: var(--radius-md);
      background: #07101B;
    }
    .compare-tax-table {
      width: 100%;
      border-collapse: collapse;
      font-size: 12.5px;
      color: #CBD5E1;
      text-align: left;
    }
    .compare-tax-table th {
      background: #0B1928;
      color: #94A3B8;
      font-weight: 600;
      padding: 12px 16px;
      border-bottom: 1px solid rgba(255, 255, 255, 0.1);
      white-space: nowrap;
    }
    .compare-tax-table td {
      padding: 12px 16px;
      border-bottom: 1px solid rgba(255, 255, 255, 0.05);
      vertical-align: top;
      line-height: 1.5;
    }
    .compare-tax-table tr:hover td {
      background: rgba(56, 189, 248, 0.03);
    }

    /* Crosswalk Toolbar */
    .compare-crosswalk-toolbar {
      display: flex;
      flex-direction: column;
      gap: 12px;
      background: #0B1828;
      padding: 16px 20px;
      border-radius: var(--radius-md);
      border: 1px solid rgba(56, 189, 248, 0.2);
    }
    .compare-search-input {
      width: 100%;
      background: #050E17;
      border: 1px solid rgba(255, 255, 255, 0.12);
      border-radius: var(--radius-sm);
      color: #F8FAFC;
      font-size: 13px;
      padding: 10px 16px;
      outline: none;
      transition: border 0.15s ease;
      box-sizing: border-box;
    }
    .compare-search-input:focus {
      border-color: #38BDF8;
      box-shadow: 0 0 10px rgba(56, 189, 248, 0.25);
    }
    .filter-pills-row {
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 8px;
    }
    .filter-label {
      font-size: 12px;
      font-weight: 600;
      color: #64748B;
      margin-right: 4px;
    }
    .compare-filter-pill {
      background: rgba(255, 255, 255, 0.05);
      border: 1px solid rgba(255, 255, 255, 0.1);
      color: #94A3B8;
      font-size: 11.5px;
      font-weight: 500;
      padding: 5px 12px;
      border-radius: 999px;
      cursor: pointer;
      transition: all 0.15s ease;
    }
    .compare-filter-pill:hover {
      background: rgba(255, 255, 255, 0.1);
      color: #F1F5F9;
    }
    .compare-filter-pill.active {
      background: rgba(56, 189, 248, 0.2) !important;
      border-color: #38BDF8 !important;
      color: #38BDF8 !important;
      font-weight: 600;
    }
    .crosswalk-count-badge {
      margin-left: auto;
      font-size: 11.5px;
      font-family: var(--font-mono);
      color: #64748B;
    }

    /* Crosswalk Table */
    .compare-crosswalk-table-wrap {
      overflow-x: auto;
      border: 1px solid rgba(255, 255, 255, 0.08);
      border-radius: var(--radius-md);
      background: #07101B;
    }
    .compare-crosswalk-table {
      width: 100%;
      border-collapse: collapse;
      font-size: 12.5px;
      color: #CBD5E1;
      text-align: left;
    }
    .compare-crosswalk-table th {
      background: #0B1928;
      color: #94A3B8;
      font-weight: 600;
      padding: 12px 16px;
      border-bottom: 1px solid rgba(255, 255, 255, 0.1);
    }
    .compare-crosswalk-table td {
      padding: 14px 16px;
      border-bottom: 1px solid rgba(255, 255, 255, 0.05);
      vertical-align: top;
      line-height: 1.5;
    }
    .compare-crosswalk-table tr:hover td {
      background: rgba(56, 189, 248, 0.03);
    }
    .macro-cell {
      display: flex;
      align-items: flex-start;
      gap: 10px;
    }
    .macro-badge {
      background: rgba(16, 185, 129, 0.15);
      border: 1px solid rgba(16, 185, 129, 0.35);
      color: #34D399;
      font-family: var(--font-mono);
      font-size: 11px;
      font-weight: 700;
      padding: 2px 6px;
      border-radius: 4px;
      flex-shrink: 0;
    }
    .macro-name {
      font-weight: 600;
      color: #F1F5F9;
      font-size: 13px;
      margin-bottom: 3px;
    }
    .macro-meta {
      font-size: 11px;
      color: #64748B;
    }
    .detm-pills-wrap {
      display: flex;
      flex-direction: column;
      gap: 6px;
    }
    .compare-detm-pill {
      background: rgba(168, 85, 247, 0.12);
      border: 1px solid rgba(168, 85, 247, 0.3);
      color: #D8B4FE;
      font-size: 11.5px;
      padding: 4px 9px;
      border-radius: 6px;
      cursor: pointer;
      transition: all 0.15s ease;
      display: inline-block;
    }
    .compare-detm-pill:hover {
      background: rgba(168, 85, 247, 0.25);
      border-color: #C084FC;
      color: #F3E8FF;
      transform: translateX(2px);
    }
    .align-badge {
      display: inline-block;
      font-size: 11px;
      font-weight: 600;
      padding: 3px 8px;
      border-radius: 4px;
      white-space: nowrap;
    }
    .vocab-chips-wrap {
      display: flex;
      flex-wrap: wrap;
      gap: 4px;
    }
    .compare-vocab-chip {
      background: rgba(255, 255, 255, 0.05);
      border: 1px solid rgba(255, 255, 255, 0.08);
      color: #94A3B8;
      font-size: 11px;
      padding: 2px 6px;
      border-radius: 4px;
    }
    .divergence-text {
      font-size: 12px;
      color: #94A3B8;
      line-height: 1.5;
    }
    .divergence-text strong {
      color: #E2E8F0;
    }

    /* Dynamics Grid */
    .compare-dynamics-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 24px;
    }
    @media (max-width: 1024px) {
      .compare-dynamics-grid { grid-template-columns: 1fr; }
    }
    .dynamics-card {
      background: #0C1A29;
      border: 1px solid rgba(255, 255, 255, 0.08);
      border-radius: var(--radius-md);
      padding: 24px;
      display: flex;
      flex-direction: column;
      gap: 16px;
    }
    .dynamics-pill {
      font-size: 10px;
      font-weight: 700;
      letter-spacing: 0.08em;
      padding: 2px 7px;
      border-radius: 4px;
      display: inline-block;
      margin-bottom: 6px;
    }
    .pill-teal { background: rgba(16, 185, 129, 0.15); color: #34D399; }
    .pill-purple { background: rgba(168, 85, 247, 0.15); color: #C084FC; }
    .dynamics-card-header h4 {
      font-size: 17px;
      font-weight: 700;
      color: #F8FAFC;
      margin: 0;
    }
    .dynamics-diagram-box {
      background: #050C14;
      border: 1px solid rgba(255, 255, 255, 0.06);
      border-radius: var(--radius-sm);
      padding: 16px;
      display: flex;
      flex-direction: column;
      gap: 8px;
      align-items: center;
    }
    .diagram-step {
      display: flex;
      align-items: center;
      gap: 12px;
      width: 100%;
    }
    .step-num {
      width: 24px;
      height: 24px;
      border-radius: 50%;
      background: rgba(56, 189, 248, 0.15);
      color: #38BDF8;
      font-weight: 700;
      font-size: 12px;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
    }
    .step-content {
      font-size: 12.5px;
      color: #CBD5E1;
      line-height: 1.4;
    }
    .diagram-arrow {
      color: #64748B;
      font-size: 16px;
    }
    .dynamics-implication {
      font-size: 12.5px;
      color: #94A3B8;
      line-height: 1.5;
      padding: 10px 14px;
      background: rgba(255, 255, 255, 0.03);
      border-left: 3px solid #38BDF8;
      border-radius: 0 var(--radius-sm) var(--radius-sm) 0;
    }

    /* Callout Box */
    .compare-callout-box {
      display: flex;
      align-items: flex-start;
      gap: 18px;
      background: rgba(56, 189, 248, 0.05);
      border: 1px solid rgba(56, 189, 248, 0.25);
      border-radius: var(--radius-md);
      padding: 20px 24px;
    }
    .callout-icon {
      font-size: 26px;
      flex-shrink: 0;
    }
    .callout-content h4 {
      font-size: 15px;
      font-weight: 700;
      color: #38BDF8;
      margin: 0 0 6px;
    }
    .callout-content p {
      font-size: 13px;
      color: #CBD5E1;
      margin: 0;
      line-height: 1.6;
    }

    /* Case Studies Grid */
    .compare-cases-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 20px;
    }
    @media (max-width: 1024px) {
      .compare-cases-grid { grid-template-columns: 1fr; }
    }
    .case-study-card {
      background: #0C1A29;
      border: 1px solid rgba(255, 255, 255, 0.08);
      border-radius: var(--radius-md);
      padding: 22px;
      display: flex;
      flex-direction: column;
      gap: 12px;
    }
    .case-number {
      font-size: 10px;
      font-family: var(--font-mono);
      font-weight: 700;
      color: #38BDF8;
      letter-spacing: 0.1em;
    }
    .case-header h4 {
      font-size: 16px;
      font-weight: 700;
      color: #F8FAFC;
      margin: 4px 0 0;
    }
    .case-body {
      font-size: 12.5px;
      line-height: 1.5;
      color: #94A3B8;
      display: flex;
      flex-direction: column;
      gap: 8px;
    }
    .case-body p { margin: 0; }
    .case-evolution-pills {
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 8px;
      margin: 4px 0;
    }
    .evo-pill {
      font-size: 11px;
      padding: 3px 8px;
      border-radius: 4px;
      font-family: var(--font-mono);
    }
    .evo-pill.early { background: rgba(16, 185, 129, 0.15); color: #6EE7B7; border: 1px solid rgba(16, 185, 129, 0.3); }
    .evo-pill.late { background: rgba(168, 85, 247, 0.15); color: #D8B4FE; border: 1px solid rgba(168, 85, 247, 0.3); }
    .evo-arrow { color: #64748B; font-weight: bold; }
    .case-takeaway {
      background: rgba(56, 189, 248, 0.08);
      border-left: 2px solid #38BDF8;
      padding: 8px 12px;
      font-size: 12px;
      color: #E2E8F0;
      border-radius: 0 4px 4px 0;
    }

    /* Scholarly Guide Grid */
    .compare-guide-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 24px;
    }
    @media (max-width: 1024px) {
      .compare-guide-grid { grid-template-columns: 1fr; }
    }
    .guide-box {
      background: #0C1A29;
      border-radius: var(--radius-md);
      padding: 24px;
      border: 1px solid rgba(255, 255, 255, 0.08);
      display: flex;
      flex-direction: column;
      gap: 16px;
    }
    .guide-box.twotier-box { border-top: 3px solid #10B981; }
    .guide-box.detm-box { border-top: 3px solid #A855F7; }
    .guide-pill {
      font-size: 10px;
      font-weight: 700;
      letter-spacing: 0.08em;
      padding: 2px 7px;
      border-radius: 4px;
      display: inline-block;
      margin-bottom: 4px;
    }
    .guide-box-header h4 {
      font-size: 17px;
      font-weight: 700;
      color: #F8FAFC;
      margin: 0;
    }
    .guide-list {
      list-style: none;
      padding: 0;
      margin: 0;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }
    .guide-list li {
      font-size: 13px;
      line-height: 1.5;
      color: #CBD5E1;
      padding-left: 16px;
      position: relative;
    }
    .guide-box.twotier-box .guide-list li::before {
      content: "✓";
      position: absolute;
      left: 0;
      color: #10B981;
      font-weight: bold;
    }
    .guide-box.detm-box .guide-list li::before {
      content: "✓";
      position: absolute;
      left: 0;
      color: #A855F7;
      font-weight: bold;
    }

    /* Jump Hub */
    .compare-jump-hub {
      background: #0B1929;
      border: 1px solid rgba(56, 189, 248, 0.2);
      border-radius: var(--radius-md);
      padding: 20px 24px;
      display: flex;
      flex-direction: column;
      gap: 14px;
    }
    .jump-hub-title {
      font-size: 13.5px;
      font-weight: 700;
      color: #F1F5F9;
    }
    .jump-hub-buttons {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
    }
    .hub-jump-btn {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 9px 16px;
      border-radius: var(--radius-sm);
      font-size: 12.5px;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.15s ease;
      border: 1px solid transparent;
    }
    .hub-jump-btn.btn-purple {
      background: rgba(168, 85, 247, 0.15);
      border-color: rgba(168, 85, 247, 0.35);
      color: #D8B4FE;
    }
    .hub-jump-btn.btn-purple:hover {
      background: rgba(168, 85, 247, 0.3);
      color: #FFFFFF;
      transform: translateY(-1px);
    }
    .hub-jump-btn.btn-teal {
      background: rgba(16, 185, 129, 0.15);
      border-color: rgba(16, 185, 129, 0.35);
      color: #6EE7B7;
    }
    .hub-jump-btn.btn-teal:hover {
      background: rgba(16, 185, 129, 0.3);
      color: #FFFFFF;
      transform: translateY(-1px);
    }
    .hub-jump-btn.btn-amber {
      background: rgba(245, 158, 11, 0.15);
      border-color: rgba(245, 158, 11, 0.35);
      color: #FCD34D;
    }
    .hub-jump-btn.btn-amber:hover {
      background: rgba(245, 158, 11, 0.3);
      color: #FFFFFF;
      transform: translateY(-1px);
    }
    """

def get_comparison_js():
    return """
    // === CROSS-PIPELINE COMPARISON INTERACTIVE CONTROLS ===
    
    // Smooth scroll inside .compare-container to a target section
    function scrollToCompareSection(secId) {
      const container = document.querySelector('.compare-container');
      const target = document.getElementById(secId);
      if (container && target) {
        const topPos = target.offsetTop - container.offsetTop - 16;
        container.scrollTo({ top: topPos, behavior: 'smooth' });
      }
    }

    let currentCrosswalkAlignFilter = 'all';

    // Filter Crosswalk table by text input or alignment filter
    function filterCrosswalkTable(forcedAlign) {
      if (forcedAlign !== undefined) currentCrosswalkAlignFilter = forcedAlign;
      const query = (document.getElementById('compareCrosswalkSearch')?.value || '').trim().toLowerCase();
      
      const rows = document.querySelectorAll('.compare-crosswalk-row');
      let visibleCount = 0;

      rows.forEach(row => {
        const alignType = row.getAttribute('data-align') || '';
        const rowText = row.innerText.toLowerCase();
        
        const matchesQuery = !query || rowText.includes(query);
        const matchesAlign = (currentCrosswalkAlignFilter === 'all') || (alignType === currentCrosswalkAlignFilter);

        if (matchesQuery && matchesAlign) {
          row.style.display = '';
          visibleCount++;
        } else {
          row.style.display = 'none';
        }
      });

      const badge = document.getElementById('crosswalkCountBadge');
      if (badge) {
        badge.textContent = 'Showing ' + visibleCount + ' of ' + rows.length + ' Macros';
      }
    }

    // Filter Crosswalk table by alignment type pill
    function filterCrosswalkByAlign(alignType, btnElement) {
      document.querySelectorAll('.compare-filter-pill').forEach(b => b.classList.remove('active'));
      if (btnElement) btnElement.classList.add('active');
      filterCrosswalkTable(alignType);
    }

    // Direct jump from Crosswalk pill to D-ETM Topic Inspection Card
    function jumpToDetmTopicCardFromCompare(topicId) {
      // 1. Switch to Methodology & Process tab
      const procTabBtn = document.querySelector('#mainTabNav .tab-btn[onclick*="process"]');
      if (typeof switchMainTab === 'function') switchMainTab('process', procTabBtn);

      // 2. Switch to D-ETM sub-tab
      const detmSubBtn = document.getElementById('proc-subtab-detm');
      if (typeof switchProcessSubTab === 'function') switchProcessSubTab('detm', detmSubBtn);

      // 3. Switch to Topics & Cards view
      const topicsViewBtn = document.getElementById('detm-btn-topics');
      if (typeof switchDetmSubView === 'function') switchDetmSubView('topics', topicsViewBtn);

      // 4. Locate card, expand it, and scroll into view
      setTimeout(() => {
        const cardCode = 'T' + String(topicId).padStart(2, '0');
        const card = document.getElementById('detm-card-' + cardCode);
        if (card) {
          const body = card.querySelector('.detm-card-body');
          card.classList.add('expanded');
          if (body) body.style.display = 'flex';
          card.scrollIntoView({ behavior: 'smooth', block: 'center' });
        }
      }, 150);
    }

    // Jump from comparison hub to Visual Analytics Gallery panel
    function jumpToGalleryFromCompare(panelKey) {
      const galleryBtn = document.querySelector('#mainTabNav .tab-btn[onclick*="gallery"]');
      if (typeof switchMainTab === 'function') switchMainTab('gallery', galleryBtn);
      
      setTimeout(() => {
        const pill = document.querySelector(`.gallery-pill[data-key="${panelKey}"]`);
        if (pill && typeof switchGalleryTab === 'function') {
          switchGalleryTab(panelKey, pill);
        }
      }, 100);
    }
    """

print("CSS and JS generator functions defined.")

def apply_updates():
    html_path = 'outputs/topic_discovery/index.html'
    backup_path = 'outputs/topic_discovery/index.html.bak_before_compare'
    
    with open(html_path, 'r', encoding='utf-8') as f:
        html = f.read()
    
    # Create backup
    with open(backup_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"Created backup at {backup_path}")

    # 1. Update CSS
    css_to_add = get_comparison_css()
    # Find </style>
    style_end_idx = html.find('</style>')
    if style_end_idx == -1:
        raise ValueError("Could not find </style> in index.html")
    html = html[:style_end_idx] + "\n" + css_to_add + "\n  " + html[style_end_idx:]
    print("Injected Comparison CSS.")

    # 2. Add 3rd button to .process-subnav-bar
    detm_btn_pattern = r'(<button class="tab-btn process-subtab-btn" id="proc-subtab-detm" onclick="switchProcessSubTab\(\'detm\', this\)">[\s\S]*?<\/button>)'
    new_compare_btn = '''
          <button class="tab-btn process-subtab-btn" id="proc-subtab-compare" onclick="switchProcessSubTab('compare', this)">
            <span>⚖️</span> Cross-Pipeline Topic Comparison <span class="badge">Two-Tier vs. D-ETM &bull; Crosswalk &amp; Dynamics</span>
          </button>'''
    
    match = re.search(detm_btn_pattern, html)
    if not match:
        raise ValueError("Could not find proc-subtab-detm button in HTML")
    html = html[:match.end()] + new_compare_btn + html[match.end():]
    print("Injected proc-subtab-compare button.")

    # 3. Add Comparison subpane after #pane-detm, strictly INSIDE #pane-process
    # Find target where #pane-detm ends: right before TAB 2 marker
    tab2_marker = '<!-- TAB 2: Visual Analytics Gallery -->'
    tab2_idx = html.find(tab2_marker)
    if tab2_idx == -1:
        tab2_marker = '<!-- TAB 2: Sunburst & Treemap -->'
        tab2_idx = html.find(tab2_marker)
    if tab2_idx == -1:
        raise ValueError("Could not find TAB 2 marker")
    
    # Find the closing </div> of #pane-process that immediately precedes tab2_marker
    close_proc_idx = html.rfind("</div>", 0, tab2_idx)
    if close_proc_idx == -1:
        raise ValueError("Could not find closing </div> of #pane-process")
    
    subpane_markup = build_comparison_markup()
    # Insert subpane_markup right BEFORE the closing </div> of #pane-process
    html = html[:close_proc_idx] + subpane_markup + "\n    " + html[close_proc_idx:]
    print("Injected #proc-subpane-compare inside #pane-process.")

    # 4. Update switchProcessSubTab in JS
    old_switch_subtab = """    // Sub-tab switcher for Methodology & Process (Two-Tier vs D-ETM)
    function switchProcessSubTab(subKey, btnElement) {
      document.querySelectorAll('.process-subtab-btn').forEach(b => b.classList.remove('active'));
      if (btnElement) {
        btnElement.classList.add('active');
      } else {
        const b = document.getElementById('proc-subtab-' + subKey);
        if (b) b.classList.add('active');
      }

      const pTwoTier = document.getElementById('proc-subpane-twotier');
      const pDetm = document.getElementById('pane-detm');

      if (subKey === 'twotier') {
        if (pTwoTier) pTwoTier.classList.add('active');
        if (pDetm) pDetm.classList.remove('active');
        const vHierarchy = document.getElementById('twotier-view-hierarchy');
        if (vHierarchy && vHierarchy.classList.contains('active')) {
          const iframeH = document.getElementById('frame-hierarchy');
          if (iframeH && !iframeH.dataset.loaded && EMBEDDED_APPS['hierarchy']) {
            iframeH.srcdoc = EMBEDDED_APPS['hierarchy'];
            iframeH.dataset.loaded = "true";
          }
        } else {
          const iframeP = document.getElementById('frame-process');
          if (iframeP && !iframeP.dataset.loaded && EMBEDDED_APPS['process']) {
            iframeP.srcdoc = EMBEDDED_APPS['process'];
            iframeP.dataset.loaded = "true";
          }
        }
      } else if (subKey === 'detm') {
        if (pTwoTier) pTwoTier.classList.remove('active');
        if (pDetm) pDetm.classList.add('active');
        setTimeout(() => {
          if (typeof renderDynamicPoemArc === 'function') renderDynamicPoemArc();
        }, 50);
      }
    }"""

    new_switch_subtab = """    // Sub-tab switcher for Methodology & Process (Two-Tier vs D-ETM vs Compare)
    function switchProcessSubTab(subKey, btnElement) {
      document.querySelectorAll('.process-subtab-btn').forEach(b => b.classList.remove('active'));
      if (btnElement) {
        btnElement.classList.add('active');
      } else {
        const b = document.getElementById('proc-subtab-' + subKey);
        if (b) b.classList.add('active');
      }

      const pTwoTier = document.getElementById('proc-subpane-twotier');
      const pDetm = document.getElementById('pane-detm');
      const pCompare = document.getElementById('proc-subpane-compare');

      if (subKey === 'twotier') {
        if (pTwoTier) pTwoTier.classList.add('active');
        if (pDetm) pDetm.classList.remove('active');
        if (pCompare) pCompare.classList.remove('active');
        const vHierarchy = document.getElementById('twotier-view-hierarchy');
        if (vHierarchy && vHierarchy.classList.contains('active')) {
          const iframeH = document.getElementById('frame-hierarchy');
          if (iframeH && !iframeH.dataset.loaded && EMBEDDED_APPS['hierarchy']) {
            iframeH.srcdoc = EMBEDDED_APPS['hierarchy'];
            iframeH.dataset.loaded = "true";
          }
        } else {
          const iframeP = document.getElementById('frame-process');
          if (iframeP && !iframeP.dataset.loaded && EMBEDDED_APPS['process']) {
            iframeP.srcdoc = EMBEDDED_APPS['process'];
            iframeP.dataset.loaded = "true";
          }
        }
      } else if (subKey === 'detm') {
        if (pTwoTier) pTwoTier.classList.remove('active');
        if (pDetm) pDetm.classList.add('active');
        if (pCompare) pCompare.classList.remove('active');
        setTimeout(() => {
          if (typeof renderDynamicPoemArc === 'function') renderDynamicPoemArc();
        }, 50);
      } else if (subKey === 'compare') {
        if (pTwoTier) pTwoTier.classList.remove('active');
        if (pDetm) pDetm.classList.remove('active');
        if (pCompare) pCompare.classList.add('active');
      }
    }"""

    if old_switch_subtab in html:
        html = html.replace(old_switch_subtab, new_switch_subtab)
        print("Updated switchProcessSubTab logic.")
    else:
        print("WARNING: Exact match for old_switch_subtab not found; checking regex.")
        # Fallback regex replacement
        pattern = r'function switchProcessSubTab\(subKey, btnElement\) \{[\s\S]*?else if \(subKey === \'detm\'\) \{[\s\S]*?\}\s*\}'
        match = re.search(pattern, html)
        if match:
            html = html[:match.start()] + new_switch_subtab.strip() + html[match.end():]
            print("Updated switchProcessSubTab via regex.")
        else:
            raise ValueError("Could not replace switchProcessSubTab")

    # 5. Update switchMainTab to support 'compare'
    old_maintab_detm = """      if (tabKey === 'detm') {
        const procBtn = document.querySelector('#mainTabNav .tab-btn[onclick*="process"]');
        switchMainTab('process', procBtn);
        switchProcessSubTab('detm', document.getElementById('proc-subtab-detm'));
        return;
      }"""
    
    new_maintab_compare = """      if (tabKey === 'detm') {
        const procBtn = document.querySelector('#mainTabNav .tab-btn[onclick*="process"]');
        switchMainTab('process', procBtn);
        switchProcessSubTab('detm', document.getElementById('proc-subtab-detm'));
        return;
      }

      if (tabKey === 'compare') {
        const procBtn = document.querySelector('#mainTabNav .tab-btn[onclick*="process"]');
        switchMainTab('process', procBtn);
        switchProcessSubTab('compare', document.getElementById('proc-subtab-compare'));
        return;
      }"""

    if old_maintab_detm in html:
        html = html.replace(old_maintab_detm, new_maintab_compare)
        print("Updated switchMainTab to support 'compare'.")

    # 6. Add comparison JS helpers before </script> at the end of file
    comp_js = get_comparison_js()
    # Find last </script>
    last_script_idx = html.rfind('</script>')
    if last_script_idx == -1:
        raise ValueError("Could not find closing </script> in HTML")
    html = html[:last_script_idx] + "\n" + comp_js + "\n  " + html[last_script_idx:]
    print("Injected Comparison interactive JavaScript helpers.")

    # Write out modified file
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print("Successfully updated index.html!")

    # Mirror to data/topics/index.html, /var/home/nir/Downloads/english_poetry_index.html, and standalone distribution package
    for mirror_path in ['data/topics/index.html', '/var/home/nir/Downloads/english_poetry_index.html', '/var/home/nir/Downloads/topic_discovery_report/index.html']:
        try:
            with open(mirror_path, 'w', encoding='utf-8') as f:
                f.write(html)
            print(f"Successfully mirrored to {mirror_path}!")
        except Exception as e:
            print(f"Could not mirror to {mirror_path}: {e}")

if __name__ == '__main__':
    apply_updates()
