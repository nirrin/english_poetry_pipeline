/* WP2.4 Avian Reader Workbench — 9-Step Masked Assessment UI (Exact Code-Point Offsets) */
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

  // Human-readable display labels (canonical enum values are still stored in JSON)
  const LABELS = {
    // Coverage
    complete: "Complete",
    partial: "Partial",
    uncertain: "Uncertain",
    truncated_or_garbled: "Truncated or garbled text",
    fragment_missing_context: "Fragment missing surrounding context",
    obscure_or_unreadable_wording: "Obscure or unreadable wording",
    did_not_finish: "Did not finish reading",
    other: "Other",

    // Familiarity
    unfamiliar: "Unfamiliar",
    familiar_lines: "Some lines feel familiar",
    known_poem_or_author: "Recognize poem or author",
    suspected_author_or_period: "Suspect author or period",
    remember_prior_round: "Remember from Round 1",

    // Presence
    present: "Present",
    absent: "Absent",
    ambiguous_wording: "Ambiguous wording",
    figurative_vs_literal: "Unclear if bird-related or non-avian",
    implicit_context_weak: "Weak implicit clues",
    incomplete_coverage: "Incomplete coverage",
    title_blind_limitation: "Title-blind (body-only) limitation",

    // Origin
    explicit_body: "Explicit in body",
    implicit_body: "Implicit in body",
    unresolved: "Unresolved",

    // Subtypes
    avian_creature: "Avian creature (bird)",
    identifiable_species_group: "Named species or bird group",
    avian_vocalization: "Avian voice or song",
    flight: "Flight or wings in motion",
    nesting: "Nesting or roosting",
    plumage_body: "Plumage or bird anatomy",
    avian_linked_image_phrase: "Bird-related idiom or image",

    // Representation & Salience
    literal: "Literal",
    figurative: "Figurative",
    mixed: "Mixed (both literal and figurative)",
    not_applicable: "Not applicable",
    active: "Active bird imagery",
    attenuated: "Attenuated / faint bird imagery",
    unclear: "Unclear",

    // Voice
    audible_represented: "Audible in the scene",
    recalled_or_mentioned: "Recalled or mentioned only",
    imagined: "Imagined or wished-for",
    explicit_silence: "Explicit avian silence",
    non_vocal: "Non-vocal (no sound mentioned)",

    // Extent
    localized: "Localized (single spot or brief passage)",
    recurring: "Recurring (returns in multiple places)",
    pervasive: "Pervasive (runs throughout the poem)",

    // Centrality
    secondary: "Secondary (local detail)",
    significant: "Significant (material strand)",
    organizing: "Organizing (governs whole poem)",

    // Themes & Relationship
    supported: "Supported",
    none_supported: "No clear theme supported",
    direct: "Direct",
    contextual: "Contextual",
    incidental: "Incidental",
    none: "None",

    // Functions, Roles, Alternatives, Uncertainty
    rejected: "Rejected / ruled out",
    descriptive: "Descriptive",
    thematic: "Thematic",
    symbolic: "Symbolic",
    formal: "Formal (sound, meter, structure)",
    none_identified: "None identified",
    literal_descriptive: "Purely literal or descriptive reading",
    incidental_conventional: "Incidental or conventional ornament",
    specific_competing: "Specific competing reading",
    cannot_evaluate: "Cannot evaluate from body alone",
    ambiguity: "Textual ambiguity",
    incomplete_context: "Incomplete context",
    historical_context_unclear: "Historical context unclear",
    competing_readings: "Balanced competing readings",

    // Frames
    not_supported: "Not supported",

    // Language candidates
    possible_linguistic_expression: "Possible idiom, proverb, or fixed phrase",
    possible_traditional_literary_image: "Possible traditional literary image or topos",
    other_contextual_use: "Other notable local phrasing",

    // Confidence
    low: "Low",
    moderate: "Moderate",
    high: "High",

    // App modes & statuses
    practice: "Practice",
    dev: "Development",
    audit: "Audit",
    round1: "Round 1",
    round2: "Round 2",
    waiting_delay: "Waiting for Round 2 Delay",
    new: "new",
    draft: "draft",
    in_progress: "in progress",
    not_started: "open",
    locked: "locked",
  };

  function labelFor(code, contextOverride = null) {
    if (!code) return "—";
    if (contextOverride && contextOverride[code]) return contextOverride[code];
    if (LABELS[code]) return LABELS[code];
    return String(code)
      .replace(/_/g, " ")
      .replace(/\b\w/g, (c) => c.toUpperCase());
  }

  const FRAME_INFO = {
    F1: {
      title: "F1 — Poetic Voice and Metapoetics",
      hint: "Bird imagery reflects on poetry, artistic creation, language, expressive limits, emulation/rivalry, translation of song, or imaginative craft. Pleasant song or emotion alone is not enough.",
    },
    F2: {
      title: "F2 — Freedom and Confinement",
      hint: "Flight, captivity, cages, bars, nets, escape, or restraint carries meaning about liberty, restriction, or power. Ordinary flight alone is not enough.",
    },
    F3: {
      title: "F3 — Mourning, Memory and Transience",
      hint: "Bird presence, departure, return, song, silence, or death participates in loss, remembrance, bereavement, mortality, or felt transience. A routine seasonal cue or death alone is not enough.",
    },
    F4: {
      title: "F4 — Avian Embodiment, Agency and Material Relations",
      hint: "Substantive attention to the bird's physical life, behavior, agency, nonhuman perception, bird-to-bird communication, vulnerability, remains, or material interdependence. Mere species naming or passing calls are not enough.",
    },
  };

  let appState = null;
  let activeCase = null;
  let draft = null;
  let currentStep = 1;
  let accumulatedActiveSec = 0;
  let lastTick = Date.now();
  let lastInteraction = Date.now();

  const markActive = () => { lastInteraction = Date.now(); };
  ["mousemove", "mousedown", "keydown", "scroll", "touchstart", "input"].forEach((ev) => {
    window.addEventListener(ev, markActive, { passive: true });
  });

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
    return {
      ...base,
      ...saved,
      frames: Array.isArray(saved.frames) && saved.frames.length === 4 ? saved.frames : base.frames,
    };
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
    const isRecentlyActive = (now - lastInteraction) < 60000;
    if (activeCase && document.visibilityState === "visible" && isRecentlyActive) {
      const dtSec = Math.min(5, Math.floor((now - lastTick) / 1000));
      if (dtSec > 0) {
        accumulatedActiveSec += dtSec;
        el("timer-display").textContent = `Active time: ${formatDuration((activeCase.active_seconds || 0) + accumulatedActiveSec)}`;
      }
    }
    lastTick = now;
  }
  setInterval(tickTimer, 1000);

  function friendlyValidationMessage(rawMsg) {
    const msg = String(rawMsg || "");
    if (/^coverage:/.test(msg)) return "Step 1 (Coverage): Please select a text coverage option.";
    if (/^familiarity/.test(msg) || /familiarity choice/.test(msg)) return "Step 1 (Coverage): Please select your Familiarity / Recognition level.";
    if (/^presence:/.test(msg)) return "Step 2 (Presence): Please select whether an avian motif is Present, Absent, or Uncertain.";
    if (/^representation:/.test(msg)) return "Step 3 (Occurrences): Please select an overall poem-level representation.";
    if (/^occurrences\.(\d+)\.(.+?):/.test(msg)) {
      const m = msg.match(/^occurrences\.(\d+)\.(.+?):/);
      return `Step 3 (Occurrences — Occurrence O${Number(m[1]) + 1}): Please complete "${labelFor(m[2])}".`;
    }
    if (/^theme_state:/.test(msg)) return "Step 4 (Themes): Please select whether literary themes are supported.";
    if (/^themes\.(\d+)\.(.+?):/.test(msg)) {
      const m = msg.match(/^themes\.(\d+)\.(.+?):/);
      return `Step 4 (Themes — Theme ${Number(m[1]) + 1}): Please complete "${labelFor(m[2])}".`;
    }
    if (/^functions\.(\d+)\.(.+?):/.test(msg)) {
      const m = msg.match(/^functions\.(\d+)\.(.+?):/);
      return `Step 5 (Functions & Centrality — Function ${Number(m[1]) + 1}): Please complete "${labelFor(m[2])}".`;
    }
    if (/^centrality:/.test(msg)) return "Step 5 (Functions & Centrality): Please select a Global Centrality level.";
    if (/^frames\.(\d+)\.disposition:/.test(msg)) {
      const m = msg.match(/^frames\.(\d+)\.disposition:/);
      return `Step 6 (Frames): Please choose a disposition for Frame F${Number(m[1]) + 1}.`;
    }
    if (/^voice:/.test(msg)) return "Step 7 (Voice & Extent): Please select at least one poem-level vocal status.";
    if (/^extent:/.test(msg)) return "Step 7 (Voice & Extent): Please select how widely avian imagery appears (Extent).";
    if (/^language_candidates\.(\d+)\.(.+?):/.test(msg)) {
      const m = msg.match(/^language_candidates\.(\d+)\.(.+?):/);
      return `Step 8 (Language Candidates — Candidate ${Number(m[1]) + 1}): Please complete "${labelFor(m[2])}".`;
    }
    return msg;
  }

  function showErrors(errors, heading = null) {
    const box = el("error-summary");
    if (!errors || !errors.length) {
      box.hidden = true;
      box.textContent = "";
      return;
    }
    box.hidden = false;
    box.innerHTML = "";
    const h = document.createElement("strong");
    h.textContent = heading || `Please resolve ${errors.length} validation issue(s) before locking:`;
    const ul = document.createElement("ul");
    for (const msg of errors) {
      const li = document.createElement("li");
      li.textContent = friendlyValidationMessage(msg);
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

  function shortQuote(quote, maxLen = 42) {
    const flat = String(quote || "").replace(/\s+/g, " ").trim();
    return flat.length > maxLen ? `${flat.slice(0, maxLen - 1)}…` : flat;
  }

  function makeStepIntro(text) {
    const p = document.createElement("p");
    p.className = "step-intro";
    p.textContent = text;
    return p;
  }

  function makeGuideList(items) {
    const ul = document.createElement("ul");
    ul.className = "inline-guide";
    for (const [lead, text] of items) {
      const li = document.createElement("li");
      const strong = document.createElement("strong");
      strong.textContent = lead;
      li.appendChild(strong);
      li.appendChild(document.createTextNode(` ${text}`));
      ul.appendChild(li);
    }
    return ul;
  }

  function purgeEvidenceIdFromDraft(removedId) {
    const strip = (arr) => (Array.isArray(arr) ? arr.filter((id) => id !== removedId) : []);
    draft.centrality_evidence_ids = strip(draft.centrality_evidence_ids);
    for (const occ of draft.occurrences || []) {
      occ.evidence_ids = strip(occ.evidence_ids);
    }
    for (const th of draft.themes || []) {
      th.evidence_ids = strip(th.evidence_ids);
      th.relationship_evidence_ids = strip(th.relationship_evidence_ids);
    }
    for (const fn of draft.functions || []) {
      fn.evidence_ids = strip(fn.evidence_ids);
    }
    for (const fr of draft.frames || []) {
      fr.evidence_ids = strip(fr.evidence_ids);
    }
    for (const cand of draft.language_candidates || []) {
      cand.evidence_ids = strip(cand.evidence_ids);
    }
  }

  function renderEvidenceTray() {
    const list = el("evidence-list");
    el("ev-count").textContent = String(draft.evidence.length);
    list.innerHTML = "";
    for (const ev of draft.evidence) {
      const li = document.createElement("li");
      li.className = "evidence-item";
      const span = document.createElement("span");
      const strong = document.createElement("strong");
      strong.textContent = ev.id;
      span.appendChild(strong);
      span.appendChild(document.createTextNode(`: “${ev.quote}”`));
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "btn-danger";
      btn.textContent = "Remove";
      btn.addEventListener("click", () => {
        draft.evidence = draft.evidence.filter((x) => x.id !== ev.id);
        purgeEvidenceIdFromDraft(ev.id);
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
      showBanner("Exact span already saved; reuse its existing evidence ID.");
      return;
    }
    const id = nextId("E", draft.evidence);
    draft.evidence.push({ id, quote: selectedText, start: startCp, end: endCp });
    showErrors([]);
    renderEvidenceTray();
    renderCurrentStep();
    showBanner(`Saved evidence span ${id}.`);
  }

  function makeRadioGroup(legendText, name, options, value, onChange, hintText = "", labelOverrides = null, guideItems = null) {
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
    if (Array.isArray(guideItems) && guideItems.length) {
      fs.appendChild(makeGuideList(guideItems));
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
      lbl.appendChild(document.createTextNode(labelFor(opt, labelOverrides)));
      grid.appendChild(lbl);
    }
    fs.appendChild(grid);
    return fs;
  }

  function makeCheckboxGroup(legendText, options, selectedArr, onChange, hintText = "", labelOverrides = null, exclusiveValue = null) {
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
    const inputs = [];
    for (const opt of options) {
      const lbl = document.createElement("label");
      lbl.className = "choice-option";
      const inp = document.createElement("input");
      inp.type = "checkbox";
      inp.value = opt;
      inp.checked = selectedArr.includes(opt);
      inputs.push(inp);
      inp.addEventListener("change", () => {
        if (exclusiveValue && inp.checked) {
          if (opt === exclusiveValue) {
            for (const other of inputs) {
              if (other !== inp) other.checked = false;
            }
          } else {
            for (const other of inputs) {
              if (other.value === exclusiveValue) other.checked = false;
            }
          }
        }
        const next = inputs.filter((i) => i.checked).map((i) => i.value);
        onChange(next);
      });
      lbl.appendChild(inp);
      lbl.appendChild(document.createTextNode(labelFor(opt, labelOverrides)));
      grid.appendChild(lbl);
    }
    fs.appendChild(grid);
    return fs;
  }

  function makeEvidenceSelector(labelText, selectedIds, onChange) {
    const fs = document.createElement("fieldset");
    const lg = document.createElement("legend");
    lg.textContent = labelText;
    fs.appendChild(lg);

    const p = document.createElement("p");
    p.className = "hint";
    p.textContent = draft.evidence.length
      ? "Select the saved poem quote(s) that support this judgment."
      : "No evidence spans saved yet — highlight text in the poem on the left and click “Add Evidence Span”.";
    fs.appendChild(p);

    if (draft.evidence.length) {
      const grid = document.createElement("div");
      grid.className = "choice-grid";
      const inputs = [];
      for (const ev of draft.evidence) {
        const lbl = document.createElement("label");
        lbl.className = "choice-option evidence-chip";
        const inp = document.createElement("input");
        inp.type = "checkbox";
        inp.value = ev.id;
        inp.checked = selectedIds.includes(ev.id);
        inputs.push(inp);
        inp.addEventListener("change", () => {
          const next = inputs.filter((i) => i.checked).map((i) => i.value);
          onChange(next);
        });
        lbl.appendChild(inp);
        const strong = document.createElement("strong");
        strong.textContent = ev.id;
        lbl.appendChild(strong);
        lbl.appendChild(document.createTextNode(` “${shortQuote(ev.quote)}”`));
        grid.appendChild(lbl);
      }
      fs.appendChild(grid);
    }
    return fs;
  }

  function makeTextField(labelText, value, onChange, multiline = false, hintText = "", placeholder = "") {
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
    if (placeholder) inp.placeholder = placeholder;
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

  function applyPresenceTransition(prevPresence, nextPresence) {
    if (nextPresence === "absent") {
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
    } else if (prevPresence === "absent") {
      if (draft.representation === "not_applicable") draft.representation = "";
      if (draft.extent === "not_applicable") draft.extent = "";
      if (draft.centrality === "not_applicable") draft.centrality = "";
      if (draft.voice.length === 1 && draft.voice[0] === "not_applicable") draft.voice = [];
      for (const fr of draft.frames) {
        if (fr.disposition === "not_applicable") fr.disposition = "";
      }
      for (const th of draft.themes) {
        if (th.relationship === "not_applicable") th.relationship = "";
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

  function renderSummaryReview() {
    const card = document.createElement("div");
    card.className = "card";
    const h = document.createElement("strong");
    h.textContent = "Assessment Summary";
    card.appendChild(h);

    const dl = document.createElement("dl");
    dl.className = "summary-grid";
    const rows = [
      ["Coverage", labelFor(draft.coverage)],
      ["Familiarity", labelFor(draft.familiarity)],
      ["Avian Presence", labelFor(draft.presence)],
      ["Saved Evidence Spans", draft.evidence.length ? draft.evidence.map((e) => e.id).join(", ") : "None"],
      ["Representation", labelFor(draft.representation)],
      ["Occurrences", draft.occurrences.length ? draft.occurrences.map((o) => `${o.id}: ${o.entity || "(unnamed)"}`).join(" · ") : "None"],
      ["Themes", draft.themes.length ? draft.themes.map((t) => `${t.label || "(untitled)"} (${labelFor(t.relationship)})`).join(" · ") : labelFor(draft.theme_state)],
      ["Functions", draft.functions.length ? draft.functions.map((f) => `${f.label || "(untitled)"} (${labelFor(f.disposition)})`).join(" · ") : "None"],
      ["Centrality", labelFor(draft.centrality)],
      ["Frames F1–F4", draft.frames.map((f) => `${f.id}: ${labelFor(f.disposition)}`).join(" · ")],
      ["Vocal Status", draft.voice.length ? draft.voice.map((v) => labelFor(v)).join(", ") : "—"],
      ["Extent", labelFor(draft.extent)],
      ["Language Candidates", draft.language_candidates.length ? `${draft.language_candidates.length} logged (historical status deferred)` : "None"],
    ];
    for (const [k, v] of rows) {
      const dt = document.createElement("dt");
      dt.textContent = k;
      const dd = document.createElement("dd");
      dd.textContent = v;
      dl.appendChild(dt);
      dl.appendChild(dd);
    }
    card.appendChild(dl);
    return card;
  }

  function renderCurrentStep() {
    const box = el("step-container");
    box.innerHTML = "";
    if (!draft || !activeCase) return;

    if (currentStep === 1) {
      box.appendChild(makeStepIntro("Step 1: Confirm whether you could read the full supplied poem body cleanly, and record whether you already recognize any part of it."));
      box.appendChild(makeRadioGroup(
        "Text coverage",
        "coverage",
        ENUMS.coverage,
        draft.coverage,
        (v) => { draft.coverage = v; if (v === "complete") draft.coverage_reasons = []; renderCurrentStep(); },
        "Choose Complete for any intact short or difficult poem. Choose Partial or Uncertain only if text is missing, truncated, or garbled."
      ));
      if (draft.coverage === "partial" || draft.coverage === "uncertain") {
        box.appendChild(makeCheckboxGroup(
          "Why is coverage incomplete? (Select all that apply)",
          ENUMS.coverage_reasons,
          draft.coverage_reasons,
          (v) => { draft.coverage_reasons = v; }
        ));
        box.appendChild(makeTextField("Optional coverage note", draft.coverage_note, (v) => { draft.coverage_note = v; }, false, "", "Briefly note what is missing or garbled"));
      }
      const famOpts = activeCase.round_number === 2 ? ENUMS.familiarity_r2 : ENUMS.familiarity_r1;
      box.appendChild(makeRadioGroup(
        "Familiarity / Recognition",
        "familiarity",
        famOpts,
        draft.familiarity,
        (v) => { draft.familiarity = v; },
        "Record honest recognition from memory only — do not search for the poem, author, or title."
      ));
    } else if (currentStep === 2) {
      box.appendChild(makeStepIntro("Step 2: Decide whether the poem body contains any specifically avian imagery, bird voice, behavior, legendary bird, or bird-related expression."));
      box.appendChild(makeRadioGroup(
        "Is an avian motif present in the poem body?",
        "presence",
        ENUMS.presence,
        draft.presence,
        (v) => {
          const prev = draft.presence;
          draft.presence = v;
          if (v !== "uncertain") draft.presence_uncertainty = [];
          applyPresenceTransition(prev, v);
          renderStepNav();
          renderCurrentStep();
        },
        "Present requires at least one exact evidence span from the poem. Absent requires Complete coverage and excludes non-avian homographs (e.g., mechanical crane, building wing, paper kite) and generic wings ('wings of hope')."
      ));
      if (draft.presence === "uncertain") {
        box.appendChild(makeCheckboxGroup(
          "Why is presence uncertain? (Select all that apply)",
          ENUMS.presence_uncertainty,
          draft.presence_uncertainty,
          (v) => { draft.presence_uncertainty = v; }
        ));
        box.appendChild(makeTextField("Optional presence note", draft.presence_note, (v) => { draft.presence_note = v; }, false, "", "Explain the competing or unclear reading"));
      }
    } else if (currentStep === 3) {
      if (draft.presence === "absent") {
        box.appendChild(makeStepIntro("Presence is Absent — bird occurrences are Not applicable. Continue to Step 4 to record the poem's independent themes."));
        return;
      }
      box.appendChild(makeStepIntro("Step 3: Classify how birds are represented across the poem as a whole, then log each specific bird occurrence below with its saved poem quote(s)."));
      box.appendChild(makeRadioGroup(
        "Overall poem-level representation (summary across the whole poem)",
        "rep",
        ENUMS.representation,
        draft.representation,
        (v) => { draft.representation = v; },
        "How does the poem as a whole represent birds? (Individual passages are classified separately inside each Occurrence card below.)",
        null,
        [
          ["Literal:", "A bird actually exists in the poem's scene or world (including fables, dreams, or metamorphosis). Symbolic meaning, personification, or speaking to the bird does NOT make it figurative (e.g., “O nightingale, thy sorrow breaks my heart” is Literal)."],
          ["Figurative:", "Bird wording is used as a nonliteral metaphor, simile, or human-directed idiom with no actual bird in the scene (e.g., “Her thoughts were caged larks”; “He was a night owl”)."],
          ["Mixed:", "The poem contains separate textual evidence of BOTH a literal bird in the scene AND a figurative bird comparison or idiom."],
        ]
      ));
      const addBtn = document.createElement("button");
      addBtn.type = "button";
      addBtn.className = "btn-primary";
      addBtn.textContent = "+ Add Avian Occurrence";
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
        card.appendChild(makeEvidenceSelector(`Evidence spans for ${occ.id}`, occ.evidence_ids, (v) => { occ.evidence_ids = v; }));
        card.appendChild(makeTextField(
          "Bird or expression name",
          occ.entity,
          (v) => { occ.entity = v; },
          false,
          "Use the narrowest name supported by the poem body (e.g., skylark, generic bird, phoenix, night owl).",
          "e.g., skylark, generic bird, phoenix"
        ));
        card.appendChild(makeRadioGroup("How is it established in the body?", `occ_orig_${idx}`, ENUMS.origin, occ.origin, (v) => { occ.origin = v; }, "Explicit in body means a direct bird word or bird idiom appears; Implicit in body means a bird is established from combined clues without naming one."));
        card.appendChild(makeCheckboxGroup("What avian elements appear? (Select all that apply)", ENUMS.subtypes, occ.subtypes, (v) => { occ.subtypes = v; }, "Use 'Named species or bird group' only for biological taxa (not legendary birds like phoenix)."));
        card.appendChild(makeRadioGroup(
          "Local representation for this occurrence",
          `occ_rep_${idx}`,
          ENUMS.representation,
          occ.representation,
          (v) => { occ.representation = v; },
          "Classify ONLY this specific occurrence (not the rest of the poem): is THIS passage depicting a real bird in the scene (Literal), a nonliteral metaphor/idiom (Figurative), or both together (Mixed)? Remember: symbolic meaning alone still counts as Literal."
        ));
        card.appendChild(makeCheckboxGroup("Vocal status for this occurrence", ENUMS.voice, occ.voice, (v) => { occ.voice = v; }, "Choose Not applicable alone if no bird creature or sonic scene is depicted (e.g., a human-directed idiom).", null, "not_applicable"));
        card.appendChild(makeRadioGroup(
          "Avian imagery salience (how vivid the bird image feels)",
          `occ_sal_${idx}`,
          ENUMS.salience,
          occ.avian_imagery_salience,
          (v) => { occ.avian_imagery_salience = v; },
          "Applies to figurative or idiomatic expressions — how strongly do actual bird qualities remain alive in the wording?",
          { not_applicable: "Not applicable (plain literal bird)" },
          [
            ["Active bird imagery:", "Bird qualities are vivid and felt in context (e.g., “with a hawk's cold stoop”)."],
            ["Attenuated / faint bird imagery:", "Conventional or faded idiom where bird traits are weak (e.g., “a night owl” for a late-night reader)."],
            ["Unclear:", "Figurative/idiomatic use where bird vividness cannot be told clearly."],
            ["Not applicable:", "Always choose this for a plain literal bird in the scene."],
          ]
        ));
        box.appendChild(card);
      });
    } else if (currentStep === 4) {
      box.appendChild(makeStepIntro("Step 4: Identify the poem's broader literary themes independently of whether a bird appears, then explain how (or if) the avian motif connects to each theme."));
      box.appendChild(makeGuideList([
        ["What counts as a Theme:", "A broader emotional, human, philosophical, social, or aesthetic concern the poem develops — written as a short 2–5 word phrase in your own words (e.g., “grief and memory”, “longing for liberty”, “solitude in winter”). Do not just name a bird or summarize plot."],
        ["Why assess Themes even when Bird is Absent:", "Recording themes for every poem prevents forcing bird links and lets us distinguish poems where birds carry a theme from poems where birds are merely background or absent."],
        ["Evidence spans:", "First highlight lines in the poem that establish the theme itself; if the bird connects to that theme, also select the lines showing that connection."],
      ]));
      box.appendChild(makeRadioGroup(
        "Are one or more literary themes supported by the poem body?",
        "theme_state",
        ENUMS.theme_state,
        draft.theme_state,
        (v) => { draft.theme_state = v; if (v === "none_supported") draft.themes = []; renderCurrentStep(); },
        "Choose 'One or more themes supported' for most complete poems. Under Partial or Uncertain coverage, never choose 'No clear theme supported' (choose Uncertain instead).",
        { supported: "One or more themes supported" }
      ));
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
          card.appendChild(makeTextField(
            "Theme phrase (2–5 words in your own words)",
            th.label,
            (v) => { th.label = v; },
            false,
            "Name the broader concern of the poem (not the bird itself).",
            "e.g., grief and seasonal change, solitary devotion, fleeting youth"
          ));
          card.appendChild(makeEvidenceSelector("Evidence spans establishing this theme in the poem", th.evidence_ids, (v) => { th.evidence_ids = v; }));
          card.appendChild(makeRadioGroup(
            "How does the bird motif relate to this theme?",
            `th_rel_${idx}`,
            ENUMS.relationship,
            th.relationship,
            (v) => { th.relationship = v; renderCurrentStep(); },
            "Judge how strongly the avian imagery participates in THIS theme (choose Not applicable when Avian Presence is Absent).",
            null,
            [
              ["Direct:", "The bird imagery directly expresses, embodies, or turns this theme (e.g., a caged bird directly carries the theme of captivity)."],
              ["Contextual:", "The bird belongs to the setting or mood framing this theme without directly carrying it (e.g., a winter wren sets a bleak backdrop for hardship)."],
              ["Incidental:", "A bird mention or passing idiom touches this theme only lightly or tangentially."],
              ["None:", "A bird appears elsewhere in the poem, but has no connection to this theme (Complete coverage only)."],
              ["Uncertain / Not applicable:", "Use Uncertain if the link is ambiguous or text is incomplete; use Not applicable when Avian Presence is Absent."],
            ]
          ));
          if (["direct", "contextual", "uncertain"].includes(th.relationship)) {
            card.appendChild(makeEvidenceSelector("Evidence spans showing how the bird links to this theme", th.relationship_evidence_ids, (v) => { th.relationship_evidence_ids = v; }));
            card.appendChild(makeTextField("One-sentence explanation of the bird–theme link", th.relationship_rationale, (v) => { th.relationship_rationale = v; }, true, "State briefly how the bird imagery connects to this theme.", "e.g., The departing swallow directly carries the speaker's grief over lost companionship."));
          }
          box.appendChild(card);
        });
      }
    } else if (currentStep === 5) {
      if (draft.presence === "absent") {
        box.appendChild(makeStepIntro("Presence is Absent — motif functions and centrality are Not applicable."));
        return;
      }
      box.appendChild(makeStepIntro("Step 5: Describe in your own words what the bird imagery does in the poem BEFORE evaluating the four study frames (F1–F4), then judge its overall structural centrality."));
      box.appendChild(makeGuideList([
        ["Literary Functions (own words first):", "Explain what work the bird imagery actually performs in the poem (e.g., “contrasts natural joy with human grief”, “establishes dawn pastoral setting”, “voices poetic longing”). Record shifting or conflicting functions separately."],
        ["Function vs. Mechanism vs. Roles:", "Function is what the bird achieves literarily; Mechanism is the rhetorical device used (apostrophe, simile, onomatopoeia, rhyme contrast); Roles classify whether that function is Descriptive (setting/detail), Thematic (carries ideas/feeling), Symbolic (stands for broader meaning), Formal (meaningful link to sound, meter, refrain, or poem structure), or Other."],
        ["Plausible Alternative & Uncertainty:", "Record whether a credible alternative reading exists (e.g., purely literal/descriptive, routine ornament, or a specific competing interpretation) and any reasons for uncertainty — do not invent alternatives if none genuinely apply."],
      ]));
      const addBtn = document.createElement("button");
      addBtn.type = "button";
      addBtn.className = "btn-primary";
      addBtn.textContent = "+ Add Literary Function";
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
        card.appendChild(makeTextField("What does the bird imagery do? (2–5 words)", fn.label, (v) => { fn.label = v; }, false, "Describe the literary work of the bird image in your own words before seeing F1–F4.", "e.g., contrasts natural joy with human grief"));
        card.appendChild(makeRadioGroup("Judgment on this function", `fn_disp_${idx}`, ENUMS.disposition, fn.disposition, (v) => { fn.disposition = v; }, "Supported: backed by exact poem evidence. Uncertain: plausible but unresolved. Rejected: considered and ruled out."));
        card.appendChild(makeCheckboxGroup("Literary roles (Select all that apply)", ENUMS.roles, fn.roles, (v) => { fn.roles = v; }, "Descriptive: scene or sensory detail. Thematic: develops a poem concern. Symbolic: carries broader meaning. Formal: explicit evidence of a meaningful link to sound, meter, refrain, or structure."));
        card.appendChild(makeEvidenceSelector("Supporting evidence spans", fn.evidence_ids, (v) => { fn.evidence_ids = v; }));
        card.appendChild(makeTextField("Concise rationale (one sentence)", fn.rationale, (v) => { fn.rationale = v; }, true, "", "Explain briefly why the cited lines support this function."));
        card.appendChild(makeTextField("Optional rhetorical mechanism", fn.mechanism, (v) => { fn.mechanism = v; }, false, "How the poem achieves this function rhetorically (kept distinct from the literary function itself).", "e.g., apostrophe, simile, onomatopoeia, stanza contrast"));
        card.appendChild(makeRadioGroup("Is there a plausible alternative reading?", `fn_alt_${idx}`, ENUMS.alternative_kind, fn.alternative_kind, (v) => { fn.alternative_kind = v; renderCurrentStep(); }, "Choose None identified if no competing reading is plausible; do not manufacture alternatives."));
        if (fn.alternative_kind === "specific_competing") {
          card.appendChild(makeTextField("Describe the competing reading", fn.alternative_note, (v) => { fn.alternative_note = v; }, true));
        }
        card.appendChild(makeCheckboxGroup("Sources of uncertainty (choose 'None identified' alone if none)", ENUMS.uncertainty_reasons, fn.uncertainty_reasons, (v) => { fn.uncertainty_reasons = v; }, "", null, "none_identified"));
        box.appendChild(card);
      });
      box.appendChild(makeRadioGroup(
        "Global centrality (whole-poem structural importance)",
        "centrality",
        ENUMS.centrality,
        draft.centrality,
        (v) => { draft.centrality = v; },
        "Centrality measures how essential the bird imagery is to the poem's overall design — distinct from word count, recurrence, or whether a species is named.",
        null,
        [
          ["Secondary:", "A local detail, passing comparison, or brief seasonal/atmospheric touch; removing the bird would leave the poem's principal design substantially intact."],
          ["Significant:", "Materially supports, deepens, contrasts, or turns an important thematic, affective, symbolic, narrative, or formal strand, without governing the entire poem alone."],
          ["Organizing:", "Governs the poem's principal development — via sustained focus, a decisive concluding or retrospective turn, a transformative sequence of functions, or decisive emotional organization."],
          ["Uncertain:", "Incomplete coverage (Partial/Uncertain) or genuinely balanced competing readings of centrality."],
          ["Not applicable:", "Only when Avian Presence is Absent."],
        ]
      ));
      box.appendChild(makeEvidenceSelector("Evidence spans supporting centrality", draft.centrality_evidence_ids, (v) => { draft.centrality_evidence_ids = v; }));
      box.appendChild(makeTextField("Centrality rationale (one concise sentence)", draft.centrality_rationale, (v) => { draft.centrality_rationale = v; }, true, "", "Explain why the avian motif is secondary, significant, or organizing."));
    } else if (currentStep === 6) {
      if (draft.presence === "absent") {
        box.appendChild(makeStepIntro("Presence is Absent — all four study frames are Not applicable."));
        return;
      }
      box.appendChild(makeStepIntro("Step 6: Evaluate each of the four study frames independently. A bird poem may support 0, 1, or several frames — never force a frame."));
      box.appendChild(makeGuideList([
        ["Supported:", "Exact poem evidence shows the bird imagery actively participates in this frame (select evidence span(s) and write a one-sentence rationale)."],
        ["Not supported:", "Coverage is Complete and a bird is Present, and the bird imagery genuinely does NOT develop this frame (e.g., a passing sparrow does not engage Poetic Voice). Never use Not supported when Coverage is Partial or Uncertain."],
        ["Uncertain:", "A plausible link to this frame cannot be resolved from the poem body alone, OR Coverage is Partial/Uncertain (so you cannot rule the frame out), OR Avian Presence itself is Uncertain."],
        ["Not applicable (vs. Not supported):", "Use Not applicable ONLY when Avian Presence is Absent (or Uncertain with no evaluable avian context). Do NOT choose Not applicable simply because a bird poem does not touch that frame — when a bird IS present in a complete poem and a frame does not fit, choose Not supported."],
      ]));
      draft.frames.forEach((fr) => {
        const info = FRAME_INFO[fr.id];
        const card = document.createElement("div");
        card.className = "card";
        card.appendChild(makeRadioGroup(
          info.title,
          `frame_${fr.id}`,
          ENUMS.frame_disposition,
          fr.disposition,
          (v) => {
            fr.disposition = v;
            if (v !== "supported") {
              fr.evidence_ids = [];
              fr.rationale = "";
            }
            renderCurrentStep();
          },
          info.hint
        ));
        if (fr.disposition === "supported") {
          card.appendChild(makeEvidenceSelector(`${fr.id} supporting evidence spans`, fr.evidence_ids, (v) => { fr.evidence_ids = v; }));
          card.appendChild(makeTextField(`${fr.id} rationale (one concise sentence)`, fr.rationale, (v) => { fr.rationale = v; }, true, "", "Explain how the cited lines support this frame."));
        }
        box.appendChild(card);
      });
    } else if (currentStep === 7) {
      if (draft.presence === "absent") {
        box.appendChild(makeStepIntro("Presence is Absent — vocal status and extent are Not applicable."));
        return;
      }
      box.appendChild(makeStepIntro("Step 7: Summarize how bird sound (or explicit avian silence) appears across the poem, and how widely avian imagery spans the text."));
      box.appendChild(makeCheckboxGroup(
        "Poem-level vocal status (Select all that apply)",
        ENUMS.voice,
        draft.voice,
        (v) => { draft.voice = v; },
        "Select Not applicable alone ONLY when no avian creature or sonic scene appears anywhere in the poem (e.g., an attenuated idiom like 'night owl').",
        null,
        "not_applicable"
      ));
      box.appendChild(makeRadioGroup(
        "How widely does avian imagery appear across the poem (Extent)?",
        "extent",
        ENUMS.extent,
        draft.extent,
        (v) => { draft.extent = v; },
        "Extent tracks textual spread (distinct from interpretive centrality). Under Partial or Uncertain coverage, choose Uncertain."
      ));
    } else if (currentStep === 8) {
      if (draft.presence === "absent") {
        box.appendChild(makeStepIntro("Presence is Absent — no language or culture candidates apply."));
        return;
      }
      box.appendChild(makeStepIntro("Step 8 (Optional): Flag any notable bird-related idiom, proverb, fixed phrase, or traditional-seeming literary image for later historical verification. Do not assert historical origins here — historical status is always recorded as Deferred."));
      const addBtn = document.createElement("button");
      addBtn.type = "button";
      addBtn.className = "btn-primary";
      addBtn.textContent = "+ Add Language or Culture Candidate";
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
        card.innerHTML = `<div class="card-header"><strong>Candidate ${idx + 1} (Historical status: Deferred)</strong></div>`;
        const del = document.createElement("button");
        del.type = "button";
        del.className = "btn-danger";
        del.textContent = "Remove";
        del.addEventListener("click", () => { draft.language_candidates.splice(idx, 1); renderCurrentStep(); });
        card.querySelector(".card-header").appendChild(del);
        card.appendChild(makeEvidenceSelector("Evidence spans for this phrase", cand.evidence_ids, (v) => { cand.evidence_ids = v; }));
        card.appendChild(makeTextField("Phrase or expression", cand.candidate_form, (v) => { cand.candidate_form = v; }, false, "", "e.g., swan song, feather his nest, Philomel"));
        card.appendChild(makeRadioGroup("Candidate type", `lc_type_${idx}`, ENUMS.candidate_type, cand.candidate_type, (v) => { cand.candidate_type = v; }));
        card.appendChild(makeRadioGroup("Avian imagery salience in context", `lc_sal_${idx}`, ENUMS.salience, cand.avian_imagery_salience, (v) => { cand.avian_imagery_salience = v; }));
        card.appendChild(makeTextField("Local sense in this poem (no external historical claims)", cand.local_sense_note, (v) => { cand.local_sense_note = v; }, true, "", "Describe what the phrase means locally in this poem."));
        box.appendChild(card);
      });
    } else if (currentStep === 9) {
      box.appendChild(makeStepIntro("Step 9: Review your assessment summary below, add optional confidence or notes, then click “Validate & Lock Assessment” when ready."));
      box.appendChild(makeRadioGroup(
        "Optional overall confidence (subjective self-check, not a probability)",
        "confidence",
        ENUMS.confidence,
        draft.confidence || "",
        (v) => { draft.confidence = v; }
      ));
      box.appendChild(makeTextField("Optional general notes", draft.notes, (v) => { draft.notes = v; }, true, "", "Note any boundary difficulty or codebook question for pilot review."));
      box.appendChild(renderSummaryReview());

      const details = document.createElement("details");
      details.className = "raw-json";
      const sum = document.createElement("summary");
      sum.textContent = "Inspect raw canonical JSON record";
      const pre = document.createElement("pre");
      pre.className = "card";
      pre.style.maxHeight = "240px";
      pre.style.overflow = "auto";
      pre.textContent = JSON.stringify(draft, null, 2);
      details.appendChild(sum);
      details.appendChild(pre);
      box.appendChild(details);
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
      showErrors([res.data.error || "Save failed"], "Could not save draft:");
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
    pill.textContent = `${labelFor(appState.mode)} · ${labelFor(appState.stage)} · Round 1: ${appState.round1_locked}/${appState.round1_total}` +
      (appState.has_round2 ? ` · Round 2: ${appState.round2_locked}/${appState.round2_total}` : "");
    el("btn-export").hidden = !(appState.stage === "complete" || appState.mode === "practice");

    const sel = el("case-select");
    const prevVal = sel.value;
    sel.innerHTML = "";
    let firstOpen = null;
    for (const c of appState.cases || []) {
      const opt = document.createElement("option");
      opt.value = c.case_alias;
      opt.textContent = `#${c.position} ${c.case_alias} (${labelFor(c.status)})`;
      opt.disabled = c.status === "locked";
      if (!firstOpen && c.status !== "locked") firstOpen = c.case_alias;
      sel.appendChild(opt);
    }
    if (appState.stage === "waiting_delay" || appState.stage === "complete") {
      activeCase = null;
      draft = null;
      el("case-alias-display").textContent = "—";
      el("ev-count").textContent = "0";
      el("evidence-list").innerHTML = "";
      el("step-nav").innerHTML = "";
      el("step-container").innerHTML = "";
      el("btn-prev").hidden = true;
      el("btn-next").hidden = true;
      el("btn-lock").hidden = true;
      el("poem-body").textContent = appState.stage === "waiting_delay"
        ? `Round 1 sealed. Delayed Round 2 unlocks at ${appState.round2_unlock_at}.`
        : "All active rounds are locked and sealed. You may download the masked export above.";
    } else if (loadNextOpen && firstOpen) {
      el("btn-prev").hidden = false;
      sel.value = firstOpen;
      await loadCase(firstOpen);
    } else if (prevVal) {
      sel.value = prevVal;
    }
  }

  async function loadGlossary() {
    const g = await apiGet("/glossary.json");
    const body = el("glossary-body");
    body.innerHTML = "";
    const rem = document.createElement("p");
    rem.className = "step-intro";
    rem.textContent = g.masking_reminder;
    body.appendChild(rem);

    for (const sec of g.sections) {
      const h = document.createElement("h2");
      h.textContent = sec.title;
      body.appendChild(h);
      const dl = document.createElement("dl");
      for (const item of sec.items) {
        const dt = document.createElement("dt");
        const strong = document.createElement("strong");
        strong.textContent = item.term;
        dt.appendChild(strong);
        const dd = document.createElement("dd");
        const defP = document.createElement("div");
        defP.textContent = item.definition;
        dd.appendChild(defP);
        if (Array.isArray(item.examples) && item.examples.length) {
          const ul = document.createElement("ul");
          ul.className = "glossary-examples";
          for (const ex of item.examples) {
            const li = document.createElement("li");
            li.textContent = ex;
            ul.appendChild(li);
          }
          dd.appendChild(ul);
        }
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
    const nextActiveStep = (dir) => {
      const skipped = draft && draft.presence === "absent" ? new Set([3, 5, 6, 7, 8]) : new Set();
      let s = currentStep + dir;
      while (s >= 1 && s <= 9 && skipped.has(s)) s += dir;
      if (s >= 1 && s <= 9) {
        currentStep = s;
        renderStepNav();
        renderCurrentStep();
      }
    };
    el("btn-prev").addEventListener("click", () => nextActiveStep(-1));
    el("btn-next").addEventListener("click", () => nextActiveStep(1));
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
