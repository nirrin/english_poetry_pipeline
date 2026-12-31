/* WP2.4 Avian Reader Workbench — 9-Step Masked Assessment UI (Zero Preselected Defaults, Exact Code-Point Offsets) */
(() => {
  "use strict";

  const STEPS = [
    { id: 1, title: "1. Coverage" },
    { id: 2, title: "2. Presence" },
    { id: 3, title: "3. Occurrences" },
    { id: 4, title: "4. Themes" },
    { id: 5, title: "5. Functions & Centrality" },
    { id: 6, title: "6. Frames F1–F4" },
    { id: 7, title: "7. Voice & Extent" },
    { id: 8, title: "8. Language Candidates" },
    { id: 9, title: "9. Final Review" },
  ];

  const ENUMS = {
    coverage: ["complete", "partial", "uncertain"],
    coverage_reasons: ["truncated_or_garbled", "fragment_missing_context", "obscure_or_unreadable_wording", "did_not_finish", "other"],
    familiarity_r1: ["unfamiliar", "familiar_lines", "known_poem_or_author", "suspected_author_or_period"],
    familiarity_r2: ["unfamiliar", "familiar_lines", "known_poem_or_author", "suspected_author_or_period", "remember_prior_round"],
    presence: ["present", "absent", "uncertain"],
    presence_uncertainty: ["ambiguous_wording", "figurative_vs_literal", "implicit_context_weak", "incomplete_coverage", "title_blind_limitation", "other"],
    origin: ["explicit_body", "implicit_body", "unresolved"],
    subtypes: ["avian_creature", "identifiable_species_group", "avian_vocalization", "flight", "nesting", "plumage_body", "avian_linked_image_phrase", "unresolved"],
    representation: ["literal", "figurative", "mixed", "uncertain", "not_applicable"],
    salience: ["active", "attenuated", "unclear", "not_applicable"],
    voice: ["audible_represented", "recalled_or_mentioned", "imagined", "explicit_silence", "non_vocal", "uncertain", "not_applicable"],
    extent: ["localized", "recurring", "pervasive", "uncertain", "not_applicable"],
    centrality: ["secondary", "significant", "organizing", "uncertain", "not_applicable"],
    theme_state: ["supported", "none_supported", "uncertain"],
    relationship: ["direct", "contextual", "incidental", "none", "uncertain", "not_applicable"],
    disposition: ["supported", "uncertain", "rejected"],
    roles: ["descriptive", "thematic", "symbolic", "formal", "other"],
    alternative_kind: ["none_identified", "literal_descriptive", "incidental_conventional", "specific_competing", "cannot_evaluate"],
    uncertainty_reasons: ["none_identified", "ambiguity", "incomplete_context", "title_blind_limitation", "historical_context_unclear", "competing_readings", "other"],
    frame_disposition: ["supported", "not_supported", "uncertain", "not_applicable"],
    candidate_type: ["possible_linguistic_expression", "possible_traditional_literary_image", "other_contextual_use", "uncertain"],
    confidence: ["low", "moderate", "high", "uncertain"],
  };

  const FRAME_LABELS = {
    F1: "F1 — Poetic voice and metapoetics",
    F2: "F2 — Freedom and confinement",
    F3: "F3 — Mourning, memory and transience",
    F4: "F4 — Avian embodiment, agency and material relations",
  };

  let appState = null;
  let activeCase = null;
  let draft = null;
  let currentStep = 1;
  let accumulatedActiveSec = 0;
  let lastTick = Date.now();

  const el = (id) => document.getElementById(id);

  // Convert JS UTF-16 code-unit index to Python Unicode code-point index
  function utf16ToCodePointIndex(str, utf16Idx) {
    let cp = 0;
    for (let i = 0; i < utf16Idx && i < str.length; ) {
      const code = str.codePointAt(i);
      i += code > 0xffff ? 2 : 1;
      cp += 1;
    }
    return cp;
  }

  function blankDraft() {
    return {
      coverage: "",
      coverage_reasons: [],
      coverage_note: "",
      familiarity: "",
      presence: "",
      presence_uncertainty: [],
      presence_note: "",
      evidence: [],
      occurrences: [],
      representation: "",
      extent: "",
      centrality: "",
      centrality_evidence_ids: [],
      centrality_rationale: "",
      voice: [],
      theme_state: "",
      themes: [],
      functions: [],
      frames: [
        { id: "F1", disposition: "", evidence_ids: [], rationale: "", scope: "whole_poem" },
        { id: "F2", disposition: "", evidence_ids: [], rationale: "", scope: "whole_poem" },
        { id: "F3", disposition: "", evidence_ids: [], rationale: "", scope: "whole_poem" },
        { id: "F4", disposition: "", evidence_ids: [], rationale: "", scope: "whole_poem" },
      ],
      language_candidates: [],
      confidence: null,
      notes: "",
    };
  }

  function mergeDraft(saved) {
    const base = blankDraft();
    if (!saved || typeof saved !== "object") return base;
    return { ...base, ...saved, frames: Array.isArray(saved.frames) && saved.frames.length === 4 ? saved.frames : base.frames };
  }

  async function apiGet(url) {
    const r = await fetch(url, { cache: "no-store" });
    const data = await r.json();
    if (!r.ok) throw new Error(data.error || `HTTP ${r.status}`);
    return data;
  }

  async function apiPost(url, payload) {
    const r = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-WP2-Local": "1" },
      body: JSON.stringify(payload),
    });
    const data = await r.json();
    return { ok: r.ok, status: r.status, data };
  }

  function formatDuration(sec) {
    const m = Math.floor(sec / 60);
    const s = sec % 60;
    return `${m}:${String(s).padStart(2, "0")}`;
  }

  function tickTimer() {
    const now = Date.now();
    if (activeCase && document.visibilityState === "visible") {
      const dtSec = Math.min(5, Math.floor((now - lastTick) / 1000));
      if (dtSec > 0) {
        accumulatedActiveSec += dtSec;
        el("timer-display").textContent = `Active time: ${formatDuration((activeCase.active_seconds || 0) + accumulatedActiveSec)}`;
      }
    }
    lastTick = now;
  }
  setInterval(tickTimer, 1000);

  function showErrors(errors) {
    const box = el("error-summary");
    if (!errors || !errors.length) {
      box.hidden = true;
      box.textContent = "";
      return;
    }
    box.hidden = false;
    box.innerHTML = "";
    const h = document.createElement("strong");
    h.textContent = `Please resolve ${errors.length} validation issue(s) before locking:`;
    const ul = document.createElement("ul");
    for (const msg of errors) {
      const li = document.createElement("li");
      li.textContent = msg;
      ul.appendChild(li);
    }
    box.appendChild(h);
    box.appendChild(ul);
    box.focus();
  }

  function showBanner(msg) {
    const b = el("save-banner");
    b.textContent = msg;
    b.hidden = false;
    setTimeout(() => { b.hidden = true; }, 3500);
  }

  function nextId(prefix, arr) {
    let maxN = 0;
    for (const item of arr) {
      const m = String(item.id || "").match(new RegExp(`^${prefix}(\\d+)$`));
      if (m) maxN = Math.max(maxN, parseInt(m[1], 10));
    }
    return `${prefix}${maxN + 1}`;
  }

  function renderEvidenceTray() {
    const list = el("evidence-list");
    el("ev-count").textContent = String(draft.evidence.length);
    list.innerHTML = "";
    for (const ev of draft.evidence) {
      const li = document.createElement("li");
      li.className = "evidence-item";
      const span = document.createElement("span");
      span.innerHTML = `<strong>${ev.id}</strong> [${ev.start}:${ev.end}]: “${ev.quote.replace(/</g, "&lt;")}”`;
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "btn-danger";
      btn.textContent = "Remove";
      btn.addEventListener("click", () => {
        draft.evidence = draft.evidence.filter((x) => x.id !== ev.id);
        renderEvidenceTray();
        renderCurrentStep();
      });
      li.appendChild(span);
      li.appendChild(btn);
      list.appendChild(li);
    }
  }

  function captureSelectedEvidence() {
    if (!activeCase) return;
    const sel = window.getSelection();
    const poemEl = el("poem-body");
    if (!sel || sel.rangeCount === 0 || sel.isCollapsed) {
      showErrors(["Highlight an exact contiguous passage in the poem body first."]);
      return;
    }
    const range = sel.getRangeAt(0);
    if (!poemEl.contains(range.startContainer) || !poemEl.contains(range.endContainer)) {
      showErrors(["Selection must stay strictly inside the poem body pane."]);
      return;
    }
    const preRange = document.createRange();
    preRange.selectNodeContents(poemEl);
    preRange.setEnd(range.startContainer, range.startOffset);
    const utf16Start = preRange.toString().length;
    const selectedText = range.toString();
    if (!selectedText.trim()) {
      showErrors(["Selected evidence span cannot be empty whitespace."]);
      return;
    }
    const startCp = utf16ToCodePointIndex(activeCase.poem_body, utf16Start);
    const endCp = utf16ToCodePointIndex(activeCase.poem_body, utf16Start + selectedText.length);
    if (draft.evidence.some((e) => e.start === startCp && e.end === endCp)) {
      showBanner("Exact span already anchored; reuse its existing evidence ID.");
      return;
    }
    const id = nextId("E", draft.evidence);
    draft.evidence.push({ id, quote: selectedText, start: startCp, end: endCp });
    showErrors([]);
    renderEvidenceTray();
    renderCurrentStep();
    showBanner(`Anchored ${id} [${startCp}:${endCp}].`);
  }

  function makeRadioGroup(legendText, name, options, value, onChange, hintText = "") {
    const fs = document.createElement("fieldset");
    const lg = document.createElement("legend");
    lg.textContent = legendText;
    fs.appendChild(lg);
    if (hintText) {
      const p = document.createElement("p");
      p.className = "hint";
      p.textContent = hintText;
      fs.appendChild(p);
    }
    const grid = document.createElement("div");
    grid.className = "choice-grid";
    for (const opt of options) {
      const lbl = document.createElement("label");
      lbl.className = "choice-option";
      const inp = document.createElement("input");
      inp.type = "radio";
      inp.name = name;
      inp.value = opt;
      inp.checked = value === opt;
      inp.addEventListener("change", () => onChange(opt));
      lbl.appendChild(inp);
      lbl.appendChild(document.createTextNode(opt));
      grid.appendChild(lbl);
    }
    fs.appendChild(grid);
    return fs;
  }

  function makeCheckboxGroup(legendText, options, selectedArr, onChange, hintText = "") {
    const fs = document.createElement("fieldset");
    const lg = document.createElement("legend");
    lg.textContent = legendText;
    fs.appendChild(lg);
    if (hintText) {
      const p = document.createElement("p");
      p.className = "hint";
      p.textContent = hintText;
      fs.appendChild(p);
    }
    const grid = document.createElement("div");
    grid.className = "choice-grid";
    for (const opt of options) {
      const lbl = document.createElement("label");
      lbl.className = "choice-option";
      const inp = document.createElement("input");
      inp.type = "checkbox";
      inp.value = opt;
      inp.checked = selectedArr.includes(opt);
      inp.addEventListener("change", () => {
        const next = inp.checked ? [...new Set([...selectedArr, opt])] : selectedArr.filter((x) => x !== opt);
        onChange(next);
      });
      lbl.appendChild(inp);
      lbl.appendChild(document.createTextNode(opt));
      grid.appendChild(lbl);
    }
    fs.appendChild(grid);
    return fs;
  }

  function makeEvidenceSelector(labelText, selectedIds, onChange) {
    const ids = draft.evidence.map((e) => e.id);
    return makeCheckboxGroup(
      labelText,
      ids,
      selectedIds,
      onChange,
      ids.length ? "Select supporting anchored evidence IDs." : "No evidence spans anchored yet — highlight text in the poem pane and click Add Evidence Span."
    );
  }

  function makeTextField(labelText, value, onChange, multiline = false, hintText = "") {
    const wrap = document.createElement("div");
    wrap.className = "field-group";
    const id = `fld-${Math.random().toString(36).slice(2, 9)}`;
    const lbl = document.createElement("label");
    lbl.htmlFor = id;
    lbl.textContent = labelText;
    const inp = document.createElement(multiline ? "textarea" : "input");
    if (!multiline) inp.type = "text";
    inp.id = id;
    inp.value = value || "";
    inp.autocomplete = "off";
    inp.spellcheck = true;
    inp.addEventListener("input", () => onChange(inp.value));
    wrap.appendChild(lbl);
    wrap.appendChild(inp);
    if (hintText) {
      const h = document.createElement("span");
      h.className = "hint";
      h.textContent = hintText;
      wrap.appendChild(h);
    }
    return wrap;
  }

  function applyAbsentCoherence() {
    if (draft.presence === "absent") {
      draft.occurrences = [];
      draft.functions = [];
      draft.language_candidates = [];
      draft.representation = "not_applicable";
      draft.extent = "not_applicable";
      draft.centrality = "not_applicable";
      draft.centrality_evidence_ids = [];
      draft.centrality_rationale = "";
      draft.voice = ["not_applicable"];
      for (const fr of draft.frames) {
        fr.disposition = "not_applicable";
        fr.evidence_ids = [];
        fr.rationale = "";
      }
      for (const th of draft.themes) {
        th.relationship = "not_applicable";
        th.relationship_evidence_ids = [];
        th.relationship_rationale = "";
      }
    }
  }

  function renderStepNav() {
    const nav = el("step-nav");
    nav.innerHTML = "";
    const skipMotif = draft.presence === "absent";
    for (const s of STEPS) {
      const li = document.createElement("li");
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "step-btn";
      if (skipMotif && [3, 5, 6, 7, 8].includes(s.id)) btn.classList.add("skipped");
      if (s.id === currentStep) btn.setAttribute("aria-current", "step");
      btn.textContent = s.title;
      btn.addEventListener("click", () => {
        currentStep = s.id;
        renderStepNav();
        renderCurrentStep();
      });
      li.appendChild(btn);
      nav.appendChild(li);
    }
    el("btn-prev").disabled = currentStep === 1;
    el("btn-next").hidden = currentStep === 9;
    el("btn-lock").hidden = currentStep !== 9;
  }

  function renderCurrentStep() {
    const box = el("step-container");
    box.innerHTML = "";
    if (!draft || !activeCase) return;

    if (currentStep === 1) {
      box.appendChild(makeRadioGroup("Coverage (Choose one)", "coverage", ENUMS.coverage, draft.coverage, (v) => { draft.coverage = v; if (v === "complete") draft.coverage_reasons = []; renderCurrentStep(); }, "Short complete poems are complete; interpretive difficulty is not partial coverage."));
      if (draft.coverage === "partial" || draft.coverage === "uncertain") {
        box.appendChild(makeCheckboxGroup("Coverage limitation reasons (Select all that apply)", ENUMS.coverage_reasons, draft.coverage_reasons, (v) => { draft.coverage_reasons = v; }));
        box.appendChild(makeTextField("Optional coverage note", draft.coverage_note, (v) => { draft.coverage_note = v; }));
      }
      const famOpts = activeCase.round_number === 2 ? ENUMS.familiarity_r2 : ENUMS.familiarity_r1;
      box.appendChild(makeRadioGroup("Familiarity / Recognition (Human reader only; choose one)", "familiarity", famOpts, draft.familiarity, (v) => { draft.familiarity = v; }, "Record honest recognition without looking up sources."));
    } else if (currentStep === 2) {
      box.appendChild(makeRadioGroup("Avian Motif Presence in Body (Choose one)", "presence", ENUMS.presence, draft.presence, (v) => {
        draft.presence = v;
        if (v !== "uncertain") draft.presence_uncertainty = [];
        applyAbsentCoherence();
        renderStepNav();
        renderCurrentStep();
      }, "Present requires >=1 exact body span. Absent requires complete coverage."));
      if (draft.presence === "uncertain") {
        box.appendChild(makeCheckboxGroup("Presence uncertainty reasons", ENUMS.presence_uncertainty, draft.presence_uncertainty, (v) => { draft.presence_uncertainty = v; }));
        box.appendChild(makeTextField("Optional presence note", draft.presence_note, (v) => { draft.presence_note = v; }));
      }
    } else if (currentStep === 3) {
      if (draft.presence === "absent") {
        box.innerHTML = "<p class='hint'>Presence is absent — motif occurrences are not applicable. Continue to Step 4 (Independent Themes).</p>";
        return;
      }
      box.appendChild(makeRadioGroup("Poem-level representation (Choose one)", "rep", ENUMS.representation, draft.representation, (v) => { draft.representation = v; }));
      const addBtn = document.createElement("button");
      addBtn.type = "button";
      addBtn.className = "btn-primary";
      addBtn.textContent = "+ Add Occurrence";
      addBtn.addEventListener("click", () => {
        draft.occurrences.push({
          id: nextId("O", draft.occurrences),
          evidence_ids: [],
          entity: "",
          origin: "",
          subtypes: [],
          representation: "",
          voice: [],
          avian_imagery_salience: "",
          scope: draft.coverage === "complete" ? "whole_poem" : "local",
        });
        renderCurrentStep();
      });
      box.appendChild(addBtn);

      draft.occurrences.forEach((occ, idx) => {
        const card = document.createElement("div");
        card.className = "card";
        card.innerHTML = `<div class="card-header"><strong>Occurrence ${occ.id}</strong></div>`;
        const del = document.createElement("button");
        del.type = "button";
        del.className = "btn-danger";
        del.textContent = "Remove";
        del.addEventListener("click", () => { draft.occurrences.splice(idx, 1); renderCurrentStep(); });
        card.querySelector(".card-header").appendChild(del);
        card.appendChild(makeEvidenceSelector(`${occ.id} evidence spans`, occ.evidence_ids, (v) => { occ.evidence_ids = v; }));
        card.appendChild(makeTextField("Entity (narrowest body-supported name, e.g., skylark, generic_bird, phoenix)", occ.entity, (v) => { occ.entity = v; }));
        card.appendChild(makeRadioGroup("Origin", `occ_orig_${idx}`, ENUMS.origin, occ.origin, (v) => { occ.origin = v; }));
        card.appendChild(makeCheckboxGroup("Subtypes (Select all that apply)", ENUMS.subtypes, occ.subtypes, (v) => { occ.subtypes = v; }));
        card.appendChild(makeRadioGroup("Local representation", `occ_rep_${idx}`, ENUMS.representation, occ.representation, (v) => { occ.representation = v; }));
        card.appendChild(makeCheckboxGroup("Local voice status", ENUMS.voice, occ.voice, (v) => { occ.voice = v; }));
        card.appendChild(makeRadioGroup("Avian imagery salience", `occ_sal_${idx}`, ENUMS.salience, occ.avian_imagery_salience, (v) => { occ.avian_imagery_salience = v; }));
        box.appendChild(card);
      });
    } else if (currentStep === 4) {
      box.appendChild(makeRadioGroup("Independent Literary Themes Status (Assess even when bird is absent)", "theme_state", ENUMS.theme_state, draft.theme_state, (v) => { draft.theme_state = v; renderCurrentStep(); }));
      if (draft.theme_state === "supported" || draft.theme_state === "uncertain") {
        const addBtn = document.createElement("button");
        addBtn.type = "button";
        addBtn.className = "btn-primary";
        addBtn.textContent = "+ Add Theme";
        addBtn.addEventListener("click", () => {
          draft.themes.push({
            label: "",
            evidence_ids: [],
            relationship: draft.presence === "absent" ? "not_applicable" : "",
            relationship_evidence_ids: [],
            relationship_rationale: "",
          });
          renderCurrentStep();
        });
        box.appendChild(addBtn);
        draft.themes.forEach((th, idx) => {
          const card = document.createElement("div");
          card.className = "card";
          card.innerHTML = `<div class="card-header"><strong>Theme ${idx + 1}</strong></div>`;
          const del = document.createElement("button");
          del.type = "button";
          del.className = "btn-danger";
          del.textContent = "Remove";
          del.addEventListener("click", () => { draft.themes.splice(idx, 1); renderCurrentStep(); });
          card.querySelector(".card-header").appendChild(del);
          card.appendChild(makeTextField("Theme label (short phrase, 2–5 words in own words)", th.label, (v) => { th.label = v; }));
          card.appendChild(makeEvidenceSelector("Theme evidence spans", th.evidence_ids, (v) => { th.evidence_ids = v; }));
          card.appendChild(makeRadioGroup("Motif–theme relationship", `th_rel_${idx}`, ENUMS.relationship, th.relationship, (v) => { th.relationship = v; renderCurrentStep(); }));
          if (["direct", "contextual", "uncertain"].includes(th.relationship)) {
            card.appendChild(makeEvidenceSelector("Relationship evidence spans", th.relationship_evidence_ids, (v) => { th.relationship_evidence_ids = v; }));
            card.appendChild(makeTextField("Concise relationship rationale (one sentence)", th.relationship_rationale, (v) => { th.relationship_rationale = v; }, true));
          }
          box.appendChild(card);
        });
      }
    } else if (currentStep === 5) {
      if (draft.presence === "absent") {
        box.innerHTML = "<p class='hint'>Presence is absent — motif functions and centrality are not applicable.</p>";
        return;
      }
      const addBtn = document.createElement("button");
      addBtn.type = "button";
      addBtn.className = "btn-primary";
      addBtn.textContent = "+ Add Free-Text Literary Function (Before F1–F4)";
      addBtn.addEventListener("click", () => {
        draft.functions.push({
          label: "",
          disposition: "",
          roles: [],
          evidence_ids: [],
          rationale: "",
          mechanism: "",
          alternative_kind: "",
          alternative_note: "",
          uncertainty_reasons: [],
          uncertainty_note: "",
          scope: draft.coverage === "complete" ? "whole_poem" : "local",
        });
        renderCurrentStep();
      });
      box.appendChild(addBtn);
      draft.functions.forEach((fn, idx) => {
        const card = document.createElement("div");
        card.className = "card";
        card.innerHTML = `<div class="card-header"><strong>Function ${idx + 1}</strong></div>`;
        const del = document.createElement("button");
        del.type = "button";
        del.className = "btn-danger";
        del.textContent = "Remove";
        del.addEventListener("click", () => { draft.functions.splice(idx, 1); renderCurrentStep(); });
        card.querySelector(".card-header").appendChild(del);
        card.appendChild(makeTextField("Function phrase (2–5 words in own words)", fn.label, (v) => { fn.label = v; }));
        card.appendChild(makeRadioGroup("Disposition", `fn_disp_${idx}`, ENUMS.disposition, fn.disposition, (v) => { fn.disposition = v; }));
        card.appendChild(makeCheckboxGroup("Literary roles (Select all that apply)", ENUMS.roles, fn.roles, (v) => { fn.roles = v; }));
        card.appendChild(makeEvidenceSelector("Supporting evidence spans", fn.evidence_ids, (v) => { fn.evidence_ids = v; }));
        card.appendChild(makeTextField("Concise rationale (one sentence)", fn.rationale, (v) => { fn.rationale = v; }, true));
        card.appendChild(makeTextField("Optional rhetorical mechanism (e.g., apostrophe, simile, translation, rhyme contrast)", fn.mechanism, (v) => { fn.mechanism = v; }));
        card.appendChild(makeRadioGroup("Plausible alternative", `fn_alt_${idx}`, ENUMS.alternative_kind, fn.alternative_kind, (v) => { fn.alternative_kind = v; renderCurrentStep(); }));
        if (fn.alternative_kind === "specific_competing") {
          card.appendChild(makeTextField("Describe competing reading", fn.alternative_note, (v) => { fn.alternative_note = v; }, true));
        }
        card.appendChild(makeCheckboxGroup("Uncertainty reasons (none_identified is exclusive)", ENUMS.uncertainty_reasons, fn.uncertainty_reasons, (v) => { fn.uncertainty_reasons = v; }));
        box.appendChild(card);
      });
      box.appendChild(makeRadioGroup("Global Centrality (Choose one; must be uncertain under partial coverage)", "centrality", ENUMS.centrality, draft.centrality, (v) => { draft.centrality = v; }));
      box.appendChild(makeEvidenceSelector("Centrality evidence spans", draft.centrality_evidence_ids, (v) => { draft.centrality_evidence_ids = v; }));
      box.appendChild(makeTextField("Centrality rationale (one concise sentence)", draft.centrality_rationale, (v) => { draft.centrality_rationale = v; }, true));
    } else if (currentStep === 6) {
      if (draft.presence === "absent") {
        box.innerHTML = "<p class='hint'>Presence is absent — all four frames are not_applicable.</p>";
        return;
      }
      draft.frames.forEach((fr, idx) => {
        const card = document.createElement("div");
        card.className = "card";
        card.appendChild(makeRadioGroup(FRAME_LABELS[fr.id], `frame_${fr.id}`, ENUMS.frame_disposition, fr.disposition, (v) => { fr.disposition = v; renderCurrentStep(); }, "Evaluate independently; never preselect not_supported. Under partial coverage, unsupported frames must remain uncertain."));
        if (fr.disposition === "supported") {
          card.appendChild(makeEvidenceSelector(`${fr.id} supporting evidence`, fr.evidence_ids, (v) => { fr.evidence_ids = v; }));
          card.appendChild(makeTextField(`${fr.id} concise rationale (one sentence)`, fr.rationale, (v) => { fr.rationale = v; }, true));
        }
        box.appendChild(card);
      });
    } else if (currentStep === 7) {
      if (draft.presence === "absent") {
        box.innerHTML = "<p class='hint'>Presence is absent — voice and extent are not_applicable.</p>";
        return;
      }
      box.appendChild(makeCheckboxGroup("Poem-level vocal summary (Select all that apply; not_applicable is exclusive)", ENUMS.voice, draft.voice, (v) => { draft.voice = v; }));
      box.appendChild(makeRadioGroup("Reader-judged extent (Choose one; uncertain under partial coverage)", "extent", ENUMS.extent, draft.extent, (v) => { draft.extent = v; }));
    } else if (currentStep === 8) {
      if (draft.presence === "absent") {
        box.innerHTML = "<p class='hint'>Presence is absent — language candidates are empty.</p>";
        return;
      }
      const addBtn = document.createElement("button");
      addBtn.type = "button";
      addBtn.className = "btn-primary";
      addBtn.textContent = "+ Add Language / Culture Candidate (Historical Status Deferred)";
      addBtn.addEventListener("click", () => {
        draft.language_candidates.push({
          evidence_ids: [],
          candidate_form: "",
          candidate_type: "",
          local_sense_note: "",
          avian_imagery_salience: "",
          historical_status: "deferred",
        });
        renderCurrentStep();
      });
      box.appendChild(addBtn);
      draft.language_candidates.forEach((cand, idx) => {
        const card = document.createElement("div");
        card.className = "card";
        card.innerHTML = `<div class="card-header"><strong>Candidate ${idx + 1} (historical_status = deferred)</strong></div>`;
        const del = document.createElement("button");
        del.type = "button";
        del.className = "btn-danger";
        del.textContent = "Remove";
        del.addEventListener("click", () => { draft.language_candidates.splice(idx, 1); renderCurrentStep(); });
        card.querySelector(".card-header").appendChild(del);
        card.appendChild(makeEvidenceSelector("Candidate evidence spans", cand.evidence_ids, (v) => { cand.evidence_ids = v; }));
        card.appendChild(makeTextField("Candidate phrase / form", cand.candidate_form, (v) => { cand.candidate_form = v; }));
        card.appendChild(makeRadioGroup("Candidate type", `lc_type_${idx}`, ENUMS.candidate_type, cand.candidate_type, (v) => { cand.candidate_type = v; }));
        card.appendChild(makeRadioGroup("Avian imagery salience", `lc_sal_${idx}`, ENUMS.salience, cand.avian_imagery_salience, (v) => { cand.avian_imagery_salience = v; }));
        card.appendChild(makeTextField("Local contextual sense note (no external historical claims)", cand.local_sense_note, (v) => { cand.local_sense_note = v; }, true));
        box.appendChild(card);
      });
    } else if (currentStep === 9) {
      box.appendChild(makeRadioGroup("Optional uncalibrated confidence (never a probability)", "confidence", ENUMS.confidence, draft.confidence || "", (v) => { draft.confidence = v; }));
      box.appendChild(makeTextField("Optional general notes", draft.notes, (v) => { draft.notes = v; }, true));
      const pre = document.createElement("pre");
      pre.className = "card";
      pre.style.maxHeight = "260px";
      pre.style.overflow = "auto";
      pre.textContent = JSON.stringify(draft, null, 2);
      box.appendChild(pre);
    }
  }

  async function saveDraftToServer() {
    if (!activeCase || !draft) return;
    const delta = accumulatedActiveSec;
    const res = await apiPost("/api/save", {
      case_alias: activeCase.case_alias,
      revision: activeCase.revision,
      active_seconds: delta,
      step: currentStep,
      draft,
    });
    if (!res.ok) {
      showErrors([res.data.error || "Save failed"]);
      return;
    }
    activeCase.revision = res.data.revision;
    activeCase.active_seconds = res.data.active_seconds;
    accumulatedActiveSec = 0;
    showErrors([]);
    showBanner(`Draft saved (revision ${activeCase.revision}).`);
    await refreshState(false);
  }

  async function confirmAndLock() {
    if (!activeCase || !draft) return;
    const delta = accumulatedActiveSec;
    const res = await apiPost("/api/lock", {
      case_alias: activeCase.case_alias,
      revision: activeCase.revision,
      active_seconds: delta,
      draft,
    });
    if (!res.ok) {
      showErrors(res.data.errors || [res.data.error || "Validation failed"]);
      return;
    }
    accumulatedActiveSec = 0;
    showErrors([]);
    showBanner(`Assessment ${activeCase.case_alias} permanently locked!`);
    await refreshState(true);
  }

  async function loadCase(alias) {
    try {
      activeCase = await apiGet(`/api/case/${encodeURIComponent(alias)}`);
      draft = mergeDraft(activeCase.draft);
      accumulatedActiveSec = 0;
      currentStep = 1;
      el("case-alias-display").textContent = activeCase.case_alias;
      el("poem-body").textContent = activeCase.poem_body;
      el("timer-display").textContent = `Active time: ${formatDuration(activeCase.active_seconds || 0)}`;
      showErrors([]);
      renderEvidenceTray();
      renderStepNav();
      renderCurrentStep();
    } catch (err) {
      showErrors([err.message]);
    }
  }

  async function refreshState(loadNextOpen = true) {
    appState = await apiGet("/api/state");
    const pill = el("status-pill");
    pill.textContent = `${appState.mode} · ${appState.stage} · R1 ${appState.round1_locked}/${appState.round1_total}` +
      (appState.has_round2 ? ` · R2 ${appState.round2_locked}/${appState.round2_total}` : "");
    el("btn-export").hidden = !(appState.stage === "complete" || appState.mode === "practice");

    const sel = el("case-select");
    const prevVal = sel.value;
    sel.innerHTML = "";
    let firstOpen = null;
    for (const c of appState.cases || []) {
      const opt = document.createElement("option");
      opt.value = c.case_alias;
      opt.textContent = `#${c.position} ${c.case_alias} [${c.status}]`;
      opt.disabled = c.status === "locked";
      if (!firstOpen && c.status !== "locked") firstOpen = c.case_alias;
      sel.appendChild(opt);
    }
    if (loadNextOpen && firstOpen) {
      sel.value = firstOpen;
      await loadCase(firstOpen);
    } else if (prevVal) {
      sel.value = prevVal;
    } else if (appState.stage === "waiting_delay") {
      el("poem-body").textContent = `Round 1 sealed. Delayed Round 2 unlocks at ${appState.round2_unlock_at}.`;
    } else if (appState.stage === "complete") {
      el("poem-body").textContent = "All active rounds are locked and sealed. You may download the masked export above.";
    }
  }

  async function loadGlossary() {
    const g = await apiGet("/glossary.json");
    const body = el("glossary-body");
    body.innerHTML = `<p class="hint">${g.masking_reminder}</p>`;
    for (const sec of g.sections) {
      const h = document.createElement("h2");
      h.textContent = sec.title;
      body.appendChild(h);
      const dl = document.createElement("dl");
      for (const [term, desc] of sec.items) {
        const dt = document.createElement("dt");
        dt.innerHTML = `<strong>${term}</strong>`;
        const dd = document.createElement("dd");
        dd.textContent = desc;
        dl.appendChild(dt);
        dl.appendChild(dd);
      }
      body.appendChild(dl);
    }
  }

  document.addEventListener("DOMContentLoaded", async () => {
    el("btn-add-evidence").addEventListener("click", captureSelectedEvidence);
    el("btn-toggle-font").addEventListener("click", () => {
      const p = el("poem-body");
      const on = p.classList.toggle("large");
      el("btn-toggle-font").setAttribute("aria-pressed", String(on));
    });
    el("btn-save").addEventListener("click", saveDraftToServer);
    el("btn-prev").addEventListener("click", () => {
      if (currentStep > 1) { currentStep -= 1; renderStepNav(); renderCurrentStep(); }
    });
    el("btn-next").addEventListener("click", () => {
      if (currentStep < 9) { currentStep += 1; renderStepNav(); renderCurrentStep(); }
    });
    el("case-select").addEventListener("change", (e) => loadCase(e.target.value));

    const glossDlg = el("glossary-dialog");
    el("btn-glossary").addEventListener("click", () => glossDlg.showModal());
    glossDlg.addEventListener("close", () => { glossDlg.returnValue = ""; });

    const lockDlg = el("lock-dialog");
    el("assessment-form").addEventListener("submit", (e) => {
      e.preventDefault();
      lockDlg.showModal();
    });
    lockDlg.addEventListener("close", async () => {
      const choice = lockDlg.returnValue;
      lockDlg.returnValue = "";
      if (choice === "confirm") await confirmAndLock();
    });

    await loadGlossary();
    await refreshState(true);
  });
})();
