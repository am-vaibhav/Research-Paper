// CropSpot — Few-shot crop-disease scanner (PWA)
// Two modes:
//   • Quick scan      — classify a query image against expert-curated
//                       prototypes shipped in mobile/prototypes.json.
//                       Target user: farmer. Zero setup.
//   • Custom classes  — user creates classes at runtime, uploads 3+ support
//                       photos per class, app builds prototypes, then
//                       classifies a query. Target user: expert adding a
//                       new or rare disease to the catalog.
// Both modes share the same ONNX model, preprocessing, and classifier.

"use strict";

const MODEL_URL      = "model/crop_disease_model.onnx";
const PROTOTYPES_URL = "prototypes.json";
const IMG_SIZE       = 224;
const RESIZE_SHORT   = 256;
const MEAN           = [0.485, 0.456, 0.406];
const STD            = [0.229, 0.224, 0.225];

// ------------------------------------------------------------------
// Global state
// ------------------------------------------------------------------
const state = {
  session: null,             // ort.InferenceSession
  catalog: null,             // { classes: [{name, key, prototype:Float32Array}] }
  classes: [],               // Custom mode: user-added classes
  queryFile: null,           // Custom mode query
  queryEmbedding: null,
};
let classIdCounter = 0;

// ------------------------------------------------------------------
// Preprocess: HTMLImageElement -> Float32Array [1, 3, 224, 224]
// Matches torchvision eval_transform used by run_pipeline.py.
// ------------------------------------------------------------------
function preprocessImage(img) {
  const scale = RESIZE_SHORT / Math.min(img.width, img.height);
  const w = Math.round(img.width * scale);
  const h = Math.round(img.height * scale);

  const canvas = document.createElement("canvas");
  canvas.width = IMG_SIZE;
  canvas.height = IMG_SIZE;
  const ctx = canvas.getContext("2d", { willReadFrequently: true });
  const dx = (IMG_SIZE - w) / 2;
  const dy = (IMG_SIZE - h) / 2;
  ctx.drawImage(img, dx, dy, w, h);

  const { data } = ctx.getImageData(0, 0, IMG_SIZE, IMG_SIZE);
  const pixels = IMG_SIZE * IMG_SIZE;
  const chw = new Float32Array(3 * pixels);
  for (let i = 0; i < pixels; i++) {
    const r = data[4 * i    ] / 255;
    const g = data[4 * i + 1] / 255;
    const b = data[4 * i + 2] / 255;
    chw[              i] = (r - MEAN[0]) / STD[0];
    chw[    pixels + i]  = (g - MEAN[1]) / STD[1];
    chw[2 * pixels + i]  = (b - MEAN[2]) / STD[2];
  }
  return chw;
}

async function fileToImage(file) {
  const url = URL.createObjectURL(file);
  try {
    return await new Promise((resolve, reject) => {
      const img = new Image();
      img.onload  = () => resolve(img);
      img.onerror = reject;
      img.src = url;
    });
  } finally {
    URL.revokeObjectURL(url);
  }
}

async function embedFile(file) {
  const img = await fileToImage(file);
  const chw = preprocessImage(img);
  const tensor = new ort.Tensor("float32", chw, [1, 3, IMG_SIZE, IMG_SIZE]);
  const out = await state.session.run({ image: tensor });
  return Float32Array.from(out.embedding.data);
}

function computePrototype(embeddings) {
  const dim = embeddings[0].length;
  const proto = new Float32Array(dim);
  for (const e of embeddings) {
    for (let i = 0; i < dim; i++) proto[i] += e[i];
  }
  for (let i = 0; i < dim; i++) proto[i] /= embeddings.length;
  return proto;
}

function euclidean(a, b) {
  let s = 0;
  for (let i = 0; i < a.length; i++) {
    const d = a[i] - b[i];
    s += d * d;
  }
  return Math.sqrt(s);
}

function classifyAgainstPrototypes(queryEmb, items) {
  // items: [{name, prototype:Float32Array}]
  const dists = items.map(c => euclidean(queryEmb, c.prototype));
  const negs = dists.map(d => -d);
  const m = Math.max(...negs);
  const exps = negs.map(n => Math.exp(n - m));
  const sum = exps.reduce((a, b) => a + b);
  const probs = exps.map(e => e / sum);
  return items.map((c, i) => ({ name: c.name, prob: probs[i], distance: dists[i] }))
              .sort((a, b) => b.prob - a.prob);
}

function escapeHtml(s) {
  return s.replace(/[&<>"']/g, (ch) => (
    { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch]
  ));
}

// ------------------------------------------------------------------
// Init: load model + prototypes catalog in parallel
// ------------------------------------------------------------------
async function initModel() {
  const status = document.getElementById("model-status");
  status.textContent = "model: loading…";
  try {
    ort.env.wasm.numThreads = Math.min(navigator.hardwareConcurrency || 2, 4);
    ort.env.wasm.simd = true;
    state.session = await ort.InferenceSession.create(MODEL_URL, {
      executionProviders: ["wasm"],
    });
    status.textContent = "model: ready";
    status.classList.add("ok");
  } catch (e) {
    console.error(e);
    status.textContent = "model: failed";
    status.classList.add("err");
    alert("Could not load the ONNX model. Serve the app over HTTP(S), not " +
          "file://, and make sure mobile/model/crop_disease_model.onnx exists.\n\n" + e);
  }
}

async function loadCatalog() {
  const sizeEl = document.getElementById("quick-catalog-size");
  const statusEl = document.getElementById("quick-catalog-status");
  try {
    const res = await fetch(PROTOTYPES_URL);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const raw = await res.json();
    // Convert each prototype array to Float32Array for speed
    state.catalog = {
      ...raw,
      classes: raw.classes.map(c => ({
        key: c.key, name: c.name,
        prototype: Float32Array.from(c.prototype),
      })),
    };
    sizeEl.textContent = state.catalog.classes.length;
    statusEl.textContent =
      `Catalog from ${raw.model_source || "model"} · ${raw.num_support_per_class || "?"} support imgs/class · ${raw.backbone || "?"}`;
  } catch (e) {
    console.error(e);
    sizeEl.textContent = "0";
    statusEl.textContent =
      `Could not load ${PROTOTYPES_URL}: ${e}. Run scripts/build_prototypes.py to create it.`;
    statusEl.style.color = "var(--danger)";
  }
}

// ------------------------------------------------------------------
// Mode switching
// ------------------------------------------------------------------
function switchMode(mode) {
  for (const el of document.querySelectorAll(".mode-panel"))  el.classList.remove("active");
  for (const el of document.querySelectorAll(".mode-tab"))    el.classList.remove("active");
  document.getElementById(`mode-${mode}`).classList.add("active");
  document.getElementById(`tab-${mode}`).classList.add("active");
  window.scrollTo({ top: 0, behavior: "smooth" });
}

// ------------------------------------------------------------------
// QUICK-SCAN mode
// ------------------------------------------------------------------
async function onQuickFile(file) {
  const preview = document.getElementById("quick-preview");
  const dz = document.getElementById("quick-drop");
  const results = document.getElementById("quick-results");
  const bars = document.getElementById("quick-bars");
  const top  = document.getElementById("quick-topclass");
  const another = document.getElementById("quick-another");

  if (preview.src) URL.revokeObjectURL(preview.src);
  preview.src = URL.createObjectURL(file);
  dz.classList.add("has-image");
  results.hidden = false;
  another.hidden = true;
  bars.innerHTML = "<div class='hint small'>Running inference…</div>";
  top.textContent = "";

  if (!state.session) {
    bars.innerHTML = "<div class='hint small' style='color:var(--danger)'>Model not loaded yet.</div>";
    return;
  }
  if (!state.catalog || !state.catalog.classes.length) {
    bars.innerHTML = "<div class='hint small' style='color:var(--danger)'>No prototypes catalog loaded.</div>";
    return;
  }

  try {
    const qe = await embedFile(file);
    const predictions = classifyAgainstPrototypes(qe, state.catalog.classes);

    const TOPK = 5;
    const topPreds = predictions.slice(0, TOPK);
    bars.innerHTML = "";
    topPreds.forEach((p, i) => {
      const row = document.createElement("div");
      row.className = "result-row" + (i === 0 ? " top" : "");
      row.innerHTML = `
        <span class="name">${escapeHtml(p.name)}</span>
        <span class="bar-wrap"><span class="bar" style="width:${(p.prob * 100).toFixed(1)}%"></span></span>
        <span class="pct">${(p.prob * 100).toFixed(1)}%</span>
      `;
      bars.appendChild(row);
    });
    top.textContent = `Predicted: ${predictions[0].name}`;
    another.hidden = false;
  } catch (e) {
    console.error(e);
    bars.innerHTML = `<div class="hint small" style="color:var(--danger)">Error: ${escapeHtml(String(e))}</div>`;
  }
}

// ------------------------------------------------------------------
// CUSTOM mode — step 1: class management
// ------------------------------------------------------------------
function addClass() {
  const id = ++classIdCounter;
  state.classes.push({ id, name: `Class ${state.classes.length + 1}`, images: [] });
  renderClasses();
}

function removeClass(id) {
  const idx = state.classes.findIndex(c => c.id === id);
  if (idx === -1) return;
  state.classes[idx].images.forEach(im => URL.revokeObjectURL(im.url));
  state.classes.splice(idx, 1);
  renderClasses();
}

function addImagesToClass(id, fileList) {
  const cls = state.classes.find(c => c.id === id);
  if (!cls) return;
  for (const f of fileList) {
    if (!f.type.startsWith("image/")) continue;
    cls.images.push({ file: f, url: URL.createObjectURL(f) });
  }
  cls.prototype = undefined;
  renderClasses();
}

function removeImage(classId, idx) {
  const cls = state.classes.find(c => c.id === classId);
  if (!cls) return;
  URL.revokeObjectURL(cls.images[idx].url);
  cls.images.splice(idx, 1);
  cls.prototype = undefined;
  renderClasses();
}

function updateStep1Button() {
  const btn = document.getElementById("to-step-2");
  const help = document.getElementById("step1-help");
  const classesOk  = state.classes.length >= 2;
  const imagesOk   = state.classes.every(c => c.images.length >= 3);
  const namesOk    = state.classes.every(c => c.name.trim().length > 0);
  const modelReady = !!state.session;
  const ready = classesOk && imagesOk && namesOk && modelReady;
  btn.disabled = !ready;
  if (!modelReady)       help.textContent = "Waiting for the model to finish loading…";
  else if (!classesOk)   help.textContent = "Need ≥ 2 classes with ≥ 3 images each.";
  else if (!imagesOk)    help.textContent = "Every class needs at least 3 example images.";
  else if (!namesOk)     help.textContent = "Every class needs a name.";
  else                   help.textContent = "Ready to build prototypes.";
}

function renderClasses() {
  const root = document.getElementById("classes");
  root.innerHTML = "";
  state.classes.forEach(cls => {
    const card = document.createElement("div");
    card.className = "class-card";
    card.innerHTML = `
      <header>
        <input class="class-name-input" type="text" value="${escapeHtml(cls.name)}" placeholder="Class name">
        <button class="icon-btn" title="Delete this class">✕</button>
      </header>
      <div class="thumb-grid"></div>
      <label class="add-images-btn">
        + Add 3+ photos (camera or gallery)
        <input type="file" accept="image/*" capture="environment" multiple hidden>
      </label>
      <div class="thumb-count"></div>
    `;

    card.querySelector(".class-name-input").addEventListener("input", (e) => {
      cls.name = e.target.value;
      updateStep1Button();
    });
    card.querySelector(".icon-btn").addEventListener("click", () => removeClass(cls.id));

    const grid = card.querySelector(".thumb-grid");
    cls.images.forEach((im, i) => {
      const t = document.createElement("div");
      t.className = "thumb";
      t.innerHTML = `<img src="${im.url}"><button title="Remove">✕</button>`;
      t.querySelector("button").addEventListener("click", () => removeImage(cls.id, i));
      grid.appendChild(t);
    });

    card.querySelector('input[type="file"]').addEventListener("change", (e) => {
      addImagesToClass(cls.id, e.target.files);
      e.target.value = "";
    });

    const countEl = card.querySelector(".thumb-count");
    const ok = cls.images.length >= 3;
    countEl.innerHTML = `
      <span>${cls.images.length} image${cls.images.length === 1 ? "" : "s"}</span>
      <span style="color:${ok ? "var(--success)" : "var(--danger)"}">
        ${ok ? "✓ ok" : "need " + (3 - cls.images.length) + " more"}
      </span>
    `;
    root.appendChild(card);
  });
  updateStep1Button();
}

// ------------------------------------------------------------------
// CUSTOM mode — step 2: build prototypes
// ------------------------------------------------------------------
async function buildPrototypes() {
  const bar   = document.getElementById("proto-progress-bar");
  const label = document.getElementById("proto-progress-label");
  const done  = document.getElementById("proto-done");
  const to3   = document.getElementById("to-step-3");

  done.hidden = true;
  to3.disabled = true;

  const totalImgs = state.classes.reduce((n, c) => n + c.images.length, 0);
  let embedded = 0;

  for (const cls of state.classes) {
    const embs = [];
    for (const im of cls.images) {
      label.textContent = `Embedding ${embedded + 1}/${totalImgs} — "${cls.name}"`;
      // eslint-disable-next-line no-await-in-loop
      const e = im.embedding ?? await embedFile(im.file);
      im.embedding = e;
      embs.push(e);
      embedded++;
      bar.style.width = `${(embedded / totalImgs) * 100}%`;
    }
    cls.prototype = computePrototype(embs);
  }

  label.textContent = `Done — ${totalImgs} images embedded, ${state.classes.length} prototypes built`;
  done.hidden = false;
  document.getElementById("proto-summary").innerHTML = state.classes
    .map(c => `<li>${escapeHtml(c.name)} · ${c.images.length} support image${c.images.length === 1 ? "" : "s"} · prototype ready</li>`)
    .join("");
  to3.disabled = false;
}

// ------------------------------------------------------------------
// CUSTOM mode — step 3: classify a query
// ------------------------------------------------------------------
async function setQuery(file) {
  state.queryFile = file;
  const preview = document.getElementById("query-preview");
  const dz = document.getElementById("query-drop");
  if (preview.src) URL.revokeObjectURL(preview.src);
  preview.src = URL.createObjectURL(file);
  dz.classList.add("has-image");

  document.getElementById("results").hidden = true;
  document.getElementById("classify-another").hidden = true;
  await classifyQuery();
}

async function classifyQuery() {
  if (!state.queryFile) return;
  const results = document.getElementById("results");
  const bars = document.getElementById("result-bars");
  const top  = document.getElementById("result-topclass");
  bars.innerHTML = "<div class='hint small'>Running inference…</div>";
  results.hidden = false;

  try {
    const qe = await embedFile(state.queryFile);
    state.queryEmbedding = qe;
    const predictions = classifyAgainstPrototypes(qe, state.classes);

    bars.innerHTML = "";
    predictions.forEach((p, i) => {
      const row = document.createElement("div");
      row.className = "result-row" + (i === 0 ? " top" : "");
      row.innerHTML = `
        <span class="name">${escapeHtml(p.name)}</span>
        <span class="bar-wrap"><span class="bar" style="width:${(p.prob * 100).toFixed(1)}%"></span></span>
        <span class="pct">${(p.prob * 100).toFixed(1)}%</span>
      `;
      bars.appendChild(row);
    });
    top.textContent = `Predicted: ${predictions[0].name}`;
    document.getElementById("classify-another").hidden = false;
  } catch (e) {
    console.error(e);
    bars.innerHTML = `<div class="hint small" style="color:var(--danger)">Error: ${escapeHtml(String(e))}</div>`;
  }
}

function showStep(n) {
  for (const p of document.querySelectorAll("#mode-custom .panel")) p.classList.remove("active");
  document.getElementById(`step-${n}`).classList.add("active");
  document.querySelectorAll("#mode-custom .stepper .step").forEach(el => {
    const si = +el.dataset.step;
    el.classList.toggle("active", si === n);
    el.classList.toggle("done",   si <  n);
  });
  window.scrollTo({ top: 0, behavior: "smooth" });
}

// ------------------------------------------------------------------
// Wire up
// ------------------------------------------------------------------
window.addEventListener("DOMContentLoaded", () => {
  // Kick off both async loads
  initModel().then(updateStep1Button);
  loadCatalog();

  // Seed custom mode with two empty classes for discoverability
  addClass();
  addClass();

  // Mode tabs
  document.getElementById("tab-quick").addEventListener("click",
    () => switchMode("quick"));
  document.getElementById("tab-custom").addEventListener("click",
    () => switchMode("custom"));

  // Quick-scan file picker
  const qdz = document.getElementById("quick-drop");
  const qff = document.getElementById("quick-file");
  qdz.addEventListener("click", () => qff.click());
  qff.addEventListener("change", (e) => {
    if (e.target.files[0]) onQuickFile(e.target.files[0]);
    e.target.value = "";
  });
  document.getElementById("quick-another").addEventListener("click", () => qff.click());

  // Custom mode — step 1
  document.getElementById("add-class").addEventListener("click", addClass);
  // Step transitions
  document.getElementById("to-step-2").addEventListener("click", async () => {
    showStep(2);
    await buildPrototypes();
  });
  document.getElementById("back-to-step-1").addEventListener("click", () => showStep(1));
  document.getElementById("to-step-3").addEventListener("click", () => showStep(3));
  document.getElementById("back-to-step-2").addEventListener("click", () => showStep(2));

  // Custom mode — step 3 file picker
  const dz = document.getElementById("query-drop");
  const qf = document.getElementById("query-file");
  dz.addEventListener("click", () => qf.click());
  qf.addEventListener("change", (e) => {
    if (e.target.files[0]) setQuery(e.target.files[0]);
    e.target.value = "";
  });
  document.getElementById("classify-another").addEventListener("click", () => qf.click());

  // Service worker (offline cache)
  if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("sw.js").catch(() => {});
  }
});
