#!/usr/bin/env python3
"""Build the public, aggregate-only Where Motifs Gather (Birds & Birdsong) dashboard pane."""
from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "outputs/topic_discovery/index.html"
EXP = ROOT / "motif_expansion/review_package"
CLOSURE = ROOT / "hidden_motifs/runs/three_motif_harmonization_v3_1_1"
CANDIDATES_CSV = ROOT / "Where_Motifs_Gather_Corpus_B_134_Candidates.csv"

FAMILIES = ("birds",)
PERIODS = ("1798–1839", "1840–1869", "1870–1899", "1900–1929")
COLORS = {"birds": "#54A6CF"}
LABELS = {"birds": "Birds & Birdsong"}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def select(rows: list[dict[str, str]], fields: tuple[str, ...]) -> list[dict[str, str]]:
    return [{k: r[k] for k in fields} for r in rows if r.get("family") in FAMILIES]


def aggregate_panel(rows: list[dict[str, str]]) -> list[dict[str, int | str]]:
    out = []
    for family in FAMILIES:
        g = [r for r in rows if r["family"] == family]
        assert len(g) == 40, f"Expected 40 {family} cases, got {len(g)}"
        positive = [r for r in g if r["presence_disposition"] == "admitted" and r["presence_value"] == "Present"]
        absent = sum(r["presence_disposition"] == "admitted" and r["presence_value"] == "Absent" for r in g)
        proposals = [r for r in positive if int(r["active_function_claims"]) > 0]
        none = sum(r["function_assessment"] == "None_supported" and r["function_disposition"] == "complete" for r in positive)
        out.append({
            "family": family,
            "selected": len(g),
            "present": len(positive),
            "absent": absent,
            "unresolved": len(g) - len(positive) - absent,
            "usable": len(positive) + absent,
            "function_proposals": sum(int(r["active_function_claims"]) for r in g),
            "cases_with_proposal": len(proposals),
            "none_complete": none,
            "no_proposal_unresolved": len(positive) - len(proposals) - none,
            "complete_function_assessments": sum(r["function_disposition"] == "complete" for r in positive),
            "fully_admitted": sum(r["case_disposition"] == "fully_admitted" for r in g),
            "partially_admitted": sum(r["case_disposition"] == "partially_admitted" for r in g),
        })
    return out


def build_data() -> dict:
    paths = {
        "period_population": EXP / "00_baseline/period_population.csv",
        "periods": EXP / "02_retrieval/family_period_summary.csv",
        "decades": EXP / "02_retrieval/family_decade_summary.csv",
        "author_sensitivity": EXP / "02_retrieval/family_author_sensitivity.csv",
        "localization": EXP / "03_localization/localization_summary.csv",
        "localization_sensitivity": EXP / "03_localization/localization_sensitivity.csv",
        "model_overlap": EXP / "04_model_comparison/model_overlap_summary.csv",
        "budgets": EXP / "04_model_comparison/matched_budget_comparison.csv",
        "budget_pairs": EXP / "04_model_comparison/matched_budget_set_overlap.csv",
        "uniform_cases": CLOSURE / "02_offline/case_dispositions.csv",
        "adaptive_cases": CLOSURE / "04_comparison/final_case_dispositions.csv",
    }
    tables = {name: read_csv(path) for name, path in paths.items()}

    periods = select(
        tables["periods"],
        ("family", "period", "poems", "candidates", "direct_candidates", "ambiguous_only_candidates", "candidate_rate"),
    )
    decades = select(
        tables["decades"],
        ("family", "decade", "poems", "candidates", "direct_candidates", "ambiguous_only_candidates"),
    )
    author = select(
        tables["author_sensitivity"],
        (
            "family", "period", "eligible_poems", "candidates", "leading_author",
            "leading_author_n", "leading_author_share", "author_hhi", "effective_authors",
            "author_balanced_candidate_rate", "candidate_rate_without_leader",
        ),
    )
    loc = select(
        tables["localization"],
        (
            "family", "subset", "candidate_n", "raw_distinct_segment_recurrence_n",
            "raw_distinct_segment_recurrence_rate", "direct_only_recurrence_n",
            "direct_only_recurrence_rate", "multi_segment_n", "single_segment_n",
            "candidate_median_coverage",
        ),
    )
    sens = select(
        tables["localization_sensitivity"],
        (
            "family", "sensitivity", "candidate_n", "recurrence_n", "recurrence_rate",
            "mean_coverage", "median_coverage", "leading_author", "recurrence_rate_without_leader",
        ),
    )
    overlap = select(
        tables["model_overlap"],
        (
            "family", "method", "eligible_n", "lexical_candidates", "model_selected",
            "intersection", "lexical_overlap_fraction", "model_overlap_fraction",
            "jaccard", "lexical_only", "model_only", "missed_by_both",
        ),
    )
    budgets = select(
        tables["budgets"],
        (
            "family", "budget_type", "K", "method", "lexical_candidates", "selected",
            "lexical_intersection", "fraction_lexical_candidates_selected",
            "selected_lexical_fraction", "tie_break",
        ),
    )
    # Deliberately omit *_candidate_ids from this table.
    bp_fields = (
        "family", "budget_type", "K", "method_a", "method_b", "selection_intersection",
        "selection_union", "selection_jaccard", "a_only_candidates", "b_only_candidates",
        "shared_candidates",
    )
    budget_pairs = select(tables["budget_pairs"], bp_fields)

    candidate_totals = {f: sum(int(r["candidates"]) for r in periods if r["family"] == f) for f in FAMILIES}
    direct_totals = {f: sum(int(r["direct_candidates"]) for r in periods if r["family"] == f) for f in FAMILIES}
    ambig_totals = {f: sum(int(r["ambiguous_only_candidates"]) for r in periods if r["family"] == f) for f in FAMILIES}

    assert candidate_totals == {"birds": 3273}
    assert direct_totals == {"birds": 2294}
    assert ambig_totals == {"birds": 979}
    assert len(periods) == 4 and {r["period"] for r in periods} == set(PERIODS)
    assert sum(int(r["poems"]) for r in tables["period_population"]) == 12123

    uniform = aggregate_panel(tables["uniform_cases"])
    adaptive = aggregate_panel(tables["adaptive_cases"])
    assert uniform[0]["present"] == 29 and uniform[0]["absent"] == 4 and uniform[0]["usable"] == 33
    assert uniform[0]["function_proposals"] == 16 and uniform[0]["cases_with_proposal"] == 14
    assert adaptive[0]["present"] == 31 and adaptive[0]["absent"] == 4 and adaptive[0]["usable"] == 35

    review_path = CLOSURE / "05_literary_review/review_status.json"
    review = json.loads(review_path.read_text(encoding="utf-8"))
    assert review.get("first_assessments_received") == 0 and review.get("agreement_calculated") is False

    candidate_rows = read_csv(CANDIDATES_CSV)
    assert len(candidate_rows) == 134 and all(r["admission_status"] == "Pending" for r in candidate_rows)
    extension_periods = Counter(r["provisional_period"] for r in candidate_rows)

    wave1_1798 = extension_periods["1798–1839"]
    wave1_1840 = extension_periods["1840–1869"]
    wave2_1870 = extension_periods["1870–1899"]
    wave2_1900 = extension_periods["1900–1929"]
    wave1_total = wave1_1798 + wave1_1840
    wave2_total = wave2_1870 + wave2_1900

    sources = {str(path.relative_to(ROOT)): sha(path) for path in paths.values()}
    sources[str(review_path.relative_to(ROOT))] = sha(review_path)
    sources[str(CANDIDATES_CSV.relative_to(ROOT))] = sha(CANDIDATES_CSV)

    return {
        "schema": "wmg-aggregates-birds-v4",
        "family_order": list(FAMILIES),
        "period_order": list(PERIODS),
        "sources": sources,
        "period_population": tables["period_population"],
        "periods": periods,
        "decades": decades,
        "author_sensitivity": author,
        "localization": loc,
        "localization_sensitivity": sens,
        "overlap": overlap,
        "budgets": budgets,
        "budget_pairs": budget_pairs,
        "candidate_totals": candidate_totals,
        "direct_totals": direct_totals,
        "ambiguous_totals": ambig_totals,
        "distinct_candidates": candidate_totals["birds"],
        "uniform": uniform,
        "adaptive": adaptive,
        "reader_review": {
            "status": "pending",
            "cases": 16,
            "first_assessments_received": review.get("first_assessments_received", 0),
            "agreement_calculated": review.get("agreement_calculated", False),
        },
        "extension_design": {
            "status": "pending_admission",
            "admitted_volumes": sum(r["admission_status"] == "Admitted" for r in candidate_rows),
            "candidate_total": len(candidate_rows),
            "priority_waves": {
                "wave_1_early": {
                    "total": wave1_total,
                    "1798_1839": wave1_1798,
                    "1840_1869": wave1_1840,
                },
                "wave_2_reserve": {
                    "total": wave2_total,
                    "1870_1899": wave2_1870,
                    "1900_1929": wave2_1900,
                },
            },
            "volume_ceiling": 300,
            "stopping_rule": "motif_neutral_all_poem_diversity_gate",
            "diversity_targets_early_periods": {
                "periods": ["1798–1839", "1840–1869"],
                "min_all_poem_neff": 8.0,
                "max_largest_author_share": 0.30,
                "min_additional_non_british_irish_authors_per_period": 3,
            },
        },
        "revised_plan": {
            "total_active_hours": "180–270",
            "indicative_weeks": 20,
            "second_reader_gate_label": "Gate for independently validated literary assessment",
            "second_reader_hours": "2–3",
            "second_reader_overlap_cases": 8,
            "missed_by_all_audit": {
                "design": "staged",
                "initial_total": 30,
                "initial_zero_positive_upper_bound_95": 0.095,
                "expansion_trigger": ">=1 confirmed positive OR >=3/30 (10%) unresolved",
                "conditional_max_total": 60,
            },
            "annotation_budget": {
                "working_target_total": "170–200",
                "working_retrieved_pairs": "140–170",
                "illustrative_positives_per_cell_at_65pct": "23–28",
                "conditional_ceiling_total": 300,
                "conditional_ceiling_retrieved": 240,
                "conditional_ceiling_positives_per_cell_at_65pct": 39.0,
            },
            "r3_production_authorization": "Initial held-out R3 reference check on Birds & Birdsong pairs evaluated on agreement and evidence validity before large-scale assisted interpretation",
            "h4_analysis_hierarchy": {
                "primary": "Four-period weighted descriptive trajectories for Birds & Birdsong + contextually grounded close readings",
                "secondary": "At most two prespecified binary contrasts (Holm-adjusted)",
                "stretch": "Period logistic regression (conditional on sample ceiling and modeling gates)",
            },
        },
        "methodology_visuals": {
            "status_badge": "Planned Design · Pending Execution",
            "r1_r3_flow": [
                {
                    "step": "1. R1 Title-Blind Benchmark",
                    "detail": "16 Birds & Birdsong cases × 3 new 12B–14B models (48 runs) vs. Qwen2.5 14B baseline; original codebook frozen.",
                },
                {
                    "step": "2. Masked Human Review",
                    "detail": "16 primary avian cases (title-inclusive) + 8 independent second-reader overlap (Gate for independently validated literary assessment) + 14-day repeat.",
                },
                {
                    "step": "3. Formal Controls & Codebook",
                    "detail": "Check strophic architecture/mean line length and refrain/line parallelism against locked avian judgments, then freeze definitions.",
                },
                {
                    "step": "4. R1 Candidate Freeze",
                    "detail": "Freeze candidate protocol; check ≥75% avian usability (≥12/16) plus evidence validity and inter-rater agreement.",
                },
                {
                    "step": "5. R3 Held-Out Authorization",
                    "detail": "Initial held-out R3 reference check on Birds & Birdsong pairs authorizes R4 assisted scaling or triggers researcher-led fallback.",
                },
            ],
            "h4_funnel": {
                "regression_gate_per_cell": 50,
                "joint_yield_assumption": 0.65,
                "scenarios": [
                    {"label": "170 pairs (Working min)", "total": 170, "audit": 30, "retrieved": 140, "pos_per_cell": 22.8},
                    {"label": "180 pairs (Illustrative)", "total": 180, "audit": 30, "retrieved": 150, "pos_per_cell": 24.4},
                    {"label": "200 pairs (Working max)", "total": 200, "audit": 30, "retrieved": 170, "pos_per_cell": 27.6},
                    {"label": "300 pairs (Conditional ceiling)", "total": 300, "audit": 60, "retrieved": 240, "pos_per_cell": 39.0},
                ],
                "audit_note": "Birds & Birdsong (4 period cells): initial 30 missed-by-all controls (9.50% one-sided 95% bound). Expansion trigger: ≥1 positive or ≥3/30 (10%) unresolved.",
            },
            "corpus_b_waves": {
                "early_baselines": [
                    {"period": "1798–1839", "poems": 1650, "authors": 15, "neff": 4.4, "top_author": "Felicia Hemans", "top_share": 41.1, "wave1_candidates": wave1_1798},
                    {"period": "1840–1869", "poems": 2806, "authors": 20, "neff": 4.06, "top_author": "Emily Dickinson", "top_share": 45.5, "wave1_candidates": wave1_1840},
                ],
                "targets": {
                    "neff_min": 8.0,
                    "max_share_pct": 30.0,
                    "min_non_uk_ie_authors": 3,
                    "wave1_total": wave1_total,
                    "wave2_reserve_total": wave2_total,
                    "combined_ceiling": 300,
                },
            },
        },
    }


STYLE = r'''
#pane-motifs{overflow-y:auto}#pane-motifs .wmg-root{--wmg-birds:#54A6CF;max-width:none;width:100%;margin:0 auto;padding:clamp(14px,2vw,30px);color:var(--text-main);overflow-wrap:anywhere}#pane-motifs .wmg-hero{padding:clamp(20px,4vw,42px);background:radial-gradient(ellipse at 85% 0,rgba(84,166,207,.15),transparent 45%),var(--bg-surface);border:1px solid var(--border-subtle);border-radius:var(--radius-md)}#pane-motifs .wmg-hero h2{font-size:clamp(28px,4vw,42px);margin:0 0 8px}#pane-motifs .wmg-hero p{color:var(--text-muted);max-width:900px}#pane-motifs .wmg-nav{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 28px;position:sticky;top:0;z-index:3;padding:8px 0;background:var(--bg-base)}#pane-motifs .wmg-nav a{padding:8px 12px;border:1px solid var(--border-subtle);border-radius:var(--radius-md);background:var(--bg-card);color:var(--text-main);text-decoration:none;font-size:13px}#pane-motifs .wmg-nav a:focus-visible,#pane-motifs button:focus-visible,#pane-motifs select:focus-visible,#pane-motifs input:focus-visible{outline:2px solid #38BDF8;outline-offset:3px}#pane-motifs section{margin:30px 0;scroll-margin-top:80px}#pane-motifs section>h3{font-size:23px;border-bottom:1px solid var(--border-subtle);padding-bottom:10px}#pane-motifs .wmg-grid{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr))}#pane-motifs .wmg-card{min-width:0;background:var(--bg-card);padding:16px;border:1px solid var(--border-subtle);border-radius:var(--radius-md)}#pane-motifs .wmg-card h4{margin:0 0 8px;font-size:17px}#pane-motifs .wmg-card h5{margin:16px 0 8px}#pane-motifs .wmg-caption{font-size:.84rem;color:var(--text-muted);line-height:1.55;margin:12px 0 0}#pane-motifs .wmg-small{font-size:.9rem;color:var(--text-muted)}#pane-motifs .wmg-statrow{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:10px;margin:16px 0}#pane-motifs #wmg-overview .wmg-grid{grid-template-columns:1fr}#pane-motifs #wmg-family-graph{width:100%;min-width:0;margin:12px 0}#pane-motifs .wmg-stat{padding:13px;background:var(--bg-elevated);border-radius:8px}#pane-motifs .wmg-stat strong{display:block;font-size:21px}#pane-motifs .wmg-track{height:16px;background:var(--bg-elevated);border-radius:5px;overflow:hidden;display:flex}#pane-motifs .wmg-fill{height:100%;display:block;min-width:0}#pane-motifs .wmg-row{margin:10px 0}#pane-motifs .wmg-row-label{display:flex;justify-content:space-between;gap:12px;font-size:13px;margin-bottom:5px}#pane-motifs .wmg-family{font-weight:650}#pane-motifs .wmg-table-wrap{overflow-x:auto;margin-top:12px}#pane-motifs table{width:100%;border-collapse:collapse;font-size:13px}#pane-motifs th,#pane-motifs td{padding:8px;border-bottom:1px solid var(--border-subtle);text-align:left;vertical-align:top}#pane-motifs th{color:var(--text-muted);font-weight:600}#pane-motifs .wmg-controls{display:flex;gap:12px;flex-wrap:wrap;align-items:center;margin:12px 0}#pane-motifs .wmg-controls label{display:flex;gap:7px;align-items:center;font-size:13px}#pane-motifs select,#pane-motifs input[type=range]{accent-color:#38BDF8}#pane-motifs .wmg-grid-matrix{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:5px}#pane-motifs .wmg-cell{padding:9px 5px;text-align:center;border-radius:6px;background:var(--bg-elevated);font-size:12px}#pane-motifs .wmg-flow{display:flex;align-items:stretch;gap:10px;flex-wrap:wrap}#pane-motifs .wmg-flow>div{flex:1 1 150px;padding:13px;border:1px solid var(--border-subtle);border-radius:8px;background:var(--bg-elevated)}#pane-motifs .wmg-arrow{align-self:center;color:#94A3B8;font-size:20px}#pane-motifs svg{max-width:100%;height:auto}#pane-motifs .wmg-timeline{border-left:2px solid var(--border-subtle);margin:15px 0 0 10px;padding-left:18px}#pane-motifs .wmg-phase{margin:0 0 16px;position:relative;padding:10px 12px;background:var(--bg-elevated);border-radius:8px}#pane-motifs .wmg-phase-meta{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:6px}#pane-motifs .wmg-status{display:inline-flex;padding:3px 8px;border:1px solid var(--border-subtle);border-radius:999px;font-size:11px;color:var(--text-muted)}#pane-motifs .wmg-phase:before{content:'';position:absolute;left:-25px;top:15px;width:10px;height:10px;border-radius:50%;background:#64748B;border:2px solid var(--bg-base)}#pane-motifs .wmg-phase.done:before{background:#10B981}#pane-motifs .wmg-caveat{border-left:3px solid #C5C7CC;padding:10px 12px;background:rgba(197,199,204,.06);color:var(--text-muted)}@media(max-width:600px){#pane-motifs .wmg-nav{position:static}#pane-motifs .wmg-grid-matrix{grid-template-columns:repeat(2,minmax(0,1fr))}}@media print{#pane-motifs .wmg-nav,#pane-motifs .wmg-controls{display:none}#pane-motifs .wmg-card{break-inside:avoid}}
'''

PANE = r'''<div id="pane-motifs" class="view-pane"><div class="wmg-root">
<header class="wmg-hero"><h2>Where Motifs Gather</h2><p><strong>Birds &amp; Birdsong: Thematic and Symbolic Transformations in English-Language Poetry, 1798–1929</strong></p><p>How recurring avian motifs can matter in context without being a poem’s dominant subject. The computational evidence motivates a literary-historical investigation; it does not establish historical symbolic transformation.</p><div class="wmg-statrow"><div class="wmg-stat"><strong>12,123</strong><span>working poem records</span></div><div class="wmg-stat"><strong>89</strong><span>authors</span></div><div class="wmg-stat"><strong>166</strong><span>books</span></div><div class="wmg-stat"><strong>1798–1929</strong><span>132 inclusive calendar years</span></div><div class="wmg-stat"><strong>3,273</strong><span>Birds &amp; Birdsong candidates</span></div><div class="wmg-stat"><strong>2,294</strong><span>direct avian candidates</span></div></div><p class="wmg-caption">The 3,273 Birds &amp; Birdsong lexical candidates comprise 2,294 direct and 979 ambiguous-only candidate poems in Core A (27.0% of working poem records). The 166 books are catalog records, not a historically eligible research corpus. Candidate counts are not prevalence estimates or contextual confirmations.</p></header>
<nav class="wmg-nav" aria-label="Motif research sections"><a href="#wmg-overview">Overview</a><a href="#wmg-retrieval">Hidden motifs &amp; retrieval</a><a href="#wmg-history">Historical patterns</a><a href="#wmg-feasibility">Feasibility</a><a href="#wmg-evidence">Literary evidence &amp; work plan</a></nav>
<section id="wmg-overview"><h3>Research Overview</h3><div class="wmg-grid"><article class="wmg-card" id="wmg-overview-families"></article><article class="wmg-card" id="wmg-framework"></article></div></section>
<section id="wmg-retrieval"><h3>Hidden Motifs &amp; Retrieval</h3><div class="wmg-grid"><article class="wmg-card" id="wmg-overlap"></article><article class="wmg-card" id="wmg-recurrence"></article><article class="wmg-card" id="wmg-pooling"></article><article class="wmg-card" id="wmg-budget"></article></div></section>
<section id="wmg-history"><h3>Historical Patterns</h3><div class="wmg-grid"><article class="wmg-card" id="wmg-trajectories"></article><article class="wmg-card" id="wmg-authors"></article><article class="wmg-card" id="wmg-functions-history"></article></div></section>
<section id="wmg-feasibility"><h3>Feasibility</h3><div class="wmg-grid"><article class="wmg-card" id="wmg-panel"></article><article class="wmg-card" id="wmg-avian-diagnostic"></article></div></section>
<section id="wmg-evidence"><h3>Literary Evidence &amp; Work Plan</h3><div class="wmg-grid"><article class="wmg-card" id="wmg-explorer"></article><article class="wmg-card" id="wmg-close-reading"></article><div class="wmg-method-grid" id="wmg-methodology-suite">
<article class="wmg-card wmg-card-wide"><div class="wmg-card-head"><div><h4>R1–R3 Validation &amp; Production Authorization Flow</h4><p class="wmg-sub">Separates freezing the Birds &amp; Birdsong candidate protocol in R1 from authorizing large-scale assisted interpretation in R3.</p></div><span class="wmg-badge-planned">Planned Design · Pending Execution</span></div><div id="wmg-r1r3-flow"></div></article>
<article class="wmg-card"><div class="wmg-card-head"><div><h4>Annotation Budget &amp; H4 Precision Funnel</h4><p class="wmg-sub">Assessable Birds &amp; Birdsong positives per period cell (4 cells) at 65% joint yield vs. the 50-positive regression gate.</p></div><span class="wmg-badge-planned">Planned Design · Pending Execution</span></div><div id="wmg-h4-funnel"></div></article>
<article class="wmg-card"><div class="wmg-card-head"><div><h4>Corpus B Priority Waves &amp; Motif-Neutral Diversity Gate</h4><p class="wmg-sub">All-poem early-period concentration (Core A baseline) vs. Wave 1 (56) / Wave 2 (78) stopping targets.</p></div><span class="wmg-badge-planned">Planned Design · Pending Execution</span></div><div id="wmg-corpus-b-waves"></div></article>
</div><article class="wmg-card" id="wmg-phases"></article></div><p class="wmg-caption">Source files and SHA-256 values for embedded aggregate tables are recorded in the data provenance object. No poem-level panel records, masked review identities, per-case judgments or candidate IDs are embedded.</p></section>
</div></div>'''

SCRIPT = r'''<script type="application/json" id="wmg-data">__WMG_JSON__</script>
<script>
window.WMG=(()=>{
 let initialized=false;
 const labels={birds:'Birds & Birdsong'};
 const colors={birds:'#54A6CF',direct:'#54A6CF',ambiguous:'#94A3B8',rate:'#F59E0B'};
 const methods={primary:'Two-Tier primary',hard:'Hard clustering',weighted_mean_065:'Weighted-mean affinity ≥0.65',maximum_065:'Maximum affinity ≥0.65'};
 const names={weighted_mean:'Weighted mean',maximum:'Maximum',background_adjusted:'Background adjusted'};
 const periods=['1798–1839','1840–1869','1870–1899','1900–1929'];
 const $=id=>document.getElementById(id), el=(tag,txt,cls)=>{const n=document.createElement(tag);if(txt!==undefined)n.textContent=txt;if(cls)n.className=cls;return n};
 const num=x=>x===''||x===null||x===undefined?null:Number(x), pct=x=>x===null?'—':(100*x).toFixed(1)+'%';
 const card=(id,title)=>{const n=$(id);n.replaceChildren();n.append(el('h4',title));return n};
 const cap=(node,s)=>node.append(el('p',s,'wmg-caption'));
 const table=(node,heads,rows)=>{const wrap=el('div',undefined,'wmg-table-wrap'),t=el('table'),thead=el('thead'),tr=el('tr');heads.forEach(h=>tr.append(el('th',h)));thead.append(tr);t.append(thead);const tb=el('tbody');rows.forEach(row=>{const r=el('tr');row.forEach(v=>r.append(el('td',String(v))));tb.append(r)});t.append(tb);wrap.append(t);node.append(wrap)};
 const bar=(node,label,value,total,color,display)=>{const v=num(value),d=num(total),valid=v!==null&&d!==null&&d>0,p=valid?Math.max(0,Math.min(100,100*v/d)):0,row=el('div',undefined,'wmg-row'),lab=el('div',undefined,'wmg-row-label');lab.append(el('span',label),el('span',valid?(display==='count'?`${v.toLocaleString()} / ${d.toLocaleString()}`:(display==='fraction'||display==='rate'||display==='score'?pct(v):`${v.toLocaleString()} / ${d.toLocaleString()} (${pct(v/d)})`)):'unavailable'));const track=el('div',undefined,'wmg-track');track.setAttribute('role','img');track.setAttribute('aria-label',`${label}: ${valid?`${v} of ${d}, ${pct(v/d)}`:'unavailable'}`);if(valid){const fill=el('span',undefined,'wmg-fill');fill.style.width=p+'%';fill.style.background=color;track.append(fill)}row.append(lab,track);node.append(row)};
 const stack=(node,label,parts,total)=>{const row=el('div',undefined,'wmg-row'),lab=el('div',undefined,'wmg-row-label');lab.append(el('span',label),el('span',total+' cases'));const track=el('div',undefined,'wmg-track');track.setAttribute('role','img');track.setAttribute('aria-label',label+': '+parts.map(p=>`${p[0]} ${p[1]}`).join(', '));parts.forEach(p=>{const f=el('span',undefined,'wmg-fill');f.style.width=(100*p[1]/total)+'%';f.style.background=p[2];f.title=`${p[0]}: ${p[1]}`;track.append(f)});row.append(lab,track);node.append(row);const legend=el('p',parts.map(p=>`${p[0]} ${p[1]}`).join(' · '),'wmg-small');node.append(legend)};
 const select=(node,label,options,change)=>{const l=el('label');l.append(el('span',label));const s=el('select');s.setAttribute('aria-label',label);options.forEach(([v,t])=>{const o=el('option',t);o.value=v;s.append(o)});s.addEventListener('change',change);l.append(s);node.append(l);return s};
 const families=['birds'];

 function renderMethodologySuite(data){const mv=data.methodology_visuals;if(!mv)return;const flow=document.getElementById('wmg-r1r3-flow'),funnel=document.getElementById('wmg-h4-funnel'),waves=document.getElementById('wmg-corpus-b-waves');
 if(flow){const count=mv.r1_r3_flow.length,points=mv.r1_r3_flow.map((_,i)=>40+i*230);flow.innerHTML=`<svg class="wmg-method-viz" viewBox="0 0 1000 44" role="img" aria-label="Five planned stages from R1 benchmark to R3 held-out authorization"><title>Five planned validation stages</title><desc>${count} sequential stages; see the cards below for details.</desc>${points.slice(0,-1).map((x,i)=>`<line x1="${x+10}" y1="22" x2="${points[i+1]-10}" y2="22" stroke="#64748b" stroke-width="2" marker-end="url(#wmg-arrow)"/>`).join('')}<defs><marker id="wmg-arrow" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0,0 L0,6 L6,3 z" fill="#64748b"/></marker></defs>${points.map((x,i)=>`<circle cx="${x}" cy="22" r="10" fill="#38bdf8"/><text x="${x}" y="26" text-anchor="middle" font-size="11" font-weight="700" fill="#082f49">${i+1}</text>`).join('')}</svg><div class="wmg-flow-track">${mv.r1_r3_flow.map(x=>`<div class="wmg-flow-step"><strong>${x.step}</strong><span>${x.detail}</span></div>`).join('')}</div><div class="wmg-note-box"><strong>Fallback rule:</strong> If R1 usability/agreement gates or the R3 held-out reference check fail, retain independent retrieval and shift to researcher-led annotation with descriptive H4 trajectories.</div>`}
 if(funnel){const gate=mv.h4_funnel.regression_gate_per_cell,max=60,gatePct=gate/max*100,scenarios=mv.h4_funnel.scenarios;const rows=scenarios.map((x,i)=>{const y=25+i*34,w=x.pos_per_cell/max*430;return `<text x="0" y="${y+12}" font-size="12" fill="#cbd5e1">${x.total}</text><rect x="42" y="${y}" width="430" height="18" rx="4" fill="#1e293b"/><rect x="42" y="${y}" width="${w.toFixed(1)}" height="18" rx="4" fill="#38bdf8"/><text x="${Math.min(480,48+w).toFixed(1)}" y="${y+13}" font-size="11" fill="#f8fafc">${x.pos_per_cell.toFixed(1)}</text>`}).join('');funnel.innerHTML=`<svg class="wmg-method-viz" viewBox="0 0 540 165" role="img" aria-label="Assessable Birds & Birdsong positives per period cell by annotation budget, with regression gate at ${gate}"><title>H4 positives-per-cell budget funnel</title><desc>Scenario values ${scenarios.map(x=>x.pos_per_cell.toFixed(1)).join(', ')}; red vertical line marks the ${gate}-positive gate.</desc>${rows}<line x1="${42+430*gatePct/100}" y1="15" x2="${42+430*gatePct/100}" y2="155" stroke="#ef4444" stroke-width="2"/><text x="${Math.min(480,42+430*gatePct/100+4)}" y="12" font-size="10" fill="#fca5a5">Gate ${gate}</text></svg>${scenarios.map(x=>`<div class="wmg-bar-row"><div class="wmg-bar-meta"><span><strong>${x.label}</strong> (${x.retrieved} retrieved / ${x.audit} audit)</span><span><strong>${x.pos_per_cell.toFixed(1)}</strong> / period cell</span></div></div>`).join('')}<div class="wmg-note-box"><strong>Red line = ${gate} assessable positives/period cell.</strong> Ordinary single-motif budgets yield ~23–28/cell, so weighted descriptive trajectories and close readings are primary; binary contrasts are limited to two. Regression is conditional stretch only.<br>${mv.h4_funnel.audit_note}</div>`}
 if(waves){const t=mv.corpus_b_waves.targets,base=mv.corpus_b_waves.early_baselines;const bars=base.map((x,i)=>{const y=25+i*60,w=x.neff/10*340;return `<text x="0" y="${y+14}" font-size="12" fill="#cbd5e1">${x.period.slice(0,4)}</text><rect x="62" y="${y}" width="340" height="20" rx="4" fill="#1e293b"/><rect x="62" y="${y}" width="${w.toFixed(1)}" height="20" rx="4" fill="#a78bfa"/><text x="${Math.min(410,68+w).toFixed(1)}" y="${y+14}" font-size="11" fill="#f8fafc">N_eff ${x.neff.toFixed(2)}</text>`}).join('');waves.innerHTML=`<svg class="wmg-method-viz" viewBox="0 0 470 155" role="img" aria-label="Core A all-poem effective author counts against target ${t.neff_min}"><title>Core A early-period diversity baselines</title><desc>${base.map(x=>`${x.period}: effective count ${x.neff}, top author share ${x.top_share}%`).join('; ')}. Vertical line marks target ${t.neff_min}.</desc>${bars}<line x1="${62+340*t.neff_min/10}" y1="15" x2="${62+340*t.neff_min/10}" y2="145" stroke="#f59e0b" stroke-width="2" stroke-dasharray="4 3"/><text x="${62+340*t.neff_min/10+4}" y="12" font-size="10" fill="#fcd34d">Target ${t.neff_min}</text></svg>${base.map(x=>`<div class="wmg-bar-row"><strong>${x.period}</strong><div class="wmg-baseline-meta">${x.poems.toLocaleString()} poems · ${x.authors} authors · Wave 1: ${x.wave1_candidates} candidates · Top share: ${x.top_share}% (${x.top_author})</div></div>`).join('')}<div class="wmg-note-box"><strong>Motif-neutral stopping rule:</strong> Screen ${t.wave1_total} Wave 1 early candidates first; hold ${t.wave2_reserve_total} Wave 2 candidates in reserve. Stop when combined Core A + admitted Corpus B all-poem diversity reaches <em>N</em><sub>eff</sub> ≥ ${t.neff_min}, largest share ≤ ${t.max_share_pct}%, and ≥ ${t.min_non_uk_ie_authors} additional non-British/Irish authors per early period, or at the ~${t.combined_ceiling}-volume upper ceiling.</div>`}}

 function init(){if(initialized)return;const d=JSON.parse($('wmg-data').textContent);if(d.schema!=='wmg-aggregates-birds-v4')throw Error('Unsupported motif data schema');
 const svgNS='http://www.w3.org/2000/svg';
 // 01: Birds & Birdsong scope, interactive SVG period graph, and table
 let n=card('wmg-overview-families','01 · Birds & Birdsong: corpus scope and period distribution');
 const birdCard=el('div',undefined,'wmg-stat');birdCard.style.borderTop=`3px solid ${colors.birds}`;
 birdCard.append(el('strong',labels.birds),el('span',`${d.candidate_totals.birds.toLocaleString()} lexical candidates · ${d.direct_totals.birds.toLocaleString()} direct · ${d.ambiguous_totals.birds.toLocaleString()} ambiguous-only (27.0% of Core A)`),el('p','Voice, freedom, inspiration, silence','wmg-small'));
 n.append(birdCard);
 const graph=el('div');graph.id='wmg-family-graph';n.append(graph);
 const periodRows=periods.map(p=>d.periods.find(x=>x.family==='birds'&&x.period===p));
 const status=el('p','Select or hover a period bar to inspect its direct, ambiguous-only, and candidate-rate totals for Birds & Birdsong.','wmg-stat');
 status.setAttribute('role','status');status.setAttribute('aria-live','polite');n.append(status);
 let activePeriod=null;
 function drawOverviewGraph(){
  const w=Math.max(360,graph.clientWidth||820),compact=w<560,h=compact?260:300;
  const padL=compact?46:58,padR=compact?46:58,padT=34,padB=44,plotW=w-padL-padR,plotH=h-padT-padB;
  const maxCand=1100,maxRate=0.50;
  graph.replaceChildren();
  const svg=document.createElementNS(svgNS,'svg');
  svg.setAttribute('viewBox',`0 0 ${w} ${h}`);svg.setAttribute('width','100%');svg.setAttribute('role','img');
  svg.setAttribute('aria-label','Stacked bar and candidate-rate chart of Birds & Birdsong lexical candidates across four operational periods');
  // Legend
  const legendItems=[['Direct candidates',colors.direct],['Ambiguous-only',colors.ambiguous],['Candidate rate (%)',colors.rate]];
  legendItems.forEach(([txt,col],i)=>{
   const lx=padL+i*(compact?105:160),ly=14;
   const sw=document.createElementNS(svgNS,'rect');sw.setAttribute('x',lx);sw.setAttribute('y',ly-9);sw.setAttribute('width','10');sw.setAttribute('height','10');sw.setAttribute('rx','2');sw.setAttribute('fill',col);svg.append(sw);
   const lt=document.createElementNS(svgNS,'text');lt.setAttribute('x',lx+14);lt.setAttribute('y',ly);lt.setAttribute('fill','#CBD5E1');lt.setAttribute('font-size',compact?'10':'11');lt.textContent=txt;svg.append(lt);
  });
  // Horizontal gridlines (counts on left, rate on right)
  [0,250,500,750,1000].forEach(val=>{
   const y=padT+plotH-(val/maxCand)*plotH;
   const gl=document.createElementNS(svgNS,'line');gl.setAttribute('x1',padL);gl.setAttribute('x2',w-padR);gl.setAttribute('y1',y);gl.setAttribute('y2',y);gl.setAttribute('stroke','#1E293B');gl.setAttribute('stroke-width','1');svg.append(gl);
   const lb=document.createElementNS(svgNS,'text');lb.setAttribute('x',padL-8);lb.setAttribute('y',y+4);lb.setAttribute('text-anchor','end');lb.setAttribute('fill','#94A3B8');lb.setAttribute('font-size','10');lb.textContent=val.toLocaleString();svg.append(lb);
  });
  [0,0.125,0.25,0.375,0.50].forEach(rv=>{
   const y=padT+plotH-(rv/maxRate)*plotH;
   const rb=document.createElementNS(svgNS,'text');rb.setAttribute('x',w-padR+8);rb.setAttribute('y',y+4);rb.setAttribute('text-anchor','start');rb.setAttribute('fill','#FBBF24');rb.setAttribute('font-size','10');rb.textContent=Math.round(rv*100)+'%';svg.append(rb);
  });
  const slotW=plotW/periodRows.length,barW=Math.min(compact?46:84,slotW*0.56);
  const ratePts=[];
  periodRows.forEach((r,i)=>{
   const cx=padL+slotW*(i+0.5),bx=cx-barW/2;
   const dir=num(r.direct_candidates),amb=num(r.ambiguous_only_candidates),tot=num(r.candidates),rate=num(r.candidate_rate);
   const hDir=(dir/maxCand)*plotH,hAmb=(amb/maxCand)*plotH,yDir=padT+plotH-hDir,yAmb=yDir-hAmb;
   const isDim=activePeriod&&activePeriod!==r.period;
   const g=document.createElementNS(svgNS,'g');g.style.cursor='pointer';g.style.opacity=isDim?'0.35':'1';g.setAttribute('tabindex','0');g.setAttribute('role','button');
   g.setAttribute('aria-label',`${r.period}: ${tot.toLocaleString()} Birds & Birdsong candidates (${dir.toLocaleString()} direct, ${amb.toLocaleString()} ambiguous-only, ${pct(rate)} of ${num(r.poems).toLocaleString()} poems)`);
   const r1=document.createElementNS(svgNS,'rect');r1.setAttribute('x',bx);r1.setAttribute('y',yDir);r1.setAttribute('width',barW);r1.setAttribute('height',hDir);r1.setAttribute('fill',colors.direct);r1.setAttribute('rx','3');
   const r2=document.createElementNS(svgNS,'rect');r2.setAttribute('x',bx);r2.setAttribute('y',yAmb);r2.setAttribute('width',barW);r2.setAttribute('height',hAmb);r2.setAttribute('fill',colors.ambiguous);r2.setAttribute('rx','3');
   const tl=document.createElementNS(svgNS,'text');tl.setAttribute('x',cx);tl.setAttribute('y',yAmb-6);tl.setAttribute('text-anchor','middle');tl.setAttribute('fill','#F8FAFC');tl.setAttribute('font-size','11');tl.setAttribute('font-weight','650');tl.textContent=tot.toLocaleString();
   const xl=document.createElementNS(svgNS,'text');xl.setAttribute('x',cx);xl.setAttribute('y',padT+plotH+18);xl.setAttribute('text-anchor','middle');xl.setAttribute('fill','#CBD5E1');xl.setAttribute('font-size',compact?'10':'11');xl.textContent=r.period;
   g.append(r1,r2,tl,xl);
   const announce=()=>{status.textContent=`${r.period} · Birds & Birdsong: ${tot.toLocaleString()} candidates (${dir.toLocaleString()} direct + ${amb.toLocaleString()} ambiguous-only) out of ${num(r.poems).toLocaleString()} working poems (${pct(rate)}).`};
   g.addEventListener('mouseenter',()=>{activePeriod=r.period;announce();drawOverviewGraph()});
   g.addEventListener('mouseleave',()=>{activePeriod=null;drawOverviewGraph()});
   g.addEventListener('click',()=>{activePeriod=activePeriod===r.period?null:r.period;announce();drawOverviewGraph()});
   g.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();activePeriod=activePeriod===r.period?null:r.period;announce();drawOverviewGraph()}});
   svg.append(g);
   ratePts.push([cx,padT+plotH-(rate/maxRate)*plotH,rate]);
  });
  // Rate line overlay
  const path=document.createElementNS(svgNS,'path');
  path.setAttribute('d',ratePts.map((pt,i)=>`${i?'L':'M'} ${pt[0].toFixed(1)} ${pt[1].toFixed(1)}`).join(' '));
  path.setAttribute('fill','none');path.setAttribute('stroke',colors.rate);path.setAttribute('stroke-width','2.5');svg.append(path);
  ratePts.forEach(([x,y,rv])=>{
   const dot=document.createElementNS(svgNS,'circle');dot.setAttribute('cx',x);dot.setAttribute('cy',y);dot.setAttribute('r','4.5');dot.setAttribute('fill','#07111F');dot.setAttribute('stroke',colors.rate);dot.setAttribute('stroke-width','2.5');svg.append(dot);
   const rt=document.createElementNS(svgNS,'text');rt.setAttribute('x',x);rt.setAttribute('y',y-9);rt.setAttribute('text-anchor','middle');rt.setAttribute('fill','#FCD34D');rt.setAttribute('font-size','10');rt.setAttribute('font-weight','700');rt.textContent=pct(rv);svg.append(rt);
  });
  graph.append(svg);
 }
 drawOverviewGraph();
 if('ResizeObserver'in window){new ResizeObserver(drawOverviewGraph).observe(graph)}else{window.addEventListener('resize',drawOverviewGraph)}
 table(n,['Operational period','Working poems','Avian candidates','Direct','Ambiguous-only','Candidate rate'],periodRows.map(r=>[r.period,num(r.poems).toLocaleString(),num(r.candidates).toLocaleString(),num(r.direct_candidates).toLocaleString(),num(r.ambiguous_only_candidates).toLocaleString(),pct(num(r.candidate_rate))]));
 cap(n,'Counts are lexical candidates for Birds & Birdsong in the working corpus (Core A), not contextually confirmed motifs or historical prevalence. Source: family_period_summary.csv.');

 // 08: relationship framework
 n=card('wmg-framework','08 · Motif, theme and symbolic function');
 const flow=el('div',undefined,'wmg-flow');
 [['Textual image','Bird or birdsong — a motif may be incidental or unresolved.'],['Possible themes','Freedom · poetry · grief · nature'],['Possible functions','Inspiration · transcendence · estrangement']].forEach((x,i)=>{if(i)flow.append(el('span','→','wmg-arrow'));const b=el('div');b.append(el('strong',x[0]),el('p',x[1],'wmg-small'));flow.append(b)});
 n.append(flow);
 cap(n,'Illustrative edges only. Themes are assessed independently; a poem may support several functions, none, or uncertainty. A motif–theme link requires contextual evidence.');

 // 02: lexical/model overlap
 n=card('wmg-overlap','02 · The hidden-motif problem');let ctrl=el('div',undefined,'wmg-controls');const mode=select(ctrl,'Labels',[['percent','Counts and percentages'],['count','Counts only']],drawOverlap);n.append(ctrl);const ob=el('div');n.append(ob);
 function drawOverlap(){ob.replaceChildren();const rows=d.overlap.filter(r=>r.family==='birds');ob.append(el('h5',labels.birds));rows.forEach(r=>bar(ob,methods[r.method]||r.method,num(r.intersection),num(r.lexical_candidates),colors.birds,mode.value));table(ob,['Mapped model representation','Lexical candidates','Selected by model','Intersection','Lexical-only','Model-only','Jaccard'],rows.map(r=>[methods[r.method]||r.method,num(r.lexical_candidates).toLocaleString(),num(r.model_selected).toLocaleString(),num(r.intersection).toLocaleString(),num(r.lexical_only).toLocaleString(),num(r.model_only).toLocaleString(),pct(num(r.jaccard))]))}
 drawOverlap();cap(n,'Overlap with independent lexical retrieval is not recall. Candidate ambiguity and unequal model selection sizes limit interpretation. Threshold 0.65 is exploratory. Source: model_overlap_summary.csv. Equal budgets: infographic 07.');

 // 03: recurrence
 n=card('wmg-recurrence','03 · Localized versus recurring avian motifs');
 const allBird=d.localization.find(r=>r.family==='birds'&&r.subset==='all'),directBird=d.localization.find(r=>r.family==='birds'&&r.subset==='direct_positive_multisegment');
 if(allBird){bar(n,labels.birds+' · hit-bearing segments in ≥2',num(allBird.raw_distinct_segment_recurrence_n),num(allBird.candidate_n),colors.birds);n.append(el('p',`One hit-bearing segment: ${num(allBird.candidate_n)-num(allBird.raw_distinct_segment_recurrence_n)} candidates · median coverage ${pct(num(allBird.candidate_median_coverage))}`,'wmg-small'))}
 table(n,['Direct-positive multi-segment subset','Eligible direct candidates','Direct hits in ≥2 segments'],[[labels.birds,num(directBird?.candidate_n)?.toLocaleString()||'—',`${num(directBird?.direct_only_recurrence_n)?.toLocaleString()||'—'} (${pct(num(directBird?.direct_only_recurrence_rate))})`]]);
 const ls=el('details');ls.append(el('summary','Sensitivity by retrieval and segment subset'));table(ls,['Subset','Candidates','Recurrence rate','Median coverage','Rate without leading author'],d.localization_sensitivity.filter(r=>r.family==='birds').map(r=>[r.sensitivity,num(r.candidate_n).toLocaleString(),pct(num(r.recurrence_rate)),pct(num(r.median_coverage)),pct(num(r.recurrence_rate_without_leader))]));n.append(ls);
 cap(n,'Recurrence across non-overlapping exact-offset analysis blocks is not literary significance. Direct-positive and direct-only subsets use distinct definitions. Source: localization_summary.csv; localization_sensitivity.csv.');

 // 06: pooling demonstration
 n=card('wmg-pooling','06 · Why dominant-topic models may miss localized imagery');n.append(el('p','Conceptual illustration: eight equal-length segments with one local avian peak; affinity values are not probabilities.'));let controls=el('div',undefined,'wmg-controls');const range=(id,label,min,max,val,step)=>{const l=el('label');l.append(el('span',label));const i=el('input');i.type='range';i.min=min;i.max=max;i.step=step;i.value=val;i.id=id;l.append(i);controls.append(l);return i};const peak=range('wmg-peak','Local peak',.30,1,.90,.01),threshold=range('wmg-threshold','Exploratory threshold',.20,.95,.65,.01);n.append(controls);const poolbody=el('div');n.append(poolbody);function drawPool(){poolbody.replaceChildren();const vals=[.23,.18,.21,num(peak.value),.16,.19,.24,.15],mean=vals.reduce((a,b)=>a+b,0)/vals.length;vals.forEach((v,i)=>bar(poolbody,`Segment ${i+1} · ${v.toFixed(2)}`,v,1,i===3?colors.birds:'#64748B','score'));const t=num(threshold.value);poolbody.append(el('p',`Segment mean ${mean.toFixed(3)} · maximum ${Math.max(...vals).toFixed(2)} · threshold ${t.toFixed(2)} · mean ${mean>=t?'reaches':'below'} threshold · maximum ${Math.max(...vals)>=t?'reaches':'below'} threshold`,'wmg-stat'))};peak.addEventListener('input',drawPool);threshold.addEventListener('input',drawPool);drawPool();cap(n,'Illustrative experiment only. Whole-poem embeddings are another representation; none of these values are real poem scores.');

 // 07: matched budget
 n=card('wmg-budget','07 · Matched-budget retrieval comparison');let bc=el('div',undefined,'wmg-controls');const budget=select(bc,'Selection budget',[['fixed_100','K = 100'],['fixed_250','K = 250'],['fixed_500','K = 500'],['weighted_065_size','Weighted-mean threshold size (K = 91)']],drawBudget);const metric=select(bc,'Measure',[['lexical_intersection','Lexical intersection count'],['fraction_lexical_candidates_selected','Share of lexical candidates selected'],['selected_lexical_fraction','Share of selected poems also lexical candidates']],drawBudget);n.append(bc);const bb=el('div');n.append(bb);
 function drawBudget(){bb.replaceChildren();bb.append(el('h5',labels.birds));const rows=d.budgets.filter(r=>r.family==='birds'&&r.budget_type===budget.value);rows.forEach(r=>{let v=num(r[metric.value]),total=metric.value==='lexical_intersection'?num(r.selected):1;bar(bb,names[r.method]||r.method,v,total,colors.birds,metric.value==='lexical_intersection'?'count':'fraction')});table(bb,['Method','K selected','Lexical intersection','Candidate share selected','Selected set lexical share'],rows.map(r=>[names[r.method]||r.method,num(r.selected).toLocaleString(),num(r.lexical_intersection).toLocaleString(),pct(num(r.fraction_lexical_candidates_selected)),pct(num(r.selected_lexical_fraction))]))}
 drawBudget();cap(n,'At equal budgets the Birds & Birdsong maximum-vs-weighted-mean lexical intersection differs by 47 at K=250 (239 vs. 192) and 125 at K=500 (468 vs. 343). This is consistent with localization, not proof of accuracy or causation. The selected-lexical share is not precision. Stable poem-ID tie-breaks were used in source; IDs are excluded here.');

 // 04: historical candidate rates + decade SVG sparkline & table
 n=card('wmg-trajectories','04 · Candidate trajectories across four operational periods');let tc=el('div',undefined,'wmg-controls');const tmetric=select(tc,'Display',[['candidate_rate','Candidate rate per period corpus'],['candidates','Candidate count'],['direct_candidates','Direct-candidate count']],drawTrend);n.append(tc);const tb=el('div');n.append(tb);
 function drawTrend(){tb.replaceChildren();periods.forEach(p=>{const r=d.periods.find(x=>x.family==='birds'&&x.period===p),m=tmetric.value,val=num(r?.[m]),den=m==='candidate_rate'?1:num(r?.poems);bar(tb,`${p} · ${labels.birds}`,val,den,colors.birds,m==='candidate_rate'?'rate':'count')});table(tb,['Period','Corpus records','Candidates','Direct candidates','Candidate rate'],periods.map(p=>{const r=d.periods.find(x=>x.family==='birds'&&x.period===p);return[p,num(r.poems).toLocaleString(),num(r.candidates).toLocaleString(),num(r.direct_candidates).toLocaleString(),pct(num(r.candidate_rate))]}))}
 drawTrend();cap(n,'H4 is prospective: weighted descriptive trajectories and contextually grounded close readings are the primary historical deliverable. Confirmed positives from the initial missed-by-all audit enter population estimates through initial-stage sampling weights. These operational candidate rates do not establish historical prevalence or changing meaning.');
 const dc=el('details');dc.append(el('summary','Explore Birds & Birdsong decade counts (1790s and 1920s are partial endpoint decades)'));
 const birdDecades=d.decades.filter(r=>r.family==='birds');
 const decSvgWrap=el('div');decSvgWrap.style.margin='10px 0';
 {
  const w=560,h=150,padL=36,padR=16,padT=16,padB=28,pw=w-padL-padR,ph=h-padT-padB;
  const maxR=0.55,svg=document.createElementNS(svgNS,'svg');
  svg.setAttribute('viewBox',`0 0 ${w} ${h}`);svg.setAttribute('width','100%');svg.setAttribute('role','img');
  svg.setAttribute('aria-label','Decadal Birds & Birdsong candidate rate from 1790s to 1920s');
  const pts=birdDecades.map((r,i)=>{const rate=num(r.poems)>0?num(r.candidates)/num(r.poems):0;return[padL+(i/(birdDecades.length-1))*pw,padT+ph-(Math.min(maxR,rate)/maxR)*ph,r.decade+'s',rate]});
  [0,0.25,0.50].forEach(v=>{const y=padT+ph-(v/maxR)*ph,gl=document.createElementNS(svgNS,'line');gl.setAttribute('x1',padL);gl.setAttribute('x2',w-padR);gl.setAttribute('y1',y);gl.setAttribute('y2',y);gl.setAttribute('stroke','#1E293B');svg.append(gl);const lb=document.createElementNS(svgNS,'text');lb.setAttribute('x',padL-5);lb.setAttribute('y',y+3);lb.setAttribute('text-anchor','end');lb.setAttribute('fill','#94A3B8');lb.setAttribute('font-size','9');lb.textContent=Math.round(v*100)+'%';svg.append(lb)});
  const pth=document.createElementNS(svgNS,'path');pth.setAttribute('d',pts.map((pt,i)=>`${i?'L':'M'} ${pt[0].toFixed(1)} ${pt[1].toFixed(1)}`).join(' '));pth.setAttribute('fill','none');pth.setAttribute('stroke',colors.birds);pth.setAttribute('stroke-width','2.2');svg.append(pth);
  pts.forEach(([x,y,dec,rate],i)=>{const c=document.createElementNS(svgNS,'circle');c.setAttribute('cx',x);c.setAttribute('cy',y);c.setAttribute('r','3.2');c.setAttribute('fill',colors.birds);const tt=document.createElementNS(svgNS,'title');tt.textContent=`${dec}: ${pct(rate)}`;c.append(tt);svg.append(c);if(i%2===0||i===pts.length-1){const xl=document.createElementNS(svgNS,'text');xl.setAttribute('x',x);xl.setAttribute('y',h-8);xl.setAttribute('text-anchor','middle');xl.setAttribute('fill','#94A3B8');xl.setAttribute('font-size','9');xl.textContent=dec;svg.append(xl)}});
  decSvgWrap.append(svg);
 }
 dc.append(decSvgWrap);
 const ddec=el('div');dc.append(ddec);n.append(dc);
 table(ddec,['Decade','Corpus records','Candidates','Direct candidates','Rate'],birdDecades.map(r=>[r.decade+'s',num(r.poems).toLocaleString(),num(r.candidates).toLocaleString(),num(r.direct_candidates).toLocaleString(),pct(num(r.poems)>0?num(r.candidates)/num(r.poems):null)]));

 // 05: author controls
 n=card('wmg-authors','05 · Author dominance and historical robustness');let ac=el('div',undefined,'wmg-controls');const amode=select(ac,'Estimand',[['candidate_rate','Poem-weighted rate'],['author_balanced_candidate_rate','Mean within-author-label rate'],['candidate_rate_without_leader','Rate excluding the leading candidate author']],drawAuthors);n.append(ac);const ab=el('div');n.append(ab);
 function drawAuthors(){ab.replaceChildren();const f='birds',m=amode.value;periods.forEach(p=>{const r=d.author_sensitivity.find(x=>x.family===f&&x.period===p);bar(ab,`${p}${m==='candidate_rate_without_leader'&&r?.leading_author?' · excludes '+r.leading_author:''}`,num(r?.[m]),1,colors.birds,'rate')});const rows=d.author_sensitivity.filter(r=>r.family===f).map(r=>[r.period,r.leading_author,`${num(r.leading_author_n).toLocaleString()} / ${num(r.candidates).toLocaleString()} (${pct(num(r.leading_author_share))})`,num(r.effective_authors).toFixed(1)]);table(ab,['Period','Leading candidate author','Share of avian candidates','Effective authors (1/HHI)'],rows)}
 drawAuthors();cap(n,'These are alternative descriptive summaries, not increasingly correct population estimates. Excluding a leader can increase rates. Shares concern avian motif candidates, not all poems. Source: family_author_sensitivity.csv.');

 // 12: historical function outcome placeholder
 n=card('wmg-functions-history','12 · Historical transformation of symbolic functions');n.append(el('div','Awaiting researcher-supported, historically eligible observations. No measured function-by-period values are available.','wmg-caveat'));n.append(el('p','Future comparison: Birds & Birdsong × supported symbolic function × operational period, with eligible denominators, uncertainty and suppressed low-support cells. Allow multiple functions per poem; separate assessed-no-function from unresolved and not assessed.'));table(n,['Motif','Functions to investigate (not period-assigned)'],[['Birds & Birdsong','Poetic voice · silence · estrangement']]);cap(n,'Do not infer historical change from model proposals, lexical trends or topic affinities. Continuity and counterexamples belong in the future analysis.');

 // 09: avian feasibility panel
 const uBird=d.uniform.find(r=>r.family==='birds'),aBird=d.adaptive.find(r=>r.family==='birds');
 n=card('wmg-panel','09 · Harmonized 40-case avian feasibility study');n.append(el('p','Birds & Birdsong × 4 operational periods × 10 cases = 40 poem cases. Each period cell allocated four direct-lexical, two ambiguous-only, two model-only and two neither-method cases. “Neither” is a retrieval stratum, not a true-negative class.'));const mat=el('div',undefined,'wmg-grid-matrix');['Motif / period','1798–1839','1840–1869','1870–1899','1900–1929'].forEach(x=>mat.append(el('div',x,'wmg-cell')));mat.append(el('div',labels.birds,'wmg-cell'));periods.forEach(()=>mat.append(el('div','10 cases','wmg-cell')));n.append(mat);const strata=el('p');strata.className='wmg-small';strata.textContent='Each period cell: 4 direct-lexical · 2 ambiguous-only · 2 model-only · 2 neither-method cases.';n.append(strata);
 stack(n,labels.birds,[['Present',uBird.present,'#10B981'],['Absent',uBird.absent,'#64748B'],['Unresolved',uBird.unresolved,'#C5C7CC']],uBird.selected);
 table(n,['Motif','Usable (present + absent)','Function proposals','Cases with ≥1 proposal'],[[labels.birds,`${uBird.usable}/${uBird.selected} (${pct(uBird.usable/uBird.selected)})`,uBird.function_proposals,uBird.cases_with_proposal]]);
 n.append(el('p',`Summary: ${uBird.fully_admitted} fully admitted · ${uBird.partially_admitted} partially admitted · ${uBird.unresolved} unresolved presence. Of ${uBird.present} admitted positives, ${uBird.complete_function_assessments} function assessments were complete; ${uBird.none_complete} completed with no supported function.`,'wmg-small'));
 const ad=el('details');ad.append(el('summary','Supplementary targeted reassessment — same sample, second processing layer'));ad.append(el('p',`Adaptive layer for Birds & Birdsong: ${aBird.present} Present, ${aBird.absent} Absent, ${aBird.unresolved} unresolved; ${aBird.usable} usable; ${aBird.function_proposals} function proposals across ${aBird.cases_with_proposal} cases. This is not an independent second experiment.`));n.append(ad);
 cap(n,'Technical usability is neither independently validated literary accuracy nor population prevalence. The 16-case masked avian literary review is prepared; no assessments or agreement statistics are available. Source: case_dispositions.csv.');

 // 10: avian symbolic-function diagnostic
 n=card('wmg-avian-diagnostic','10 · Avian symbolic-function diagnostic');
 bar(n,labels.birds+' · cases with ≥1 retained proposal',uBird.cases_with_proposal,uBird.present,colors.birds);
 bar(n,labels.birds+' · complete, no supported function',uBird.none_complete,uBird.present,'#64748B');
 bar(n,labels.birds+' · unresolved / not assessed without proposal',uBird.no_proposal_unresolved,uBird.present,'#C5C7CC');
 table(n,['Motif','Admitted positives','≥1 proposal','Complete; no supported function','Unresolved / not assessed without proposal'],[[labels.birds,uBird.present,`${uBird.cases_with_proposal} (${pct(uBird.cases_with_proposal/uBird.present)})`,uBird.none_complete,uBird.no_proposal_unresolved]]);
 cap(n,'Numerator counts cases, not proposals. Absence of a retained proposal is not equivalent to no symbolic function. No literary conclusion follows from these rates. Source: uniform case dispositions.');

 // 11: motif-theme bipartite schematic network (Birds & Birdsong only)
 n=card('wmg-explorer','11 · Motif–theme relationship explorer');n.append(el('p','Conceptual bipartite network for Birds & Birdsong. Dashed links are hypothetical examples with equal visual weight; no measured association is implied.'));
 const themeNames=['Nature','Grief','Poetic voice','Freedom'];
 const themeColor='#64748B';const network=el('div');network.id='wmg-theme-network';n.append(network);
 function drawNetwork(){const w=Math.max(320,network.clientWidth||900),compact=w<520,h=compact?310:250,x1=w*.22,x2=w*.78,themeYs=themeNames.map((_,i)=>compact?45+i*72:40+i*56),motifY=h/2;network.replaceChildren();const svg=document.createElementNS(svgNS,'svg');svg.setAttribute('viewBox',`0 0 ${w} ${h}`);svg.setAttribute('width','100%');svg.setAttribute('role','img');svg.setAttribute('aria-label','Schematic bipartite network connecting Birds & Birdsong to hypothetical thematic contexts; dashed links are not measured');
 themeNames.forEach((theme,ti)=>{const path=document.createElementNS(svgNS,'path'),startX=x1+(compact?57:92),endX=x2-(compact?74:105),ty=themeYs[ti];path.setAttribute('d',`M ${startX} ${motifY} C ${(startX+endX)/2} ${motifY}, ${(startX+endX)/2} ${ty}, ${endX} ${ty}`);path.setAttribute('fill','none');path.setAttribute('stroke',colors.birds);path.setAttribute('stroke-width','2');path.setAttribute('stroke-dasharray','6 5');path.setAttribute('opacity','.75');svg.append(path)});
 const mbox=document.createElementNS(svgNS,'rect'),mbw=compact?114:184,mbh=compact?46:54;mbox.setAttribute('x',x1-mbw/2);mbox.setAttribute('y',motifY-mbh/2);mbox.setAttribute('width',mbw);mbox.setAttribute('height',mbh);mbox.setAttribute('rx','10');mbox.setAttribute('fill','#131E33');mbox.setAttribute('stroke',colors.birds);mbox.setAttribute('stroke-width','2');svg.append(mbox);
 const mt=document.createElementNS(svgNS,'text');mt.setAttribute('x',x1);mt.setAttribute('y',motifY+4);mt.setAttribute('text-anchor','middle');mt.setAttribute('fill','#F8FAFC');mt.setAttribute('font-size',compact?'10':'13');mt.setAttribute('font-weight','650');mt.textContent=labels.birds;svg.append(mt);
 themeNames.forEach((theme,i)=>{const box=document.createElementNS(svgNS,'rect'),bw=compact?146:210,bh=34,y=themeYs[i]-bh/2;box.setAttribute('x',x2-bw/2);box.setAttribute('y',y);box.setAttribute('width',bw);box.setAttribute('height',bh);box.setAttribute('rx','8');box.setAttribute('fill','#0E1626');box.setAttribute('stroke',themeColor);box.setAttribute('stroke-width','1');svg.append(box);const t=document.createElementNS(svgNS,'text');t.setAttribute('x',x2);t.setAttribute('y',themeYs[i]+4);t.setAttribute('text-anchor','middle');t.setAttribute('fill','#E2E8F0');t.setAttribute('font-size',compact?'10':'12');t.textContent=theme;svg.append(t)});network.append(svg);
 table(network,['Motif','Illustrative possible themes'],[[labels.birds,themeNames.join(' · ')]])}
 drawNetwork();if('ResizeObserver'in window){new ResizeObserver(drawNetwork).observe(network)}else{window.addEventListener('resize',drawNetwork)}
 cap(n,'Theme labels are conceptual examples. Topic-model co-selection alone does not establish a literary relationship. Future controls for period, topic model and association measure require matched denominators; D-ETM probabilities and centroid cosine affinities are distinct.');

 // 13: empty, non-data-bearing close-reading interface
 n=card('wmg-close-reading','13 · Close-reading and evidence explorer');n.append(el('p','Research-phase interface mock-up · no case-level data loaded.'));const mock=el('div',undefined,'wmg-grid');const textpane=el('div',undefined,'wmg-stat');textpane.append(el('strong','Verified poem text'),el('p','Source-verified poem text and passage highlighting will appear after a public-safe source mapping is approved.','wmg-small'));const annot=el('div',undefined,'wmg-stat');annot.append(el('strong','Interpretive record'),el('p','Motif · expression · extent · significance · acoustic status · theme · function · rationale · alternative reading · source/version/date status','wmg-small'));annot.append(el('p','Model proposal and researcher-supported reading will be labeled separately.','wmg-small'));mock.append(textpane,annot);n.append(mock);n.append(el('p','No masked panel examples, poem–case joins, private review forms, or individual judgments are published here.'));cap(n,'The initial view is intentionally non-data-bearing. Real passages require exact source/version verification and independent literary support.');

 // 14: revised research phases and evidence status
 n=card('wmg-phases','14 · Research phases and evidence status');n.append(el('p','The research plan frames R1–R2 as bounded preparatory stages and R3–R6 as the literary-historical investigation of Birds & Birdsong. Weeks and hours are indicative planning allocations, not a schedule or completed work.'));
 const ext=d.extension_design,plan=d.revised_plan,timeline=el('div',undefined,'wmg-timeline');
 renderMethodologySuite(d);
 const phaseRows=[
  {id:'Pre-research',weeks:'Completed',hours:'Complete',status:'Complete',title:'Computational pre-research',summary:'Corpus A, avian lexical retrieval (3,273 candidates), topic-model comparisons, 40-case avian feasibility and deterministic evidence verification provide the frozen foundation.',detail:'The uniform 40-case avian analysis retained 33 usable presence judgments and 16 function proposals. Supplementary repairs remain a separate processing layer. The masked literary review is not part of completed pre-research.'},
  {id:'R1',weeks:'Weeks 1–4 · indicative',hours:'20–30 h',status:`Pending · ${d.reader_review.first_assessments_received}/${d.reader_review.cases} first reviews`,title:'Literary review and cross-model comparison',summary:'Primary masked assessment of 16 Birds & Birdsong cases (one per period × retrieval-stratum cell), 8 independent second-reader overlap, delayed primary reassessment, 48 new model assessments and formal-control checks. Gate for independently validated literary assessment.',detail:'The primary researcher assesses all 16 avian cases and repeats them in a new order at least 14 days after the actual first-round lock. A second reader assesses 8 independently (two per period cell, with retrieval strata balanced); judgments lock before discussion. Reader access is required for inter-rater claims. Qwen2.5 14B is the existing uniform baseline; Gemma 3 12B, Phi-4 14B and Mistral NeMo 12B are planned on the same 16 avian cases (48 new assessments). Human review is title-inclusive; model inputs are title-blind, so that agreement is not identical-input performance. Check two formal controls against locked judgments: strophic architecture/mean line length, and refrain/line parallelism (exact repetition plus approximate character-bigram cosine similarity; 0.30 is a development threshold). The presence-usability scaling gate is 75% (≥12/16); unsupported judgments are not promoted to meet it.'},
  {id:'R2',weeks:'Weeks 2–8 · overlaps R1',hours:'50–75 h',status:`Pending admission · ${ext.admitted_volumes}/${ext.candidate_total} admitted`,title:'Purposive corpus extension and provenance',summary:`Diversity-gated extension: ${ext.priority_waves.wave_1_early.total} Wave 1 early candidates (1798–1869) screened first; ${ext.priority_waves.wave_2_reserve.total} Wave 2 reserve candidates (1870–1929) consulted only for documented gaps; ~${ext.volume_ceiling} combined volumes as an upper ceiling.`,detail:`Wave 1 includes ${ext.priority_waves.wave_1_early['1798_1839']} candidates (1798–1839) and ${ext.priority_waves.wave_1_early['1840_1869']} (1840–1869). Consult Wave 2 only for documented diversity gaps. The stopping gate uses all-poem inverse Simpson concentration (N_eff ≥ ${ext.diversity_targets_early_periods.min_all_poem_neff}, largest author share ≤ 30%) on combined Core A + admitted Corpus B; it preserves motif neutrality. Include at least ${ext.diversity_targets_early_periods.min_additional_non_british_irish_authors_per_period} additional non-British/Irish authors per early period. The ~${ext.volume_ceiling} combined-volume figure is an upper ceiling, not a quota. Preserve source/version lineage, original-English eligibility, poem-level dates, lineation and deduplication; book selection is not a probability sample.`},
  {id:'R3',weeks:'Weeks 8–12 · indicative',hours:'25–40 h',status:'Planned · gated on R1/R2',title:'Textual distribution and model comparison',summary:'Use shared reference annotations and missed-by-all controls to report H1, H2 and H5 for Birds & Birdsong: recurrence, detectability, omission, matched-budget retrieval, coverage and measured review effort.',detail:`Initial ${plan.missed_by_all_audit.initial_total} missed-by-all controls for Birds & Birdsong (staged expansion up to ${plan.missed_by_all_audit.conditional_max_total} if triggered). The initial held-out R3 reference check evaluates agreement and evidence validity before large-scale assisted interpretation. Confirmed initial-stage missed-by-all positives enter population estimates via initial-stage sampling weights.`},
  {id:'R4',weeks:'Weeks 10–15 · overlaps R3/R5',hours:'45–70 h',status:'Planned · shared annotation table',title:'Themes and symbolic functions',summary:`${plan.annotation_budget.working_target_total} total avian pairs (${plan.annotation_budget.working_retrieved_pairs} retrieved; ${plan.missed_by_all_audit.initial_total} initial audit); ${plan.annotation_budget.conditional_ceiling_total} conditional ceiling. Complete contextual assessment and close-reading dossiers for Birds & Birdsong.`,detail:'Themes are assessed independently of motif scores. Researchers determine supported functions from verified passages and full-poem context. R3 and R4 use one annotation table, not separate annotation campaigns. Establish support and assessability before specifying historical contrasts.'},
  {id:'R5',weeks:'Weeks 14–18 · indicative',hours:'20–30 h',status:'Planned · date and support gates',title:'Historical analysis',summary:'Four-period weighted descriptive trajectories for Birds & Birdsong + up to two prespecified binary contrasts + close readings (regression as conditional stretch only).',detail:'Weighted descriptive trajectories and contextually grounded close readings are the primary historical deliverable. At most two prespecified binary contrasts use Holm adjustment. Period logistic regression is a conditional stretch only if sample and modeling gates are met. Confirmed initial-stage missed-by-all positives enter population estimates using initial-stage sampling weights.'},
  {id:'R6',weeks:'Weeks 17–20 · indicative',hours:'20–25 h',status:'Planned',title:'Literary-historical synthesis',summary:'Integrate quantitative findings, counterexamples and scholarship; write the literary history of Birds & Birdsong and release reproducible supporting materials.',detail:'Retain continuity, coexistence and period-specific trajectories as valid outcomes. Do not assume a directional change or generalize beyond the realized historically eligible corpora.'}
 ];
 phaseRows.forEach((p,i)=>{const x=el('div',undefined,'wmg-phase'+(i===0?' done':'')),meta=el('div',undefined,'wmg-phase-meta');meta.append(el('strong',`${p.id} · ${p.title}`),el('span',p.status,'wmg-status'));x.append(meta,el('p',`${p.weeks} · ${p.hours}`,'wmg-small'),el('p',p.summary));const details=el('details');details.append(el('summary','Activities, deliverable and gate'),el('p',p.detail));x.append(details);timeline.append(x)});n.append(timeline);
 const resource=el('div',`Planning envelope (Birds & Birdsong): approximately ${plan.indicative_weeks} overlapping weeks · ${plan.total_active_hours} active researcher hours. R1 and R2 may proceed concurrently; R3–R4 use the frozen shared sample; R5 depends on dates and assessable support.`,'wmg-caveat');n.append(resource);
 table(n,['Evidence item','Current status'],[
  ['Computational pre-research','Complete; the 40-case avian feasibility panel and source-evidence verification are frozen.'],
  ['Masked development review',`${d.reader_review.status}; ${d.reader_review.first_assessments_received}/${d.reader_review.cases} first assessments received; agreement not measured.`],
  ['Independent second reader',`${plan.second_reader_overlap_cases}-case overlap (${plan.second_reader_hours} hours) is the ${plan.second_reader_gate_label.toLowerCase()}.`],
  ['Paired model comparison','48 new avian assessments across three checkpoints planned; not run.'],
  ['Formal controls','Two feature families specified; R1 check and cross-corpus calculation remain pending.'],
  ['Corpus extension',`${ext.candidate_total} candidates; ${ext.admitted_volumes} admitted. Wave 1 (${ext.priority_waves.wave_1_early.total}) precedes Wave 2 reserve (${ext.priority_waves.wave_2_reserve.total}); ${ext.volume_ceiling} combined volumes is an upper ceiling.`],
  ['Evaluation sample',`${plan.annotation_budget.working_target_total} total pairs (${plan.annotation_budget.working_retrieved_pairs} retrieved); ${plan.missed_by_all_audit.initial_total} initial avian audit; ${plan.annotation_budget.conditional_ceiling_total} conditional ceiling.`],
  ['Historical evidence','Bounded 24-case source audit complete; sampled date/version verification and H4 analysis remain pending.']
 ]);
 cap(n,`Evidence basis: Birds & Birdsong candidate-register aggregates, Corpus B candidate register, and the embedded v3.1.1 literary-review status. Planned hours, weeks, sample sizes and outcomes are not measured results. All ${ext.candidate_total} extension candidates remain pending admission.`);
 initialized=true;
 }
 return {init};
})();
</script>'''


def main() -> None:
    data = build_data()
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    payload = payload.replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e")
    pane = PANE + "\n" + SCRIPT.replace("__WMG_JSON__", payload)
    html = HTML.read_text(encoding="utf-8")

    nav_marker = '        <button class="tab-btn" onclick="switchMainTab(\'books\', this)">'
    if html.count(nav_marker) != 1:
        raise SystemExit("Could not locate the unique main navigation insertion point")
    button = '''        <button class="tab-btn" onclick="switchMainTab('motifs', this)">
          <span aria-hidden="true">🐦</span> Where Motifs Gather <span class="badge">Birds &amp; Birdsong</span>
        </button>
'''
    if "switchMainTab('motifs', this)" not in html:
        html = html.replace(nav_marker, button + nav_marker, 1)

    pane_marker = '    <!-- TAB 7: LLM Scholarly Evaluation -->'
    if html.count(pane_marker) != 1:
        raise SystemExit("Could not locate the main-pane insertion point")
    pane_start = "    <!-- Where Motifs Gather research tab -->"
    if pane_start in html:
        start = html.index(pane_start)
        end = html.index(pane_marker, start)
        html = html[:start] + pane_start + "\n    " + pane + "\n\n" + html[end:]
    else:
        html = html.replace(pane_marker, pane_start + "\n    " + pane + "\n\n" + pane_marker, 1)

    style_start, style_end = "    /* BEGIN WMG STYLES */", "    /* END WMG STYLES */"
    if style_start in html and style_end in html:
        start = html.index(style_start)
        end = html.index(style_end, start) + len(style_end)
        html = html[:start] + style_start + "\n" + STYLE + "\n    " + style_end + html[end:]
    elif "#pane-motifs{overflow-y:auto}" not in html:
        style_marker = "  </style>"
        if style_marker not in html:
            raise SystemExit("Could not locate closing style tag")
        html = html.replace(style_marker, "    /* BEGIN WMG STYLES */\n" + STYLE + "\n    /* END WMG STYLES */\n" + style_marker, 1)

    switch_end = "      if (tabKey === 'books') {\n        applyBooksFiltersAndSort();\n      }\n    }\n"
    if "if (tabKey === 'motifs') window.WMG?.init();" not in html:
        if html.count(switch_end) != 1:
            raise SystemExit("Could not locate unique switchMainTab() end")
        html = html.replace(
            switch_end,
            "      if (tabKey === 'books') {\n        applyBooksFiltersAndSort();\n      }\n      if (tabKey === 'motifs') window.WMG?.init();\n    }\n",
            1,
        )

    HTML.write_text(html, encoding="utf-8")
    print(f"Rebuilt {HTML.relative_to(ROOT)}; embedded public aggregate schema {data['schema']}.")
    print("No Bells & Chimes, Flowers & Gardens, case-level, or candidate-ID fields are serialized.")


if __name__ == "__main__":
    main()
