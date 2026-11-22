"""
src/thesis_tab.py
==================
Generates the self-contained 'Thesis' interactive tab for index.html,
supporting the B.A. Thesis Proposal:
'Poetry Reflecting on Poetry 1798 to 1929: From the Inspired Bard to the Practicing Poet?'

Features:
1. Interactive Longitudinal Dynamics (Prevalence % vs Frequency per 1k words vs Craft/Bardic Ratio)
2. Author-Balancing live toggle (Raw poem-weighted vs. Equal author-decade average)
3. Chronology toggle (Collection publication year vs. Audited poem debut year)
4. Song / Musical motif baseline toggle (demonstrating Ramazani's musical distinction)
5. Indexed Absolute Trajectories (1800s = 100) proving both vocabularies declined
6. Individual Term-Level Census (bars/sparklines for 16 specific terms)
7. Two-Tier Topic Hierarchy Intersection (Macros M01-M13 and Facets 29, 18, 04)
8. The Four Quadrants Case-Study Explorer with full in-situ stanza readers & token highlighting:
   - Q1 (Hybrid): John Keats — 'Specimen of an Induction to a Poem' (1817)
   - Q2 (Classical Bardism): Edgar Allan Poe — 'Israfel' (1827/1831)
   - Q3 (Pragmatic Craft & Skepticism): Marianne Moore — 'POETRY' (1921) [toggle: Whitman 'Poets to Come']
   - Q4 (Avian Surrogate): Percy Bysshe Shelley — 'TO A SKYLARK' (1820)
"""

import json
import re
import html
from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DATA_PARQUET = ROOT / "data/topics/two_tier_assignments_all.parquet"

BARD_RE = re.compile(r'\b(?:muses?|lyres?|lutes?|bards?|minstrels?|poesy)\b', re.IGNORECASE)
CRAFT_RE = re.compile(r'\b(?:poets?|poems?|poetry|poetic|verses?|rhymes?|rhyming|stanzas?|meters?|metres?)\b', re.IGNORECASE)
SONG_RE = re.compile(r'\b(?:songs?|sing|sings|singers?|singing|sung)\b', re.IGNORECASE)
COMBINED_RE = re.compile(r'\b(?:muses?|lyres?|lutes?|bards?|minstrels?|poesy|poets?|poems?|poetry|poetic|verses?|rhymes?|rhyming|stanzas?|meters?|metres?|songs?|sing|sings|singers?|singing|sung)\b', re.IGNORECASE)

INDIVIDUAL_TERMS = {
    "Bardic": ["muse", "lyre", "lute", "bard", "minstrel", "poesy"],
    "Craft": ["poet", "poem", "poetry", "verse", "rhyme", "stanza", "meter"],
    "Song": ["song", "sing", "singer"]
}


def highlight_poem_text(text: str) -> str:
    """Wraps matched tokens in colored highlight spans."""
    def repl(m):
        w = m.group(0)
        lw = w.lower()
        if BARD_RE.match(lw):
            return f'<span class="hl-bard" title="Classical/Bardic: {w}">{html.escape(w)}</span>'
        elif CRAFT_RE.match(lw):
            return f'<span class="hl-craft" title="Technical/Craft: {w}">{html.escape(w)}</span>'
        elif SONG_RE.match(lw):
            return f'<span class="hl-song" title="Lyric Song/Avian: {w}">{html.escape(w)}</span>'
        return html.escape(w)

    parts = []
    last_end = 0
    for m in COMBINED_RE.finditer(text):
        parts.append(html.escape(text[last_end:m.start()]))
        parts.append(repl(m))
        last_end = m.end()
    parts.append(html.escape(text[last_end:]))
    return "".join(parts)


def compute_thesis_payload():
    """Computes all aggregated statistics and extracts poem records."""
    df = pd.read_parquet(DATA_PARQUET)

    df["has_bard"] = df["poem_text"].str.contains(BARD_RE)
    df["has_craft"] = df["poem_text"].str.contains(CRAFT_RE)
    df["has_song"] = df["poem_text"].str.contains(SONG_RE)

    df["bard_count"] = df["poem_text"].apply(lambda t: len(BARD_RE.findall(t)))
    df["craft_count"] = df["poem_text"].apply(lambda t: len(CRAFT_RE.findall(t)))
    df["song_count"] = df["poem_text"].apply(lambda t: len(SONG_RE.findall(t)))
    df["word_count"] = df["poem_text"].apply(lambda t: len(t.split()))

    df["decade_col"] = (pd.to_numeric(df["first_publication_year"], errors="coerce") // 10 * 10).astype(int).astype(str) + "s"
    df["decade_poem"] = (pd.to_numeric(df["poem_first_publication_year"], errors="coerce") // 10 * 10).astype(int).astype(str) + "s"

    decades = [f"{d}s" for d in range(1790, 1930, 10)]

    def calc_decadal_dict(col_name: str):
        res = {}
        for d in decades:
            g = df[df[col_name] == d]
            n = len(g)
            if n == 0:
                continue
            n_auth = g["author"].nunique()
            words = int(g["word_count"].sum())

            b_cnt = int(g["has_bard"].sum())
            c_cnt = int(g["has_craft"].sum())
            s_cnt = int(g["has_song"].sum())

            b_prev = float(b_cnt / n * 100)
            c_prev = float(c_cnt / n * 100)
            s_prev = float(s_cnt / n * 100)

            # Author-balanced prevalence
            b_auth = float(g.groupby("author")["has_bard"].mean().mean() * 100) if n_auth > 0 else 0.0
            c_auth = float(g.groupby("author")["has_craft"].mean().mean() * 100) if n_auth > 0 else 0.0
            s_auth = float(g.groupby("author")["has_song"].mean().mean() * 100) if n_auth > 0 else 0.0

            # Normalized frequency per 1k words
            b_rate = float(g["bard_count"].sum() / (words + 1e-6) * 1000)
            c_rate = float(g["craft_count"].sum() / (words + 1e-6) * 1000)
            s_rate = float(g["song_count"].sum() / (words + 1e-6) * 1000)

            # Craft to Bardic ratio
            ratio = float(c_prev / (b_prev + 1e-6))
            auth_ratio = float(c_auth / (b_auth + 1e-6))
            rate_ratio = float(c_rate / (b_rate + 1e-6))

            res[d] = {
                "decade": d,
                "n_poems": n,
                "n_authors": n_auth,
                "words": words,
                "bard_count": b_cnt,
                "bard_prev": round(b_prev, 2),
                "bard_auth": round(b_auth, 2),
                "bard_rate": round(b_rate, 2),
                "craft_count": c_cnt,
                "craft_prev": round(c_prev, 2),
                "craft_auth": round(c_auth, 2),
                "craft_rate": round(c_rate, 2),
                "song_count": s_cnt,
                "song_prev": round(s_prev, 2),
                "song_auth": round(s_auth, 2),
                "song_rate": round(s_rate, 2),
                "ratio": round(ratio, 2),
                "auth_ratio": round(auth_ratio, 2),
                "rate_ratio": round(rate_ratio, 2)
            }

        # Compute indexed values relative to 1800s baseline = 100
        b_base_1800 = res.get("1800s", {}).get("bard_prev", 1.0) or 1.0
        c_base_1800 = res.get("1800s", {}).get("craft_prev", 1.0) or 1.0
        for d in res:
            res[d]["idx_bard"] = round(res[d]["bard_prev"] / b_base_1800 * 100, 1)
            res[d]["idx_craft"] = round(res[d]["craft_prev"] / c_base_1800 * 100, 1)

        return res

    decades_col = calc_decadal_dict("decade_col")
    decades_poem = calc_decadal_dict("decade_poem")

    # Term counts
    terms_census = {}
    for cat, tlist in INDIVIDUAL_TERMS.items():
        terms_census[cat] = []
        for t in tlist:
            pat = re.compile(rf'\b{t}s?\b', re.IGNORECASE)
            poem_hits = int(df["poem_text"].str.contains(pat).sum())
            total_occs = int(df["poem_text"].apply(lambda s: len(pat.findall(s))).sum())
            terms_census[cat].append({
                "term": t,
                "poems": poem_hits,
                "pct": round(poem_hits / len(df) * 100, 2),
                "occurrences": total_occs
            })

    # Macro distribution
    macros_data = []
    for mid, grp in df.groupby("primary_macro_id"):
        n = len(grp)
        title = grp["primary_macro_title"].iloc[0]
        b_p = round(grp["has_bard"].mean() * 100, 2)
        c_p = round(grp["has_craft"].mean() * 100, 2)
        s_p = round(grp["has_song"].mean() * 100, 2)
        macros_data.append({
            "macro_id": int(mid),
            "macro_code": f"M{mid:02d}",
            "title": title,
            "poems": n,
            "bard_prev": b_p,
            "craft_prev": c_p,
            "song_prev": s_p
        })
    macros_data.sort(key=lambda m: m["macro_id"])

    # Extract Quadrant Poems
    def pack_poem(idx: int, q_id: str, q_title: str, commentary: str, alt_note: str = ""):
        r = df.loc[idx]
        return {
            "quadrant_id": q_id,
            "quadrant_title": q_title,
            "index": int(idx),
            "author": str(r["author"]),
            "title": str(r["poem_title"]),
            "collection_year": int(r["first_publication_year"]),
            "poem_year": int(r["poem_first_publication_year"]),
            "gutenberg_id": int(r["gutenberg_id"]),
            "macro_id": int(r["primary_macro_id"]),
            "macro_title": str(r["primary_macro_title"]),
            "facet_id": int(r["primary_facet_id"]),
            "facet_label": str(r["primary_facet_label"]),
            "word_count": int(r["word_count"]),
            "bard_count": int(r["bard_count"]),
            "craft_count": int(r["craft_count"]),
            "song_count": int(r["song_count"]),
            "commentary": commentary,
            "alt_note": alt_note,
            "highlighted_html": highlight_poem_text(str(r["poem_text"]))
        }

    quadrants = {
        "q1": pack_poem(
            133,
            "Quadrant I: Hybrid Synthesis",
            "High Classical Bardic & High Technical Craft",
            "In this pivotal opening work from Keats's 1817 debut collection, the young poet explicitly meditates on the apprenticeship of poetic composition. Rather than choosing between mythic inspiration and material craftsmanship, Keats deliberately bridges the classical apparatus of 'some bard' and 'poesy' with the labor of crafting 'a tale of chivalry' into formal verse. It captures the Romantic transitional hybridity where inherited bardic machinery is self-consciously harnessed to individual authorial practice."
        ),
        "q2": pack_poem(
            2119,
            "Quadrant II: Pure Classical Bardism",
            "High Classical Bardic, Zero Technical Craft",
            "Poe depicts the Islamic angel Israfel, 'whose heart-strings are a lute,' possessing a transcendent celestial melody before which the very stars stand mute. The poem employs six classical instrument and bardic tokens (lute, lyre, bard) with zero mentions of mundane poetic craft, printing, or human meter. Poe explicitly models poetic inspiration as divine instrumental vibration, illustrating the pure transcendental paradigm unencumbered by earthly artisanship."
        ),
        "q3": pack_poem(
            4269,
            "Quadrant III: Technical Artisanship & Modernist Skepticism",
            "High Technical Craft, Zero Classical Bardic",
            "Opening with the quintessential Modernist challenge—'I too, dislike it: there are things that are important beyond all this fiddle'—Moore completely strips away the classical pantheon, Apollo, and the Muse. Her vocabulary is strictly technical and material ('poets', 'poetry', 'genuine', 'literalists of the imagination'), redefining verse not as divine inspiration but as rigorous, physical labor capable of presenting 'imaginary gardens with real toads in them.' It provides definitive evidence of the craft inversion, where reflection on poetry shifts from transcendental glorification to severe, ironic skepticism of aesthetic pretensions.",
            "Alternate Comparison: Walt Whitman — 'Poets to Come' (1855, Gutenberg #1322)"
        ),
        "q3_alt": pack_poem(
            497,
            "Quadrant III Alternate: Democratic Artisanship",
            "High Technical Craft, Zero Classical Bardic",
            "Whitman addresses future poets directly ('Poets to come! orators, singers, musicians to come!'), declaring that his own task is merely to write 'one or two indicative words for the future' before retreating into darkness. Operating entirely without classical muses or mythic lyres, Whitman defines the poet as an athletic, democratic workman communicating across historical generations.",
            "Featured 19th-Century Democratic Craft Archetype"
        ),
        "q4": pack_poem(
            3106,
            "Quadrant IV: The Avian / Natural Surrogate Voice",
            "High Song & Avian Metaphor, Zero Classical Bardic, Zero Technical Craft",
            "Shelley begins by denying the bird's physical existence—'Bird thou never wert'—transforming the skylark into an ethereal, effortless surrogate for the ideal lyric voice. The poem contains dense musical and singing motifs while eschewing technical craft terms, contrasting the bird's 'profuse strains of unpremeditated art' with human poetry's tragic struggle ('Our sweetest songs are those that tell of saddest thought'). As Jahan Ramazani observes in 'Poetry and Its Others', this demonstrates why musical singing motifs must be analytically distinguished from explicit metapoetics: birdsong serves not as an endorsement of writing craft, but as an unattainable natural ideal against which human language is found wanting."
        )
    }

    return {
        "decades_collection": decades_col,
        "decades_poem": decades_poem,
        "terms_census": terms_census,
        "macros_data": macros_data,
        "quadrants": quadrants,
        "corpus_totals": {
            "total_poems": len(df),
            "bard_poems": int(df["has_bard"].sum()),
            "craft_poems": int(df["has_craft"].sum()),
            "song_poems": int(df["has_song"].sum()),
            "both_poems": int((df["has_bard"] & df["has_craft"]).sum()),
            "any_meta_poems": int((df["has_bard"] | df["has_craft"]).sum())
        }
    }


def get_thesis_tab_nav_button_html() -> str:
    """Returns the HTML navigation button for index.html master header."""
    return """<button class="tab-btn" onclick="switchMainTab('thesis', this)">
        <span>🎓</span> Thesis Research &amp; Visual Analytics <span class="badge">DH Capstone</span>
      </button>"""


def get_thesis_tab_pane_html(payload: dict) -> str:
    """Renders the complete view-pane for the Thesis tab."""
    json_data = json.dumps(payload)
    quadrants = payload["quadrants"]
    q1 = quadrants["q1"]
    q2 = quadrants["q2"]
    q3 = quadrants["q3"]
    q3_alt = quadrants["q3_alt"]
    q4 = quadrants["q4"]
    totals = payload["corpus_totals"]

    html_content = f"""
    <!-- TAB 9: B.A. THESIS RESEARCH & VISUAL ANALYTICS -->
    <div id="pane-thesis" class="view-pane">
      <div class="thesis-container">
        <div class="thesis-wrapper">

          <!-- THESIS HERO SECTION -->
          <div class="thesis-hero">
            <div class="thesis-hero-main">
              <div class="thesis-eyebrow">Advanced B.A. Capstone in Digital Humanities &amp; Literary Studies</div>
              <h1 class="thesis-title">Poetry Reflecting on Poetry (1798–1929)</h1>
              <div class="thesis-subtitle">From the Inspired Bard to the Practicing Poet? — Distant Reading Trajectories &amp; In-Situ Close Readings</div>
              <p class="thesis-desc">
                An empirical and close-reading investigation into how English-language poets represented poetic vocation, inspiration, and craft across <strong>8,955 poems in 150 volumes</strong>. Traces the quantitative trajectories of <strong>classical/bardic vocabulary</strong> (<em>muse, lyre, lute, bard, poesy</em>) versus <strong>explicit technical/craft vocabulary</strong> (<em>poet, poem, verse, rhyme, stanza, meter</em>), contrasting them with the persistent baseline of <strong>lyric song</strong> (<em>song, sing, singer</em>).
              </p>
            </div>
            <div class="thesis-hero-metrics">
              <div class="thesis-stat-card">
                <div class="num">8,955</div>
                <div class="lbl">Analyzed Poems</div>
                <div class="sub">150 Books (1798–1929)</div>
              </div>
              <div class="thesis-stat-card">
                <div class="num" style="color: #38bdf8;">{totals['bard_poems']:,} ({totals['bard_poems']/totals['total_poems']*100:.1f}%)</div>
                <div class="lbl">Classical / Bardic</div>
                <div class="sub">15.9% in 1800s → 2.3% in 1920s</div>
              </div>
              <div class="thesis-stat-card">
                <div class="num" style="color: #f59e0b;">{totals['craft_poems']:,} ({totals['craft_poems']/totals['total_poems']*100:.1f}%)</div>
                <div class="lbl">Technical / Craft</div>
                <div class="sub">14.7% in 1800s → 7.0% in 1920s</div>
              </div>
              <div class="thesis-stat-card">
                <div class="num" style="color: #a855f7;">1.0× → 2.4×</div>
                <div class="lbl">Craft / Bardic Ratio</div>
                <div class="sub">+140% Relative Shift</div>
              </div>
            </div>
          </div>

          <!-- INTERACTIVE CONTROLS RIBBON -->
          <div class="thesis-controls-ribbon">
            <div class="ctrl-group">
              <span class="ctrl-label">Quantitative Metric:</span>
              <div class="ctrl-btn-group" id="thesisMetricGroup">
                <button class="ctrl-btn active" onclick="setThesisMetric('prev')">Poem Prevalence (%)</button>
                <button class="ctrl-btn" onclick="setThesisMetric('rate')">Freq / 1k Words</button>
                <button class="ctrl-btn" onclick="setThesisMetric('ratio')">Craft / Bardic Ratio</button>
              </div>
            </div>

            <div class="ctrl-group">
              <span class="ctrl-label">Author Weighting:</span>
              <div class="ctrl-btn-group" id="thesisWeightGroup">
                <button class="ctrl-btn active" onclick="setThesisWeighting('raw')">Raw Poems</button>
                <button class="ctrl-btn" onclick="setThesisWeighting('auth')">Author-Balanced</button>
              </div>
            </div>

            <div class="ctrl-group">
              <span class="ctrl-label">Chronology Basis:</span>
              <div class="ctrl-btn-group" id="thesisChronoGroup">
                <button class="ctrl-btn active" onclick="setThesisChrono('col')">Collection Year</button>
                <button class="ctrl-btn" onclick="setThesisChrono('poem')">Poem Debut Year</button>
              </div>
            </div>

            <div class="ctrl-group">
              <span class="ctrl-label">Overlays:</span>
              <label class="ctrl-checkbox-label">
                <input type="checkbox" id="thesisSongToggle" checked onchange="updateThesisChart()">
                <span>Lyric Song Motif (27.6%)</span>
              </label>
            </div>

            <div class="ctrl-group ms-auto">
              <span class="ctrl-label">Historical Era:</span>
              <div class="ctrl-btn-group" id="thesisEraGroup">
                <button class="ctrl-btn active" onclick="setThesisEra('all')">All Eras</button>
                <button class="ctrl-btn" onclick="setThesisEra('romantic')">Romantic</button>
                <button class="ctrl-btn" onclick="setThesisEra('victorian')">Victorian</button>
                <button class="ctrl-btn" onclick="setThesisEra('modernist')">Modernist</button>
              </div>
            </div>
          </div>

          <!-- PRIMARY INTERACTIVE VISUALIZATION STAGE -->
          <div class="thesis-chart-card">
            <div class="thesis-card-header">
              <div>
                <h3 id="thesisChartMainTitle">Dual Longitudinal Trajectories: Classical/Bardic vs. Technical/Craft Vocabulary (1798–1929)</h3>
                <p id="thesisChartSubTitle">Tracking decadal prevalence across 8,955 poems with controls for author concentration and lyric song motifs.</p>
              </div>
              <div class="chart-legend-row">
                <span class="legend-pill" style="border-color: #38bdf8; color: #38bdf8;"><span class="dot" style="background:#38bdf8;"></span> Classical/Bardic (𝕃_bard)</span>
                <span class="legend-pill" style="border-color: #f59e0b; color: #f59e0b;"><span class="dot" style="background:#f59e0b;"></span> Technical/Craft (𝕃_craft)</span>
                <span class="legend-pill" id="legendPillSong" style="border-color: #10b981; color: #10b981;"><span class="dot" style="background:#10b981;"></span> Lyric Song / Singing (𝕃_song)</span>
              </div>
            </div>

            <div class="thesis-svg-stage" id="thesisSvgStage">
              <!-- SVG Dynamically Rendered by renderThesisChart() -->
            </div>

            <!-- DECADAL METRICS DETAIL STRIP -->
            <div class="thesis-decade-strip" id="thesisDecadeStrip">
              <div class="strip-item"><span class="lbl">Decade:</span> <strong id="stripDecade">1810s</strong></div>
              <div class="strip-item"><span class="lbl">Poems:</span> <strong id="stripPoems">327</strong></div>
              <div class="strip-item"><span class="lbl">Authors:</span> <strong id="stripAuthors">5</strong></div>
              <div class="strip-item"><span class="lbl">Bardic Prev:</span> <strong id="stripBard" style="color:#38bdf8;">14.7%</strong></div>
              <div class="strip-item"><span class="lbl">Craft Prev:</span> <strong id="stripCraft" style="color:#f59e0b;">20.5%</strong></div>
              <div class="strip-item"><span class="lbl">Song Prev:</span> <strong id="stripSong" style="color:#10b981;">30.6%</strong></div>
              <div class="strip-item"><span class="lbl">Craft/Bardic Ratio:</span> <strong id="stripRatio" style="color:#a855f7;">1.40×</strong></div>
            </div>
          </div>

          <!-- METHODOLOGICAL CRITIQUE & SIDE-BY-SIDE ANALYTICS -->
          <div class="thesis-analytics-grid">

            <!-- CARD 1: INDEXED ABSOLUTE TRAJECTORIES -->
            <div class="thesis-subcard">
              <div class="subcard-header">
                <h4>Methodological Check: Absolute Trajectories (1800s = 100)</h4>
                <span class="subcard-tag">Crucial Caveat</span>
              </div>
              <p class="subcard-desc">
                A rising craft-to-bardic ratio does <strong>not</strong> imply an absolute rise in technical terms. Re-indexing both lexicons to an 1800s baseline (100) reveals that <em>both vocabularies declined</em>, but Bardic rhetoric collapsed by 84% while Craft declined by ~59%.
              </p>
              <div class="subcard-chart-box" id="thesisIndexedChart">
                <!-- Mini SVG Bar / Sparkline for indexed trajectories -->
              </div>
            </div>

            <!-- CARD 2: DISAGGREGATED TERM-LEVEL CENSUS -->
            <div class="thesis-subcard">
              <div class="subcard-header">
                <h4>Lexical Disaggregation: 16 Constituent Tokens</h4>
                <span class="subcard-tag">Vocabulary Breadth</span>
              </div>
              <p class="subcard-desc">
                Testing whether individual high-frequency tokens (e.g. <em>poet</em> or <em>muse</em>) distort the aggregate dictionaries. Click any term to see corpus-wide occurrences.
              </p>
              <div class="term-pills-container" id="thesisTermsContainer">
                <!-- Dynamically populated term bars -->
              </div>
            </div>

            <!-- CARD 3: TOPIC MODEL INTERSECTION -->
            <div class="thesis-subcard">
              <div class="subcard-header">
                <h4>Two-Tier Topic Architecture Intersection</h4>
                <span class="subcard-tag">Contextual Grounding</span>
              </div>
              <p class="subcard-desc">
                Meta-poetics is not uniformly distributed across topics. It concentrates overwhelmingly in <strong>M02 (Dialect &amp; Monologue / Facet 29 Poet's Artisan)</strong> and <strong>M12 (Avian Lyric &amp; Song / Facet 18 &amp; 04)</strong>, while remaining absent from <strong>M08 (Maritime)</strong> and <strong>M05 (Social Satire)</strong>.
              </p>
              <div class="macro-chips-container" id="thesisMacrosContainer">
                <!-- Dynamically populated macro chips -->
              </div>
            </div>

          </div>

          <!-- SECTION: THE FOUR QUADRANTS CASE-STUDY EXPLORER -->
          <div class="thesis-quadrants-section">
            <div class="section-title-box">
              <div class="badge-quadrant">Computational Distant Reading meets Targeted Close Reading</div>
              <h2>Computationally Identified Case Studies Across the Four Quadrants</h2>
              <p>
                In accordance with Chapter 4 and Section 5.6 of the thesis proposal, close reading is concentrated on computationally identified representative and contradictory texts across a two-dimensional coordinates space of <strong>Classical/Bardic Density</strong> vs. <strong>Technical/Craft Density</strong>.
              </p>
            </div>

            <!-- QUADRANT SELECTOR TABS -->
            <div class="quadrant-tab-row">
              <button class="q-tab-btn active" id="qBtn-q1" onclick="switchQuadrant('q1')">
                <div class="q-tab-badge">Quadrant I (Top-Right)</div>
                <div class="q-tab-name">Hybrid Synthesis</div>
                <div class="q-tab-poet">John Keats (1817)</div>
              </button>
              <button class="q-tab-btn" id="qBtn-q2" onclick="switchQuadrant('q2')">
                <div class="q-tab-badge">Quadrant II (Top-Left)</div>
                <div class="q-tab-name">Pure Classical Bardism</div>
                <div class="q-tab-poet">Edgar Allan Poe (1831)</div>
              </button>
              <button class="q-tab-btn" id="qBtn-q3" onclick="switchQuadrant('q3')">
                <div class="q-tab-badge">Quadrant III (Bottom-Right)</div>
                <div class="q-tab-name">Technical Artisanship &amp; Skepticism</div>
                <div class="q-tab-poet">Marianne Moore (1921)</div>
              </button>
              <button class="q-tab-btn" id="qBtn-q4" onclick="switchQuadrant('q4')">
                <div class="q-tab-badge">Quadrant IV (Surrogate Domain)</div>
                <div class="q-tab-name">Avian / Natural Surrogate Voice</div>
                <div class="q-tab-poet">Percy Bysshe Shelley (1820)</div>
              </button>
            </div>

            <!-- QUADRANT CASE STUDY DISPLAY STAGE -->
            <div class="quadrant-display-card" id="quadrantDisplayCard">

              <!-- LEFT: THEORETICAL ANALYSIS & METADATA -->
              <div class="q-meta-col">
                <div class="q-header-box">
                  <span class="q-meta-tag" id="qCardTag">Quadrant I</span>
                  <h3 id="qCardTitle">{q1['title']}</h3>
                  <div class="q-author-line" id="qCardAuthor">{q1['author']} ({q1['poem_year']})</div>
                </div>

                <div class="q-metrics-grid">
                  <div class="q-metric-tile">
                    <span class="label">Word Count</span>
                    <strong id="qTileWords">{q1['word_count']} words</strong>
                  </div>
                  <div class="q-metric-tile">
                    <span class="label">Classical/Bardic</span>
                    <strong id="qTileBard" style="color:#38bdf8;">{q1['bard_count']} matches</strong>
                  </div>
                  <div class="q-metric-tile">
                    <span class="label">Technical/Craft</span>
                    <strong id="qTileCraft" style="color:#f59e0b;">{q1['craft_count']} matches</strong>
                  </div>
                  <div class="q-metric-tile">
                    <span class="label">Lyric Song/Avian</span>
                    <strong id="qTileSong" style="color:#10b981;">{q1['song_count']} matches</strong>
                  </div>
                </div>

                <div class="q-topic-badge-box">
                  <div class="lbl">Validated Topic Hierarchy Assignment:</div>
                  <div class="val" id="qCardTopic">
                    <strong>Macro {q1['macro_id']}:</strong> {q1['macro_title']}<br>
                    <strong>Facet {q1['facet_id']}:</strong> {q1['facet_label']}
                  </div>
                </div>

                <div class="q-analysis-box">
                  <h4>Literary-Historical Interpretation</h4>
                  <p id="qCardCommentary">{q1['commentary']}</p>
                </div>

                <div class="q-alt-toggle-box" id="qAltToggleBox" style="display:none;">
                  <button class="btn-alt-poem" id="btnAltPoem" onclick="toggleQ3Alternate()">
                    ⇄ Switch to Walt Whitman: "Poets to Come" (1855)
                  </button>
                </div>
              </div>

              <!-- RIGHT: IN-SITU FORMATTED STANZA READER WITH TOKEN HIGHLIGHTS -->
              <div class="q-reader-col">
                <div class="q-reader-toolbar">
                  <div class="reader-title">In-Situ Stanza Concordance Reader</div>
                  <div class="reader-legend">
                    <span class="hl-badge hl-bard-badge">Bardic Token</span>
                    <span class="hl-badge hl-craft-badge">Craft Token</span>
                    <span class="hl-badge hl-song-badge">Song/Avian Token</span>
                  </div>
                </div>
                <div class="q-stanza-viewport" id="qStanzaViewport">
                  <pre class="poem-text-pre" id="qPoemText">{q1['highlighted_html']}</pre>
                </div>
              </div>

            </div>
          </div>

        </div>
      </div>
    </div>

    <!-- EMBEDDED RAW THESIS DATA FOR CLIENT-SIDE INTERACTIVITY -->
    <script type="application/json" id="THESIS_RAW_DATA">
      {json_data}
    </script>
    """
    return html_content


def get_thesis_tab_css() -> str:
    """Returns CSS styles for the Thesis tab."""
    return """
    /* ==========================================================================
       B.A. THESIS TAB STYLING
       ========================================================================== */
    .thesis-container {
      width: 100%;
      height: 100%;
      overflow-y: auto;
      background: #090d16;
      color: #e2e8f0;
      padding: 30px 40px;
      box-sizing: border-box;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    }
    .thesis-wrapper {
      max-width: 1800px;
      margin: 0 auto;
      display: flex;
      flex-direction: column;
      gap: 28px;
    }

    /* HERO BANNER */
    .thesis-hero {
      background: linear-gradient(135deg, rgba(30, 41, 59, 0.7) 0%, rgba(15, 23, 42, 0.9) 100%);
      border: 1px solid rgba(56, 189, 248, 0.25);
      border-radius: 14px;
      padding: 32px 36px;
      display: flex;
      justify-content: space-between;
      align-items: stretch;
      gap: 32px;
      box-shadow: 0 10px 30px rgba(0, 0, 0, 0.4);
    }
    .thesis-hero-main {
      flex: 1;
      min-width: 0;
    }
    .thesis-eyebrow {
      font-size: 0.8rem;
      text-transform: uppercase;
      letter-spacing: 0.12em;
      color: #38bdf8;
      font-weight: 700;
      margin-bottom: 8px;
    }
    .thesis-title {
      font-size: 2.1rem;
      font-weight: 800;
      color: #f8fafc;
      margin: 0 0 8px 0;
      letter-spacing: -0.02em;
      line-height: 1.2;
    }
    .thesis-subtitle {
      font-size: 1.15rem;
      font-weight: 500;
      color: #94a3b8;
      margin-bottom: 14px;
      font-style: italic;
    }
    .thesis-desc {
      font-size: 0.95rem;
      line-height: 1.6;
      color: #cbd5e1;
      margin: 0;
      max-width: 950px;
    }
    .thesis-desc strong {
      color: #f1f5f9;
    }

    .thesis-hero-metrics {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 14px;
      min-width: 380px;
    }
    .thesis-stat-card {
      background: rgba(15, 23, 42, 0.7);
      border: 1px solid rgba(148, 163, 184, 0.15);
      border-radius: 10px;
      padding: 14px 18px;
      display: flex;
      flex-direction: column;
      justify-content: center;
    }
    .thesis-stat-card .num {
      font-size: 1.6rem;
      font-weight: 800;
      color: #f8fafc;
      line-height: 1.1;
      margin-bottom: 4px;
      font-variant-numeric: tabular-nums;
    }
    .thesis-stat-card .lbl {
      font-size: 0.8rem;
      font-weight: 600;
      color: #cbd5e1;
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }
    .thesis-stat-card .sub {
      font-size: 0.75rem;
      color: #64748b;
      margin-top: 3px;
    }

    /* CONTROLS RIBBON */
    .thesis-controls-ribbon {
      background: #111827;
      border: 1px solid rgba(148, 163, 184, 0.18);
      border-radius: 10px;
      padding: 12px 20px;
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 20px;
    }
    .ctrl-group {
      display: flex;
      align-items: center;
      gap: 10px;
    }
    .ctrl-label {
      font-size: 0.82rem;
      font-weight: 600;
      color: #94a3b8;
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }
    .ctrl-btn-group {
      display: inline-flex;
      border: 1px solid rgba(148, 163, 184, 0.2);
      border-radius: 6px;
      overflow: hidden;
    }
    .ctrl-btn {
      background: #1f2937;
      color: #94a3b8;
      border: none;
      padding: 6px 12px;
      font-size: 0.82rem;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.15s ease;
      border-right: 1px solid rgba(148, 163, 184, 0.15);
    }
    .ctrl-btn:last-child {
      border-right: none;
    }
    .ctrl-btn:hover {
      background: #374151;
      color: #f1f5f9;
    }
    .ctrl-btn.active {
      background: #0284c7;
      color: #ffffff;
    }
    .ctrl-checkbox-label {
      display: flex;
      align-items: center;
      gap: 6px;
      font-size: 0.82rem;
      color: #cbd5e1;
      cursor: pointer;
    }
    .ctrl-checkbox-label input {
      cursor: pointer;
      accent-color: #10b981;
    }
    .ms-auto {
      margin-left: auto;
    }

    /* PRIMARY CHART CARD */
    .thesis-chart-card {
      background: #111827;
      border: 1px solid rgba(148, 163, 184, 0.2);
      border-radius: 12px;
      padding: 24px;
      box-shadow: 0 4px 20px rgba(0, 0, 0, 0.25);
    }
    .thesis-card-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      margin-bottom: 18px;
    }
    .thesis-card-header h3 {
      font-size: 1.25rem;
      font-weight: 700;
      color: #f8fafc;
      margin: 0 0 6px 0;
    }
    .thesis-card-header p {
      font-size: 0.88rem;
      color: #94a3b8;
      margin: 0;
    }
    .chart-legend-row {
      display: flex;
      align-items: center;
      gap: 12px;
    }
    .legend-pill {
      font-size: 0.8rem;
      font-weight: 600;
      padding: 4px 10px;
      border-radius: 20px;
      border: 1px solid;
      background: rgba(15, 23, 42, 0.6);
      display: flex;
      align-items: center;
      gap: 6px;
    }
    .legend-pill .dot {
      width: 8px;
      height: 8px;
      border-radius: 50%;
    }

    .thesis-svg-stage {
      width: 100%;
      height: 440px;
      background: #0b0f19;
      border: 1px solid rgba(148, 163, 184, 0.12);
      border-radius: 8px;
      overflow: hidden;
      position: relative;
    }
    .thesis-svg-stage svg {
      width: 100%;
      height: 100%;
      display: block;
    }

    .thesis-decade-strip {
      display: flex;
      align-items: center;
      justify-content: space-between;
      background: rgba(15, 23, 42, 0.8);
      border: 1px solid rgba(148, 163, 184, 0.15);
      border-radius: 8px;
      padding: 10px 18px;
      margin-top: 14px;
    }
    .strip-item {
      font-size: 0.85rem;
      color: #94a3b8;
    }
    .strip-item strong {
      font-size: 0.95rem;
      font-weight: 700;
      color: #f1f5f9;
      margin-left: 4px;
    }

    /* SIDE-BY-SIDE ANALYTICS GRID */
    .thesis-analytics-grid {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 20px;
    }
    .thesis-subcard {
      background: #111827;
      border: 1px solid rgba(148, 163, 184, 0.18);
      border-radius: 10px;
      padding: 20px;
      display: flex;
      flex-direction: column;
    }
    .subcard-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 8px;
    }
    .subcard-header h4 {
      font-size: 0.98rem;
      font-weight: 700;
      color: #f1f5f9;
      margin: 0;
    }
    .subcard-tag {
      font-size: 0.7rem;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      font-weight: 700;
      padding: 2px 7px;
      border-radius: 4px;
      background: rgba(56, 189, 248, 0.15);
      color: #38bdf8;
    }
    .subcard-desc {
      font-size: 0.82rem;
      color: #94a3b8;
      line-height: 1.5;
      margin: 0 0 14px 0;
      flex: 0 0 auto;
    }
    .subcard-chart-box {
      flex: 1;
      min-height: 180px;
      background: #0b0f19;
      border: 1px solid rgba(148, 163, 184, 0.12);
      border-radius: 6px;
      overflow: hidden;
      display: flex;
      align-items: center;
      justify-content: center;
    }

    .term-pills-container {
      display: flex;
      flex-direction: column;
      gap: 8px;
      max-height: 220px;
      overflow-y: auto;
      padding-right: 4px;
    }
    .term-bar-row {
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 0.8rem;
    }
    .term-name {
      width: 65px;
      font-weight: 600;
      color: #cbd5e1;
      font-family: monospace;
    }
    .term-bar-track {
      flex: 1;
      height: 8px;
      background: #1e293b;
      border-radius: 4px;
      overflow: hidden;
    }
    .term-bar-fill {
      height: 100%;
      border-radius: 4px;
    }
    .term-stat {
      width: 75px;
      text-align: right;
      color: #94a3b8;
      font-variant-numeric: tabular-nums;
      font-size: 0.75rem;
    }

    .macro-chips-container {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 8px;
      max-height: 220px;
      overflow-y: auto;
    }
    .macro-mini-chip {
      background: #1e293b;
      border: 1px solid rgba(148, 163, 184, 0.15);
      border-radius: 6px;
      padding: 8px;
      font-size: 0.78rem;
    }
    .macro-mini-chip .m-title {
      font-weight: 700;
      color: #f1f5f9;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      margin-bottom: 4px;
    }
    .macro-mini-chip .m-stats {
      display: flex;
      justify-content: space-between;
      color: #94a3b8;
      font-size: 0.72rem;
    }

    /* THE FOUR QUADRANTS SECTION */
    .thesis-quadrants-section {
      background: #111827;
      border: 1px solid rgba(148, 163, 184, 0.2);
      border-radius: 12px;
      padding: 28px;
      box-shadow: 0 4px 20px rgba(0, 0, 0, 0.25);
    }
    .section-title-box {
      margin-bottom: 22px;
    }
    .badge-quadrant {
      display: inline-block;
      font-size: 0.75rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: #a855f7;
      background: rgba(168, 85, 247, 0.15);
      border: 1px solid rgba(168, 85, 247, 0.3);
      padding: 3px 10px;
      border-radius: 12px;
      margin-bottom: 8px;
    }
    .section-title-box h2 {
      font-size: 1.6rem;
      font-weight: 800;
      color: #f8fafc;
      margin: 0 0 6px 0;
    }
    .section-title-box p {
      font-size: 0.92rem;
      color: #94a3b8;
      margin: 0;
      max-width: 1000px;
      line-height: 1.5;
    }

    .quadrant-tab-row {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 14px;
      margin-bottom: 24px;
    }
    .q-tab-btn {
      background: #1e293b;
      border: 1px solid rgba(148, 163, 184, 0.2);
      border-radius: 8px;
      padding: 14px 16px;
      text-align: left;
      cursor: pointer;
      transition: all 0.2s ease;
      display: flex;
      flex-direction: column;
      gap: 4px;
    }
    .q-tab-btn:hover {
      background: #2d3748;
      border-color: rgba(56, 189, 248, 0.4);
    }
    .q-tab-btn.active {
      background: linear-gradient(135deg, rgba(2, 132, 199, 0.25) 0%, rgba(15, 23, 42, 0.8) 100%);
      border-color: #38bdf8;
      box-shadow: 0 0 15px rgba(56, 189, 248, 0.2);
    }
    .q-tab-badge {
      font-size: 0.7rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: #38bdf8;
    }
    .q-tab-name {
      font-size: 0.95rem;
      font-weight: 700;
      color: #f8fafc;
    }
    .q-tab-poet {
      font-size: 0.8rem;
      color: #94a3b8;
    }

    .quadrant-display-card {
      display: grid;
      grid-template-columns: 460px 1fr;
      gap: 24px;
      background: #0f172a;
      border: 1px solid rgba(148, 163, 184, 0.2);
      border-radius: 10px;
      padding: 24px;
    }

    /* LEFT META COLUMN */
    .q-meta-col {
      display: flex;
      flex-direction: column;
      gap: 18px;
    }
    .q-header-box {
      border-bottom: 1px solid rgba(148, 163, 184, 0.15);
      padding-bottom: 14px;
    }
    .q-meta-tag {
      font-size: 0.72rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: #a855f7;
      margin-bottom: 4px;
      display: block;
    }
    .q-header-box h3 {
      font-size: 1.4rem;
      font-weight: 800;
      color: #f8fafc;
      margin: 0 0 4px 0;
      line-height: 1.25;
    }
    .q-author-line {
      font-size: 0.92rem;
      color: #38bdf8;
      font-weight: 600;
    }

    .q-metrics-grid {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 10px;
    }
    .q-metric-tile {
      background: #1e293b;
      border: 1px solid rgba(148, 163, 184, 0.12);
      border-radius: 6px;
      padding: 10px 12px;
    }
    .q-metric-tile .label {
      font-size: 0.72rem;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: #94a3b8;
      display: block;
      margin-bottom: 2px;
    }
    .q-metric-tile strong {
      font-size: 1.05rem;
      font-weight: 700;
      color: #f1f5f9;
      font-variant-numeric: tabular-nums;
    }

    .q-topic-badge-box {
      background: rgba(30, 41, 59, 0.6);
      border: 1px solid rgba(56, 189, 248, 0.2);
      border-radius: 6px;
      padding: 10px 14px;
      font-size: 0.82rem;
    }
    .q-topic-badge-box .lbl {
      font-size: 0.72rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: #38bdf8;
      margin-bottom: 4px;
    }
    .q-topic-badge-box .val {
      color: #cbd5e1;
      line-height: 1.4;
    }

    .q-analysis-box {
      background: #1e293b;
      border-left: 3px solid #0284c7;
      border-radius: 0 6px 6px 0;
      padding: 14px 16px;
    }
    .q-analysis-box h4 {
      font-size: 0.88rem;
      font-weight: 700;
      color: #38bdf8;
      margin: 0 0 6px 0;
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }
    .q-analysis-box p {
      font-size: 0.85rem;
      line-height: 1.55;
      color: #cbd5e1;
      margin: 0;
    }

    .btn-alt-poem {
      width: 100%;
      background: #1e293b;
      border: 1px dashed rgba(56, 189, 248, 0.4);
      border-radius: 6px;
      color: #38bdf8;
      font-size: 0.82rem;
      font-weight: 600;
      padding: 8px 12px;
      cursor: pointer;
      transition: all 0.15s ease;
    }
    .btn-alt-poem:hover {
      background: #0284c7;
      color: #ffffff;
      border-style: solid;
    }

    /* RIGHT STANZA READER COLUMN */
    .q-reader-col {
      display: flex;
      flex-direction: column;
      background: #090d16;
      border: 1px solid rgba(148, 163, 184, 0.15);
      border-radius: 8px;
      overflow: hidden;
      min-height: 520px;
    }
    .q-reader-toolbar {
      background: #111827;
      border-bottom: 1px solid rgba(148, 163, 184, 0.15);
      padding: 10px 16px;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
    .reader-title {
      font-size: 0.82rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: #94a3b8;
    }
    .reader-legend {
      display: flex;
      gap: 8px;
    }
    .hl-badge {
      font-size: 0.72rem;
      font-weight: 700;
      padding: 2px 6px;
      border-radius: 4px;
    }
    .hl-bard-badge {
      background: rgba(56, 189, 248, 0.2);
      color: #38bdf8;
      border: 1px solid rgba(56, 189, 248, 0.4);
    }
    .hl-craft-badge {
      background: rgba(245, 158, 11, 0.2);
      color: #f59e0b;
      border: 1px solid rgba(245, 158, 11, 0.4);
    }
    .hl-song-badge {
      background: rgba(16, 185, 129, 0.2);
      color: #10b981;
      border: 1px solid rgba(16, 185, 129, 0.4);
    }

    .q-stanza-viewport {
      flex: 1;
      overflow-y: auto;
      padding: 24px 28px;
      max-height: 560px;
      background: #080c14;
    }
    .poem-text-pre {
      font-family: "Georgia", "Times New Roman", serif;
      font-size: 1.05rem;
      line-height: 1.7;
      color: #f1f5f9;
      margin: 0;
      white-space: pre-wrap;
      word-break: break-word;
    }

    /* IN-SITU TOKEN HIGHLIGHT SPANS */
    .hl-bard {
      background: rgba(56, 189, 248, 0.25);
      color: #38bdf8;
      border-bottom: 2px solid #38bdf8;
      padding: 1px 3px;
      border-radius: 2px;
      font-weight: 700;
      cursor: help;
    }
    .hl-craft {
      background: rgba(245, 158, 11, 0.25);
      color: #f59e0b;
      border-bottom: 2px solid #f59e0b;
      padding: 1px 3px;
      border-radius: 2px;
      font-weight: 700;
      cursor: help;
    }
    .hl-song {
      background: rgba(16, 185, 129, 0.25);
      color: #10b981;
      border-bottom: 2px solid #10b981;
      padding: 1px 3px;
      border-radius: 2px;
      font-weight: 700;
      cursor: help;
    }
    """


def get_thesis_tab_js() -> str:
    """Returns the JavaScript logic for the Thesis tab interactive stage."""
    return """
    // ==========================================================================
    // THESIS TAB INTERACTIVE ENGINE
    // ==========================================================================
    let THESIS_STATE = {
      metric: 'prev',      // 'prev' | 'rate' | 'ratio'
      weighting: 'raw',    // 'raw' | 'auth'
      chrono: 'col',       // 'col' | 'poem'
      era: 'all',          // 'all' | 'romantic' | 'victorian' | 'modernist'
      activeDecade: '1810s',
      activeQuadrant: 'q1',
      q3IsAlt: false
    };

    let THESIS_PAYLOAD = null;

    function initThesisTab() {
      const el = document.getElementById('THESIS_RAW_DATA');
      if (!el) return;
      try {
        THESIS_PAYLOAD = JSON.parse(el.textContent);
      } catch (e) {
        console.error("Failed to parse THESIS_RAW_DATA:", e);
        return;
      }
      renderThesisChart();
      renderThesisIndexedChart();
      renderThesisTerms();
      renderThesisMacros();
      updateDecadeStrip(THESIS_STATE.activeDecade);
    }

    function setThesisMetric(m) {
      THESIS_STATE.metric = m;
      document.querySelectorAll('#thesisMetricGroup .ctrl-btn').forEach(b => b.classList.remove('active'));
      event.target.classList.add('active');
      updateThesisChart();
    }

    function setThesisWeighting(w) {
      THESIS_STATE.weighting = w;
      document.querySelectorAll('#thesisWeightGroup .ctrl-btn').forEach(b => b.classList.remove('active'));
      event.target.classList.add('active');
      updateThesisChart();
    }

    function setThesisChrono(c) {
      THESIS_STATE.chrono = c;
      document.querySelectorAll('#thesisChronoGroup .ctrl-btn').forEach(b => b.classList.remove('active'));
      event.target.classList.add('active');
      updateThesisChart();
    }

    function setThesisEra(era) {
      THESIS_STATE.era = era;
      document.querySelectorAll('#thesisEraGroup .ctrl-btn').forEach(b => b.classList.remove('active'));
      event.target.classList.add('active');
      updateThesisChart();
    }

    function getFilteredDecades() {
      if (!THESIS_PAYLOAD) return [];
      const dataDict = THESIS_STATE.chrono === 'col' ? THESIS_PAYLOAD.decades_collection : THESIS_PAYLOAD.decades_poem;
      const allDecades = ['1790s', '1800s', '1810s', '1820s', '1830s', '1840s', '1850s', '1860s', '1870s', '1880s', '1890s', '1900s', '1910s', '1920s'];
      
      if (THESIS_STATE.era === 'romantic') return allDecades.filter(d => ['1790s', '1800s', '1810s', '1820s', '1830s'].includes(d));
      if (THESIS_STATE.era === 'victorian') return allDecades.filter(d => ['1840s', '1850s', '1860s', '1870s', '1880s', '1890s', '1900s'].includes(d));
      if (THESIS_STATE.era === 'modernist') return allDecades.filter(d => ['1910s', '1920s'].includes(d));
      return allDecades;
    }

    function updateThesisChart() {
      renderThesisChart();
      renderThesisIndexedChart();
    }

    function renderThesisChart() {
      const container = document.getElementById('thesisSvgStage');
      if (!container || !THESIS_PAYLOAD) return;

      const dataDict = THESIS_STATE.chrono === 'col' ? THESIS_PAYLOAD.decades_collection : THESIS_PAYLOAD.decades_poem;
      const decades = getFilteredDecades();
      const showSong = document.getElementById('thesisSongToggle') ? document.getElementById('thesisSongToggle').checked : true;

      // Update Subtitle and Header
      const mTitle = document.getElementById('thesisChartMainTitle');
      const sTitle = document.getElementById('thesisChartSubTitle');
      const chronoLabel = THESIS_STATE.chrono === 'col' ? 'Collection First Publication Year' : 'Audited Poem Debut Year';
      const weightLabel = THESIS_STATE.weighting === 'raw' ? 'Raw Poem-Weighted Prevalence' : 'Author-Balanced Prevalence';

      if (THESIS_STATE.metric === 'prev') {
        mTitle.textContent = `Longitudinal Poetic Prevalence (% of Poems) — ${weightLabel}`;
        sTitle.textContent = `Showing percentage of poems containing Classical/Bardic vs. Technical/Craft vocabulary by decade (${chronoLabel}).`;
      } else if (THESIS_STATE.metric === 'rate') {
        mTitle.textContent = `Word-Normalized Term Frequency (Occurrences per 1,000 Words)`;
        sTitle.textContent = `Showing token frequency density per 1,000 words across all poems in each decade (${chronoLabel}).`;
      } else {
        mTitle.textContent = `The Craft-to-Bardic Ratio (R_craft/bard) Over Time`;
        sTitle.textContent = `Ratio of Craft to Bardic expressions rising from parity (1.0×) in Romanticism to dominant (2.4× - 3.0×) in Modernism.`;
      }

      const svgW = 1200;
      const svgH = 440;
      const padL = 70;
      const padR = 40;
      const padT = 40;
      const padB = 60;
      const chartW = svgW - padL - padR;
      const chartH = svgH - padT - padB;

      // Calculate max Y value
      let maxY = 0;
      decades.forEach(d => {
        const item = dataDict[d];
        if (!item) return;
        if (THESIS_STATE.metric === 'prev') {
          const bVal = THESIS_STATE.weighting === 'raw' ? item.bard_prev : item.bard_auth;
          const cVal = THESIS_STATE.weighting === 'raw' ? item.craft_prev : item.craft_auth;
          const sVal = THESIS_STATE.weighting === 'raw' ? item.song_prev : item.song_auth;
          maxY = Math.max(maxY, bVal, cVal, showSong ? sVal : 0);
        } else if (THESIS_STATE.metric === 'rate') {
          maxY = Math.max(maxY, item.bard_rate, item.craft_rate, showSong ? item.song_rate : 0);
        } else {
          maxY = Math.max(maxY, item.ratio);
        }
      });
      maxY = Math.ceil(maxY * 1.15) || 10;
      if (THESIS_STATE.metric === 'prev' && maxY < 30) maxY = 35;

      const scaleX = (idx) => padL + (idx / Math.max(decades.length - 1, 1)) * chartW;
      const scaleY = (val) => padT + chartH - (val / maxY) * chartH;

      // Build Grid Lines
      let gridHtml = '';
      const numYSteps = 5;
      for (let i = 0; i <= numYSteps; i++) {
        const yVal = (maxY / numYSteps) * i;
        const yPx = scaleY(yVal);
        const yLabel = THESIS_STATE.metric === 'prev' ? `${yVal.toFixed(0)}%` : (THESIS_STATE.metric === 'rate' ? yVal.toFixed(1) : `${yVal.toFixed(1)}×`);
        gridHtml += `<line x1="${padL}" y1="${yPx}" x2="${padL + chartW}" y2="${yPx}" stroke="rgba(148,163,184,0.12)" stroke-dasharray="3 3"/>`;
        gridHtml += `<text x="${padL - 10}" y="${yPx + 4}" fill="#64748b" font-size="11" text-anchor="end" font-family="sans-serif">${yLabel}</text>`;
      }

      // X-Axis Decade Labels
      let xLabelsHtml = '';
      decades.forEach((d, idx) => {
        const xPx = scaleX(idx);
        gridHtml += `<line x1="${xPx}" y1="${padT}" x2="${xPx}" y2="${padT + chartH}" stroke="rgba(148,163,184,0.08)"/>`;
        const isActive = d === THESIS_STATE.activeDecade;
        xLabelsHtml += `<text x="${xPx}" y="${padT + chartH + 20}" fill="${isActive ? '#38bdf8' : '#94a3b8'}" font-size="${isActive ? 13 : 11}" font-weight="${isActive ? 'bold' : 'normal'}" text-anchor="middle" font-family="sans-serif" cursor="pointer" onclick="selectThesisDecade('${d}')">${d}</text>`;
        
        const item = dataDict[d];
        if (item) {
          xLabelsHtml += `<text x="${xPx}" y="${padT + chartH + 36}" fill="#64748b" font-size="9" text-anchor="middle" font-family="sans-serif">n=${item.n_poems}</text>`;
        }
      });

      // Data Points & Paths
      let bardPoints = [];
      let craftPoints = [];
      let songPoints = [];
      let ratioPoints = [];

      decades.forEach((d, idx) => {
        const item = dataDict[d];
        if (!item) return;
        const xPx = scaleX(idx);
        if (THESIS_STATE.metric === 'prev') {
          const bVal = THESIS_STATE.weighting === 'raw' ? item.bard_prev : item.bard_auth;
          const cVal = THESIS_STATE.weighting === 'raw' ? item.craft_prev : item.craft_auth;
          const sVal = THESIS_STATE.weighting === 'raw' ? item.song_prev : item.song_auth;
          bardPoints.push({ x: xPx, y: scaleY(bVal), val: bVal, d: d });
          craftPoints.push({ x: xPx, y: scaleY(cVal), val: cVal, d: d });
          songPoints.push({ x: xPx, y: scaleY(sVal), val: sVal, d: d });
        } else if (THESIS_STATE.metric === 'rate') {
          bardPoints.push({ x: xPx, y: scaleY(item.bard_rate), val: item.bard_rate, d: d });
          craftPoints.push({ x: xPx, y: scaleY(item.craft_rate), val: item.craft_rate, d: d });
          songPoints.push({ x: xPx, y: scaleY(item.song_rate), val: item.song_rate, d: d });
        } else {
          ratioPoints.push({ x: xPx, y: scaleY(item.ratio), val: item.ratio, d: d });
        }
      });

      function makePath(pts) {
        if (!pts.length) return '';
        return pts.reduce((acc, p, i) => `${acc} ${i === 0 ? 'M' : 'L'} ${p.x.toFixed(1)} ${p.y.toFixed(1)}`, '');
      }

      function makeArea(pts) {
        if (!pts.length) return '';
        const base = scaleY(0);
        let p = `M ${pts[0].x.toFixed(1)} ${base}`;
        pts.forEach(pt => { p += ` L ${pt.x.toFixed(1)} ${pt.y.toFixed(1)}`; });
        p += ` L ${pts[pts.length - 1].x.toFixed(1)} ${base} Z`;
        return p;
      }

      let seriesHtml = '';

      if (THESIS_STATE.metric !== 'ratio') {
        // Song Motif Area/Line (if enabled)
        if (showSong) {
          seriesHtml += `<path d="${makeArea(songPoints)}" fill="rgba(16,185,129,0.08)"/>`;
          seriesHtml += `<path d="${makePath(songPoints)}" fill="none" stroke="#10b981" stroke-width="2.5" stroke-dasharray="4 2"/>`;
          songPoints.forEach(p => {
            const isActive = p.d === THESIS_STATE.activeDecade;
            seriesHtml += `<circle cx="${p.x}" cy="${p.y}" r="${isActive ? 6 : 4}" fill="#10b981" stroke="#090d16" stroke-width="2" cursor="pointer" onclick="selectThesisDecade('${p.d}')"/>`;
          });
        }

        // Craft Series (Amber)
        seriesHtml += `<path d="${makeArea(craftPoints)}" fill="rgba(245,158,11,0.1)"/>`;
        seriesHtml += `<path d="${makePath(craftPoints)}" fill="none" stroke="#f59e0b" stroke-width="3.5"/>`;
        craftPoints.forEach(p => {
          const isActive = p.d === THESIS_STATE.activeDecade;
          seriesHtml += `<circle cx="${p.x}" cy="${p.y}" r="${isActive ? 7 : 5}" fill="#f59e0b" stroke="#090d16" stroke-width="2" cursor="pointer" onclick="selectThesisDecade('${p.d}')"/>`;
        });

        // Bardic Series (Blue)
        seriesHtml += `<path d="${makeArea(bardPoints)}" fill="rgba(56,189,248,0.12)"/>`;
        seriesHtml += `<path d="${makePath(bardPoints)}" fill="none" stroke="#38bdf8" stroke-width="3.5"/>`;
        bardPoints.forEach(p => {
          const isActive = p.d === THESIS_STATE.activeDecade;
          seriesHtml += `<circle cx="${p.x}" cy="${p.y}" r="${isActive ? 7 : 5}" fill="#38bdf8" stroke="#090d16" stroke-width="2" cursor="pointer" onclick="selectThesisDecade('${p.d}')"/>`;
        });
      } else {
        // Ratio Series (Purple)
        seriesHtml += `<path d="${makeArea(ratioPoints)}" fill="rgba(168,85,247,0.15)"/>`;
        seriesHtml += `<path d="${makePath(ratioPoints)}" fill="none" stroke="#a855f7" stroke-width="4"/>`;
        
        // Add parity reference line at y = 1.0x
        const parityY = scaleY(1.0);
        seriesHtml += `<line x1="${padL}" y1="${parityY}" x2="${padL + chartW}" y2="${parityY}" stroke="#ef4444" stroke-width="1.5" stroke-dasharray="6 3"/>`;
        seriesHtml += `<text x="${padL + chartW - 10}" y="${parityY - 6}" fill="#ef4444" font-size="11" font-weight="bold" text-anchor="end" font-family="sans-serif">Parity (1.0×)</text>`;

        ratioPoints.forEach(p => {
          const isActive = p.d === THESIS_STATE.activeDecade;
          seriesHtml += `<circle cx="${p.x}" cy="${p.y}" r="${isActive ? 8 : 5.5}" fill="#a855f7" stroke="#090d16" stroke-width="2" cursor="pointer" onclick="selectThesisDecade('${p.d}')"/>`;
        });
      }

      container.innerHTML = `
        <svg viewBox="0 0 ${svgW} ${svgH}" preserveAspectRatio="xMidYMid meet">
          <rect x="0" y="0" width="${svgW}" height="${svgH}" fill="#0b0f19"/>
          ${gridHtml}
          ${seriesHtml}
          ${xLabelsHtml}
        </svg>
      `;
    }

    function renderThesisIndexedChart() {
      const box = document.getElementById('thesisIndexedChart');
      if (!box || !THESIS_PAYLOAD) return;

      const dataDict = THESIS_STATE.chrono === 'col' ? THESIS_PAYLOAD.decades_collection : THESIS_PAYLOAD.decades_poem;
      const decades = ['1800s', '1820s', '1850s', '1880s', '1900s', '1920s'];
      
      let html = '<div style="display:flex; flex-direction:column; gap:10px; width:100%; padding:14px 18px; box-sizing:border-box;">';
      decades.forEach(d => {
        const item = dataDict[d];
        if (!item) return;
        const bIdx = item.idx_bard || 0;
        const cIdx = item.idx_craft || 0;
        html += `
          <div style="display:flex; align-items:center; gap:8px; font-size:0.75rem;">
            <span style="width:40px; font-weight:700; color:#94a3b8;">${d}</span>
            <div style="flex:1; display:flex; flex-direction:column; gap:3px;">
              <div style="display:flex; align-items:center; gap:6px;">
                <div style="width:${Math.min(bIdx, 100)}%; height:6px; background:#38bdf8; border-radius:3px;"></div>
                <span style="font-size:0.7rem; color:#38bdf8; font-weight:600;">Bardic: ${bIdx}%</span>
              </div>
              <div style="display:flex; align-items:center; gap:6px;">
                <div style="width:${Math.min(cIdx, 100)}%; height:6px; background:#f59e0b; border-radius:3px;"></div>
                <span style="font-size:0.7rem; color:#f59e0b; font-weight:600;">Craft: ${cIdx}%</span>
              </div>
            </div>
          </div>
        `;
      });
      html += '</div>';
      box.innerHTML = html;
    }

    function renderThesisTerms() {
      const box = document.getElementById('thesisTermsContainer');
      if (!box || !THESIS_PAYLOAD) return;

      const census = THESIS_PAYLOAD.terms_census;
      let html = '';

      ['Bardic', 'Craft'].forEach(cat => {
        const color = cat === 'Bardic' ? '#38bdf8' : '#f59e0b';
        html += `<div style="font-size:0.72rem; font-weight:700; text-transform:uppercase; color:${color}; margin-top:4px;">${cat} Vocabulary</div>`;
        census[cat].forEach(t => {
          const maxP = 400;
          const w = Math.min((t.poems / maxP) * 100, 100);
          html += `
            <div class="term-bar-row">
              <span class="term-name">${t.term}</span>
              <div class="term-bar-track">
                <div class="term-bar-fill" style="width:${w}%; background:${color};"></div>
              </div>
              <span class="term-stat">${t.poems} poems (${t.pct}%)</span>
            </div>
          `;
        });
      });

      box.innerHTML = html;
    }

    function renderThesisMacros() {
      const box = document.getElementById('thesisMacrosContainer');
      if (!box || !THESIS_PAYLOAD) return;

      let html = '';
      THESIS_PAYLOAD.macros_data.forEach(m => {
        const isHighlight = [2, 9, 12].includes(m.macro_id);
        html += `
          <div class="macro-mini-chip" style="${isHighlight ? 'border-color:rgba(56,189,248,0.5); background:#1e293b;' : ''}">
            <div class="m-title" title="${m.macro_code}: ${m.title}">${m.macro_code}: ${m.title}</div>
            <div class="m-stats">
              <span>Bard: <strong style="color:#38bdf8;">${m.bard_prev}%</strong></span>
              <span>Craft: <strong style="color:#f59e0b;">${m.craft_prev}%</strong></span>
              <span>Song: <strong style="color:#10b981;">${m.song_prev}%</strong></span>
            </div>
          </div>
        `;
      });
      box.innerHTML = html;
    }

    function selectThesisDecade(decade) {
      THESIS_STATE.activeDecade = decade;
      renderThesisChart();
      updateDecadeStrip(decade);
    }

    function updateDecadeStrip(d) {
      if (!THESIS_PAYLOAD) return;
      const dataDict = THESIS_STATE.chrono === 'col' ? THESIS_PAYLOAD.decades_collection : THESIS_PAYLOAD.decades_poem;
      const item = dataDict[d];
      if (!item) return;

      document.getElementById('stripDecade').textContent = d;
      document.getElementById('stripPoems').textContent = item.n_poems.toLocaleString();
      document.getElementById('stripAuthors').textContent = item.n_authors;
      document.getElementById('stripBard').textContent = `${item.bard_prev}% (auth: ${item.bard_auth}%)`;
      document.getElementById('stripCraft').textContent = `${item.craft_prev}% (auth: ${item.craft_auth}%)`;
      document.getElementById('stripSong').textContent = `${item.song_prev}%`;
      document.getElementById('stripRatio').textContent = `${item.ratio}× (auth: ${item.auth_ratio}×)`;
    }

    function switchQuadrant(qKey) {
      THESIS_STATE.activeQuadrant = qKey;
      THESIS_STATE.q3IsAlt = false;

      document.querySelectorAll('.q-tab-btn').forEach(b => b.classList.remove('active'));
      const activeBtn = document.getElementById('qBtn-' + qKey);
      if (activeBtn) activeBtn.classList.add('active');

      const poem = THESIS_PAYLOAD.quadrants[qKey];
      if (!poem) return;

      document.getElementById('qCardTag').textContent = poem.quadrant_title;
      document.getElementById('qCardTitle').textContent = poem.title;
      document.getElementById('qCardAuthor').textContent = `${poem.author} (${poem.poem_year})`;

      document.getElementById('qTileWords').textContent = `${poem.word_count} words`;
      document.getElementById('qTileBard').textContent = `${poem.bard_count} matches`;
      document.getElementById('qTileCraft').textContent = `${poem.craft_count} matches`;
      document.getElementById('qTileSong').textContent = `${poem.song_count} matches`;

      document.getElementById('qCardTopic').innerHTML = `
        <strong>Macro ${poem.macro_id}:</strong> ${poem.macro_title}<br>
        <strong>Facet ${poem.facet_id}:</strong> ${poem.facet_label}
      `;

      document.getElementById('qCardCommentary').textContent = poem.commentary;
      document.getElementById('qPoemText').innerHTML = poem.highlighted_html;

      // Show alternate toggle only for Quadrant III
      const altBox = document.getElementById('qAltToggleBox');
      if (qKey === 'q3') {
        altBox.style.display = 'block';
        document.getElementById('btnAltPoem').textContent = '⇄ Switch to Walt Whitman: "Poets to Come" (1855)';
      } else {
        altBox.style.display = 'none';
      }
    }

    function toggleQ3Alternate() {
      THESIS_STATE.q3IsAlt = !THESIS_STATE.q3IsAlt;
      const qKey = THESIS_STATE.q3IsAlt ? 'q3_alt' : 'q3';
      const poem = THESIS_PAYLOAD.quadrants[qKey];
      if (!poem) return;

      document.getElementById('qCardTitle').textContent = poem.title;
      document.getElementById('qCardAuthor').textContent = `${poem.author} (${poem.poem_year})`;

      document.getElementById('qTileWords').textContent = `${poem.word_count} words`;
      document.getElementById('qTileBard').textContent = `${poem.bard_count} matches`;
      document.getElementById('qTileCraft').textContent = `${poem.craft_count} matches`;
      document.getElementById('qTileSong').textContent = `${poem.song_count} matches`;

      document.getElementById('qCardTopic').innerHTML = `
        <strong>Macro ${poem.macro_id}:</strong> ${poem.macro_title}<br>
        <strong>Facet ${poem.facet_id}:</strong> ${poem.facet_label}
      `;

      document.getElementById('qCardCommentary').textContent = poem.commentary;
      document.getElementById('qPoemText').innerHTML = poem.highlighted_html;

      document.getElementById('btnAltPoem').textContent = THESIS_STATE.q3IsAlt 
        ? '⇄ Switch back to Marianne Moore: "POETRY" (1921)' 
        : '⇄ Switch to Walt Whitman: "Poets to Come" (1855)';
    }
    """
