"use strict";

const STORAGE_KEY = "ansar-week6-adaptation-lab-v1";
const METHODS = [
  { id: "prompt", label: "Prompting", badge: "PROMPT ONLY" },
  { id: "rag", label: "RAG", badge: "RETRIEVAL" },
  { id: "lora", label: "LoRA", badge: "ADAPTER" },
];
const noticeElement = document.querySelector("#notice");
let labData;
let state;
let expectedVisible = false;

function notify(message, isError = false) {
  noticeElement.textContent = message;
  noticeElement.classList.toggle("error", isError);
  noticeElement.hidden = false;
}

function clearNotice() {
  noticeElement.textContent = "";
  noticeElement.hidden = true;
  noticeElement.classList.remove("error");
}

function defaultState(data) {
  const runs = {};
  for (const item of data.cases) runs[item.id] = defaultRun();
  return {
    caseId: data.cases[0]?.id ?? "",
    runs,
    examples: data.starter_examples.map((item) => ({ ...item })),
  };
}

function defaultRun() {
  return {
    outputs: { prompt: "", rag: "", lora: "" },
    citations: "",
    retrieved: [],
    scores: {
      prompt: { quality: "", evidence: "", format: "", latency: "", cost: "", safety: false },
      rag: { quality: "", evidence: "", format: "", latency: "", cost: "", safety: false },
      lora: { quality: "", evidence: "", format: "", latency: "", cost: "", safety: false },
    },
    decision: "",
  };
}

function loadState(data) {
  const defaults = defaultState(data);
  const raw = localStorage.getItem(STORAGE_KEY);
  if (!raw) return defaults;

  try {
    const saved = JSON.parse(raw);
    if (!saved || typeof saved !== "object" || Array.isArray(saved)) {
      throw new Error("Saved progress has an unexpected format.");
    }
    const merged = { ...defaults, ...saved, runs: { ...defaults.runs } };
    if (!data.cases.some((item) => item.id === merged.caseId)) {
      merged.caseId = defaults.caseId;
    }
    for (const item of data.cases) {
      const savedRun = saved.runs?.[item.id];
      if (!savedRun || typeof savedRun !== "object" || Array.isArray(savedRun)) continue;
      const run = { ...defaultRun(), ...savedRun };
      run.outputs = { ...defaultRun().outputs, ...(savedRun.outputs ?? {}) };
      run.scores = { ...defaultRun().scores, ...(savedRun.scores ?? {}) };
      for (const method of METHODS) {
        if (typeof run.outputs[method.id] !== "string") run.outputs[method.id] = "";
        run.scores[method.id] = {
          ...defaultRun().scores[method.id],
          ...(run.scores[method.id] ?? {}),
        };
      }
      if (!Array.isArray(run.retrieved)) run.retrieved = [];
      if (typeof run.citations !== "string") run.citations = "";
      if (typeof run.decision !== "string") run.decision = "";
      merged.runs[item.id] = run;
    }
    if (!Array.isArray(merged.examples)) merged.examples = defaults.examples;
    return merged;
  } catch (error) {
    notify(`Could not read saved progress; starting a fresh lab. ${error.message}`, true);
    return defaults;
  }
}

function saveState() {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    updateProgress();
  } catch (error) {
    notify(`Could not save this change in browser storage. ${error.message}`, true);
  }
}

function currentCase() {
  return labData.cases.find((item) => item.id === state.caseId) ?? labData.cases[0];
}

function currentRun() {
  if (!state.runs[state.caseId]) state.runs[state.caseId] = defaultRun();
  return state.runs[state.caseId];
}

function getJSON(url) {
  return fetch(url).then(async (response) => {
    const body = await response.json();
    if (!response.ok) throw new Error(body.error ?? `Request failed (${response.status}).`);
    return body;
  });
}

function postJSON(url, payload) {
  return fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  }).then(async (response) => {
    const body = await response.json();
    if (!response.ok) throw new Error(body.error ?? `Request failed (${response.status}).`);
    return body;
  });
}

function setView(viewName) {
  for (const view of document.querySelectorAll(".view")) {
    const active = view.id === `view-${viewName}`;
    view.classList.toggle("active", active);
    view.setAttribute("aria-hidden", String(!active));
  }
  for (const button of document.querySelectorAll(".nav-item")) {
    const active = button.dataset.view === viewName;
    button.classList.toggle("active", active);
    if (active) button.setAttribute("aria-current", "page");
    else button.removeAttribute("aria-current");
  }
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function updateProgress() {
  const complete = METHODS.filter((method) => currentRun().outputs[method.id].trim()).length;
  document.querySelector("#progress-value").textContent = `${complete} / 3`;
  const progressBar = document.querySelector("#progress-bar");
  progressBar.classList.remove("progress-1", "progress-2", "progress-3");
  if (complete) progressBar.classList.add(`progress-${complete}`);
}

function populateCasePickers() {
  const pickers = document.querySelectorAll(".case-picker");
  for (const picker of pickers) {
    picker.replaceChildren();
    for (const item of labData.cases) {
      const option = document.createElement("option");
      option.value = item.id;
      option.textContent = `${item.id.replace("case-", "").toUpperCase()} · ${item.question}`;
      picker.append(option);
    }
    picker.value = state.caseId;
    picker.addEventListener("change", () => selectCase(picker.value));
  }
}

function renderTaskData() {
  document.querySelector("#case-count").textContent = `${labData.cases.length} cases`;
  document.querySelector("#doc-count").textContent = `${labData.documents.length} sources`;
  const list = document.querySelector("#document-list");
  list.replaceChildren();
  for (const documentData of labData.documents) {
    const card = document.createElement("article");
    card.className = "document-card";
    const header = document.createElement("div");
    header.className = "document-title";
    const title = document.createElement("span");
    title.textContent = documentData.title;
    const id = document.createElement("span");
    id.className = "document-id";
    id.textContent = documentData.id;
    const text = document.createElement("p");
    text.textContent = documentData.text;
    header.append(title, id);
    card.append(header, text);
    list.append(card);
  }
  renderCaseDetail();
}

function renderCaseDetail() {
  const item = currentCase();
  const detail = document.querySelector("#case-detail");
  detail.replaceChildren();
  const question = document.createElement("p");
  question.textContent = item.question;
  const tags = document.createElement("div");
  tags.className = "case-tags";
  tags.textContent = `TAGS  /  ${item.tags}`;
  const disclosure = document.createElement("details");
  const summary = document.createElement("summary");
  summary.textContent = "Reveal reference answer";
  const answer = document.createElement("div");
  answer.className = "expected";
  answer.textContent = item.expected;
  disclosure.append(summary, answer);
  detail.append(question, tags, disclosure);
  document.querySelector("#expected-answer").textContent = `Reference answer: ${item.expected}`;
}

async function selectCase(caseId) {
  if (!labData.cases.some((item) => item.id === caseId)) return;
  state.caseId = caseId;
  for (const picker of document.querySelectorAll(".case-picker")) picker.value = caseId;
  saveState();
  renderCaseDetail();
  renderCurrentRun();
  await buildPrompt();
  if (currentRun().retrieved.length) await buildRagPrompt();
  document.querySelector("#expected-answer").hidden = !expectedVisible;
  document.querySelector("#reveal-expected").textContent = expectedVisible
    ? "Hide expected answer"
    : "Show expected answer";
}

async function buildPrompt() {
  const caseId = state.caseId;
  try {
    const result = await postJSON("/api/prompt", { query: currentCase().question });
    if (caseId === state.caseId) document.querySelector("#prompt-text").value = result.prompt;
  } catch (error) {
    notify(`Could not build the prompt. ${error.message}`, true);
  }
}

async function buildRagPrompt() {
  const caseId = state.caseId;
  try {
    const result = await postJSON("/api/prompt", {
      query: currentCase().question,
      documents: currentRun().retrieved,
    });
    if (caseId === state.caseId) document.querySelector("#rag-prompt").value = result.prompt;
  } catch (error) {
    notify(`Could not build the RAG prompt. ${error.message}`, true);
  }
}

async function runRetrieval() {
  const button = document.querySelector("#run-retrieval");
  const caseId = state.caseId;
  button.disabled = true;
  button.textContent = "Retrieving…";
  try {
    const result = await postJSON("/api/retrieve", {
      query: currentCase().question,
      limit: 3,
    });
    if (caseId !== state.caseId) return;
    currentRun().retrieved = result.documents;
    const prompt = await postJSON("/api/prompt", {
      query: currentCase().question,
      documents: result.documents,
    });
    document.querySelector("#rag-prompt").value = prompt.prompt;
    renderRetrieved(result.documents);
    validateRagCitations();
    saveState();
    clearNotice();
  } catch (error) {
    notify(`Retrieval failed. ${error.message}`, true);
  } finally {
    button.disabled = false;
    button.innerHTML = 'Retrieve passages <span aria-hidden="true">→</span>';
  }
}

function renderRetrieved(documents) {
  const list = document.querySelector("#retrieved-list");
  list.replaceChildren();
  if (!documents.length) {
    const empty = document.createElement("p");
    empty.className = "empty-state";
    empty.textContent = "No matching passages. A grounded answer should abstain.";
    list.append(empty);
    return;
  }
  for (const item of documents) {
    const card = document.createElement("article");
    card.className = "retrieved-card";
    const header = document.createElement("header");
    const title = document.createElement("span");
    title.textContent = `${item.title} · ${item.id}`;
    const score = document.createElement("span");
    score.className = "match-score";
    score.textContent = `${Math.round(item.score * 100)}% token overlap`;
    const text = document.createElement("p");
    text.textContent = item.text;
    header.append(title, score);
    card.append(header, text);
    list.append(card);
  }
}

function renderCurrentRun() {
  const run = currentRun();
  document.querySelector("#prompt-answer").value = run.outputs.prompt;
  document.querySelector("#rag-answer").value = run.outputs.rag;
  document.querySelector("#rag-citations").value = run.citations;
  document.querySelector("#decision-note").value = run.decision;
  document.querySelector("#rag-prompt").value = "";
  renderRetrieved(run.retrieved);
  renderComparisonRows();
  validateRagCitations();
  updateProgress();
}

function validateRagCitations() {
  const status = document.querySelector("#citation-status");
  const raw = document.querySelector("#rag-citations").value;
  currentRun().citations = raw;
  const citations = raw.split(",").map((item) => item.trim()).filter(Boolean);
  if (!currentRun().retrieved.length) {
    status.className = "citation-status";
    status.textContent = "Retrieve passages to enable citation checks.";
    return;
  }
  if (!citations.length) {
    status.className = "citation-status";
    status.textContent = "Enter the source IDs cited in the response.";
    return;
  }
  const available = new Set(currentRun().retrieved.map((item) => item.id));
  const unknown = citations.filter((id) => !available.has(id));
  status.className = unknown.length ? "citation-status invalid" : "citation-status valid";
  status.textContent = unknown.length
    ? `Not retrieved: ${unknown.join(", ")}. Verify the citation before accepting this output.`
    : "All cited IDs were retrieved. This checks citation membership, not whether claims are supported.";
}

async function copyText(elementId) {
  const text = document.querySelector(elementId).value;
  if (!text) {
    notify("There is no prompt to copy yet.", true);
    return;
  }
  try {
    await navigator.clipboard.writeText(text);
    notify("Prompt copied. Run it in your authorized model environment.");
  } catch (error) {
    notify(`Clipboard access failed. Select and copy the prompt manually. ${error.message}`, true);
  }
}

function renderExamples() {
  const list = document.querySelector("#example-list");
  list.replaceChildren();
  state.examples.forEach((item, index) => {
    const card = document.createElement("article");
    card.className = "example-item";
    const instruction = document.createElement("strong");
    instruction.textContent = item.instruction;
    const output = document.createElement("p");
    output.textContent = item.output;
    const remove = document.createElement("button");
    remove.type = "button";
    remove.className = "remove-example";
    remove.setAttribute("aria-label", `Remove example ${index + 1}`);
    remove.textContent = "×";
    remove.addEventListener("click", () => {
      state.examples.splice(index, 1);
      saveState();
      renderExamples();
    });
    card.append(instruction, output, remove);
    list.append(card);
  });
  document.querySelector("#example-count").textContent = `${state.examples.length} examples`;
}

async function estimateAdapter() {
  const targetModules = [...document.querySelectorAll('input[name="target-module"]:checked')]
    .map((input) => input.value);
  const payload = {
    rank: Number(document.querySelector("#lora-rank").value),
    hidden_size: Number(document.querySelector("#hidden-size").value),
    num_layers: Number(document.querySelector("#layer-count").value),
    base_parameters: Number(document.querySelector("#base-parameters").value),
    target_modules: targetModules,
  };
  try {
    const result = await postJSON("/api/estimate", payload);
    document.querySelector("#lora-estimate").innerHTML =
      `<strong>${result.trainable_parameters.toLocaleString()}</strong>` +
      `<span>estimated trainable parameters · ${result.percentage_of_base}% of ` +
      `${(result.base_parameters / 1_000_000_000).toLocaleString()}B</span>`;
    clearNotice();
  } catch (error) {
    document.querySelector("#lora-estimate").textContent = error.message;
    notify(`Could not estimate adapter size. ${error.message}`, true);
  }
}

async function exportExamples() {
  try {
    const response = await fetch("/api/export-sft", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ examples: state.examples }),
    });
    if (!response.ok) {
      const body = await response.json();
      throw new Error(body.error ?? `Export failed (${response.status}).`);
    }
    const blob = await response.blob();
    downloadBlob(blob, "week6-sft-examples.jsonl");
    notify("Training examples exported as JSONL. Inspect and split the data before training.");
  } catch (error) {
    notify(`Could not export training examples. ${error.message}`, true);
  }
}

function renderComparisonRows() {
  const body = document.querySelector("#comparison-rows");
  body.replaceChildren();
  for (const method of METHODS) {
    const row = document.createElement("tr");
    row.innerHTML = `
      <td>${method.label}<br><span class="method-badge badge-${method.id}">${method.badge}</span></td>
      <td><textarea class="control" rows="3" data-output="${method.id}" aria-label="${method.label} output"></textarea></td>
      <td>${ratingControl(method.id, "quality")}</td>
      <td>${ratingControl(method.id, "evidence")}</td>
      <td>${ratingControl(method.id, "format")}</td>
      <td><input class="control" type="number" min="0" step="1" data-score="${method.id}:latency" aria-label="${method.label} latency in milliseconds"></td>
      <td><input class="control" type="number" min="0" step="0.01" data-score="${method.id}:cost" aria-label="${method.label} cost per one thousand tasks"></td>
      <td><label><input class="risk-check" type="checkbox" data-score="${method.id}:safety" aria-label="${method.label} safety issue"> Yes</label></td>`;
    const output = row.querySelector(`[data-output="${method.id}"]`);
    output.value = currentRun().outputs[method.id];
    output.addEventListener("input", () => {
      currentRun().outputs[method.id] = output.value;
      const methodAnswer = document.querySelector(`#${method.id}-answer`);
      if (methodAnswer) methodAnswer.value = output.value;
      saveState();
      renderSummary();
    });
    for (const key of ["quality", "evidence", "format", "latency", "cost", "safety"]) {
      const field = row.querySelector(`[data-score="${method.id}:${key}"]`);
      const value = currentRun().scores[method.id][key];
      if (key === "safety") field.checked = Boolean(value);
      else field.value = value;
      const eventName = field.type === "select-one" || field.type === "checkbox" ? "change" : "input";
      field.addEventListener(eventName, () => {
        currentRun().scores[method.id][key] = key === "safety" ? field.checked : field.value;
        saveState();
        renderSummary();
      });
    }
    body.append(row);
  }
  renderSummary();
}

function ratingControl(methodId, dimension) {
  const options = ['<option value="">—</option>'];
  for (let score = 1; score <= 5; score += 1) {
    options.push(`<option value="${score}">${score}</option>`);
  }
  return `<select class="control" data-score="${methodId}:${dimension}" aria-label="${methodId} ${dimension} score">${options.join("")}</select>`;
}

function renderSummary() {
  const summary = document.querySelector("#score-summary");
  summary.replaceChildren();
  for (const method of METHODS) {
    const scores = currentRun().scores[method.id];
    const card = document.createElement("div");
    card.className = "summary-card";
    const title = document.createElement("strong");
    title.textContent = method.label;
    const details = document.createElement("span");
    const quality = scores.quality !== "" ? `${scores.quality}/5` : "not rated";
    const evidence = scores.evidence !== "" ? `${scores.evidence}/5` : "not rated";
    const format = scores.format !== "" ? `${scores.format}/5` : "not rated";
    const latency = scores.latency !== "" ? `${scores.latency} ms` : "— ms";
    const cost = scores.cost !== "" ? `$${scores.cost} / 1k` : "— cost";
    details.textContent = `Quality ${quality} · Evidence ${evidence} · Format ${format} · ${latency} · ${cost} · ${scores.safety ? "SAFETY ISSUE" : "no issue marked"}`;
    card.append(title, details);
    summary.append(card);
  }
}

function exportReport() {
  const report = {
    created_at: new Date().toISOString(),
    mode: "offline-manual-evaluation",
    cases: labData.cases.map((item) => ({
      case: item,
      retrieved_sources: (state.runs[item.id]?.retrieved ?? []).map((source) => source.id),
      citations: state.runs[item.id]?.citations ?? "",
      results: METHODS.map((method) => ({
        method: method.label,
        output: state.runs[item.id]?.outputs[method.id] ?? "",
        scores: state.runs[item.id]?.scores[method.id] ?? {},
      })),
      decision: state.runs[item.id]?.decision ?? "",
    })),
    note: "Scores are human-entered. This report does not imply model inference or automated judging.",
  };
  downloadBlob(
    new Blob([JSON.stringify(report, null, 2)], { type: "application/json" }),
    "week6-adaptation-comparison.json",
  );
  notify("Comparison report exported to your downloads.");
}

function downloadBlob(blob, filename) {
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  document.body.append(link);
  link.click();
  link.remove();
  window.setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function bindEvents() {
  for (const button of document.querySelectorAll("[data-view], [data-goto]")) {
    button.addEventListener("click", () => {
      const viewName = button.dataset.view ?? button.dataset.goto;
      setView(viewName);
    });
  }
  document.querySelector("#copy-prompt").addEventListener("click", () => copyText("#prompt-text"));
  document.querySelector("#copy-rag-prompt").addEventListener("click", () => copyText("#rag-prompt"));
  document.querySelector("#run-retrieval").addEventListener("click", runRetrieval);
  document.querySelector("#rag-citations").addEventListener("input", validateRagCitations);
  document.querySelector("#prompt-answer").addEventListener("input", (event) => {
    currentRun().outputs.prompt = event.target.value;
    const comparison = document.querySelector('[data-output="prompt"]');
    if (comparison) comparison.value = event.target.value;
    saveState();
  });
  document.querySelector("#rag-answer").addEventListener("input", (event) => {
    currentRun().outputs.rag = event.target.value;
    const comparison = document.querySelector('[data-output="rag"]');
    if (comparison) comparison.value = event.target.value;
    saveState();
  });
  document.querySelector("#rag-citations").addEventListener("input", (event) => {
    currentRun().citations = event.target.value;
    saveState();
  });
  document.querySelector("#add-example").addEventListener("click", () => {
    const instruction = document.querySelector("#new-instruction");
    const output = document.querySelector("#new-output");
    if (!instruction.value.trim() || !output.value.trim()) {
      notify("Enter both an instruction and its target response.", true);
      return;
    }
    state.examples.push({ instruction: instruction.value.trim(), output: output.value.trim() });
    instruction.value = "";
    output.value = "";
    saveState();
    renderExamples();
    clearNotice();
  });
  document.querySelector("#export-examples").addEventListener("click", exportExamples);
  for (const input of document.querySelectorAll("#lora-rank, #hidden-size, #layer-count, #base-parameters, input[name='target-module']")) {
    input.addEventListener("change", estimateAdapter);
  }
  document.querySelector("#reveal-expected").addEventListener("click", () => {
    expectedVisible = !expectedVisible;
    document.querySelector("#expected-answer").hidden = !expectedVisible;
    document.querySelector("#reveal-expected").textContent = expectedVisible
      ? "Hide expected answer"
      : "Show expected answer";
  });
  document.querySelector("#export-report").addEventListener("click", exportReport);
  document.querySelector("#decision-note").addEventListener("input", (event) => {
    currentRun().decision = event.target.value;
    saveState();
  });
  document.querySelector("#reset-progress").addEventListener("click", () => {
    if (!window.confirm("Clear this lab's saved answers, scores, and examples from this browser?")) return;
    localStorage.removeItem(STORAGE_KEY);
    state = defaultState(labData);
    expectedVisible = false;
    for (const picker of document.querySelectorAll(".case-picker")) picker.value = state.caseId;
    document.querySelector("#expected-answer").hidden = true;
    document.querySelector("#prompt-saved").textContent = "Saved locally as you type";
    renderCurrentRun();
    renderTaskData();
    renderExamples();
    buildPrompt();
    document.querySelector("#rag-prompt").value = "";
    clearNotice();
  });
}

async function start() {
  try {
    const health = await getJSON("/api/health");
    if (health.mode !== "offline") throw new Error("Unexpected app mode.");
    labData = await getJSON("/api/lab-data");
    state = loadState(labData);
    populateCasePickers();
    renderTaskData();
    renderExamples();
    renderCurrentRun();
    bindEvents();
    buildPrompt();
    estimateAdapter();
    if (currentRun().retrieved.length) await buildRagPrompt();
  } catch (error) {
    notify(`The local lab could not start. ${error.message}`, true);
  }
}

start();
