// CV Writer – full document editor.
const $  = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

let state = { header: { contact_items: [] }, sections: [] };

// ----------------------------- helpers -----------------------------
function toast(msg, type = "") {
  const t = $("#toast");
  t.textContent = msg;
  t.className = "toast show " + type;
  clearTimeout(toast._tid);
  toast._tid = setTimeout(() => t.classList.remove("show"), 2400);
}
function move(arr, from, to) {
  if (to < 0 || to >= arr.length) return false;
  const [it] = arr.splice(from, 1);
  arr.splice(to, 0, it);
  return true;
}
function tpl(id) { return $("#" + id).content.cloneNode(true); }

const SECTION_LABELS = {
  text:        "Paragraph",
  skills:      "Skills",
  entries:     "Entries",
  bullet_list: "Bullet List",
  education:   "Education",
  inline_list: "Inline List",
  reference:   "Reference",
};

const NEW_SECTION_DEFAULTS = {
  text: () => ({ type: "text", title: "NEW SECTION", body: "" }),
  skills: () => ({ type: "skills", title: "TECHNICAL SKILLS", rows: [{ label: "", content: "" }] }),
  entries: () => ({ type: "entries", title: "PROJECTS",
                    entries: [{ name: "", duration: "", subtitle: "", link: "", link_label: "", bullets: [] }],
                    trailing_line: { label: "Other", items: [] } }),
  bullet_list: () => ({ type: "bullet_list", title: "CERTIFICATIONS", items: [{ title: "", meta: "", link: "" }] }),
  education: () => ({ type: "education", title: "EDUCATION",
                      entries: [{ name: "", right: "", subtitle: "", right_sub: "", link: "" }] }),
  inline_list: () => ({ type: "inline_list", title: "LANGUAGES", items: [{ bold: "", rest: "" }] }),
  reference: () => ({ type: "reference", title: "REFERENCE", items: [{ name: "", rest: "", details: "" }] }),
};

// ============================== VISIBILITY TOGGLE ==============================
// Returns a <label class="vis-toggle"> element bound to obj.visible.
// Unchecked items get a "hidden-item" class on cardEl for visual feedback.
function makeVisToggle(obj, cardEl) {
  obj.visible ??= true;
  const label = document.createElement("label");
  label.className = "vis-toggle";
  label.title = "Include in export";
  const cb = document.createElement("input");
  cb.type = "checkbox";
  cb.checked = obj.visible !== false;
  cb.addEventListener("change", () => {
    obj.visible = cb.checked;
    cardEl.classList.toggle("hidden-item", !cb.checked);
  });
  label.appendChild(cb);
  const span = document.createElement("span");
  span.textContent = "Show";
  label.appendChild(span);
  cardEl.classList.toggle("hidden-item", !cb.checked);
  return label;
}

// ============================== HEADER =============================
function renderHeader() {
  const h = state.header || (state.header = {});
  $("#hName").value = h.name || "";
  $("#hTagline").value = h.tagline || "";
  if (!Array.isArray(h.contact_items)) h.contact_items = [];

  const list = $("#contactList");
  list.innerHTML = "";
  h.contact_items.forEach((item, i) => list.appendChild(buildContactRow(item, i)));
}

function buildContactRow(item, index) {
  const node = tpl("contactTpl");
  const row = node.querySelector(".contact-row");
  const f = (sel) => row.querySelector(sel);
  f(".f-text").value = item.text || "";
  f(".f-link").value = item.link || "";
  f(".f-style").value = item.style || "";

  const sync = () => {
    item.text  = f(".f-text").value;
    item.link  = f(".f-link").value;
    item.style = f(".f-style").value;
  };
  $$("input, select", row).forEach(el => el.addEventListener("input", sync));

  row.querySelector(".remove").addEventListener("click", () => {
    state.header.contact_items.splice(index, 1);
    renderHeader();
  });
  row.querySelector(".move-up").addEventListener("click", () => {
    if (move(state.header.contact_items, index, index - 1)) renderHeader();
  });
  row.querySelector(".move-down").addEventListener("click", () => {
    if (move(state.header.contact_items, index, index + 1)) renderHeader();
  });
  return row;
}

// ============================ SECTIONS ============================
function renderSections() {
  const list = $("#sectionsList");
  list.innerHTML = "";
  (state.sections || []).forEach((sec, i) => list.appendChild(buildSectionCard(sec, i)));
}

function buildSectionCard(sec, index) {
  const node = tpl("sectionWrapTpl");
  const card = node.querySelector(".section-card");
  const titleEl = card.querySelector(".card-title");
  const typeEl  = card.querySelector(".section-type");
  typeEl.textContent = SECTION_LABELS[sec.type] || sec.type;
  titleEl.textContent = (sec.title || "").trim() || "(no heading)";

  const body = card.querySelector(".section-body");
  body.appendChild(buildSectionBody(sec, () => {
    titleEl.textContent = (sec.title || "").trim() || "(no heading)";
  }));

  // Section-level visibility toggle (hides the whole section from export)
  const tools = card.querySelector(".card-tools");
  tools.insertBefore(makeVisToggle(sec, card), tools.firstChild);

  // Tools
  card.querySelector(".remove").addEventListener("click", () => {
    if (!confirm(`Remove section "${sec.title || sec.type}"?`)) return;
    state.sections.splice(index, 1);
    renderSections();
  });
  card.querySelector(".move-up").addEventListener("click", () => {
    if (move(state.sections, index, index - 1)) renderSections();
  });
  card.querySelector(".move-down").addEventListener("click", () => {
    if (move(state.sections, index, index + 1)) renderSections();
  });
  card.querySelector(".collapse").addEventListener("click", () => {
    card.classList.toggle("collapsed");
  });
  return card;
}

function buildSectionBody(sec, onTitleChange) {
  switch (sec.type) {
    case "text":        return buildTextSection(sec, onTitleChange);
    case "skills":      return buildSkillsSection(sec, onTitleChange);
    case "entries":     return buildEntriesSection(sec, onTitleChange);
    case "bullet_list": return buildBulletListSection(sec, onTitleChange);
    case "education":   return buildEducationSection(sec, onTitleChange);
    case "inline_list": return buildInlineListSection(sec, onTitleChange);
    case "reference":   return buildReferenceSection(sec, onTitleChange);
    default:
      const div = document.createElement("div");
      div.textContent = "Unknown section type: " + sec.type;
      div.style.padding = "1rem";
      return div;
  }
}

function bindTitleInput(root, sec, onTitleChange) {
  const inp = root.querySelector(".f-title");
  if (!inp) return;
  inp.value = sec.title || "";
  inp.addEventListener("input", () => {
    sec.title = inp.value;
    onTitleChange?.();
  });
}

// -------- text --------
function buildTextSection(sec, onTitleChange) {
  const node = tpl("textTpl");
  const root = node.firstElementChild;
  const wrap = document.createElement("div");
  wrap.appendChild(node);
  bindTitleInput(wrap, sec, onTitleChange);
  const body = wrap.querySelector(".f-body");
  body.value = sec.body || "";
  body.addEventListener("input", () => sec.body = body.value);
  return wrap;
}

// -------- skills --------
function buildSkillsSection(sec, onTitleChange) {
  const node = tpl("skillsTpl");
  const wrap = document.createElement("div");
  wrap.appendChild(node);
  bindTitleInput(wrap, sec, onTitleChange);

  if (!Array.isArray(sec.rows)) sec.rows = [];
  const rowsList = wrap.querySelector(".rows-list");

  function renderRows() {
    rowsList.innerHTML = "";
    sec.rows.forEach((row, i) => rowsList.appendChild(buildSkillRow(row, i)));
  }
  function buildSkillRow(row, i) {
    const t = tpl("skillRowTpl");
    const el = t.firstElementChild;
    const f = (s) => el.querySelector(s);
    f(".f-label").value = row.label || "";
    f(".f-content").value = row.content || "";
    const sync = () => {
      row.label = f(".f-label").value;
      row.content = f(".f-content").value;
    };
    $$("input", el).forEach(x => x.addEventListener("input", sync));
    const tools = el.querySelector(".row-tools");
    if (tools) el.insertBefore(makeVisToggle(row, el), tools);
    el.querySelector(".remove").addEventListener("click", () => {
      sec.rows.splice(i, 1); renderRows();
    });
    el.querySelector(".move-up").addEventListener("click", () => {
      if (move(sec.rows, i, i - 1)) renderRows();
    });
    el.querySelector(".move-down").addEventListener("click", () => {
      if (move(sec.rows, i, i + 1)) renderRows();
    });
    return el;
  }
  wrap.querySelector(".add-row").addEventListener("click", () => {
    sec.rows.push({ label: "", content: "" });
    renderRows();
  });
  renderRows();
  return wrap;
}

// -------- entries --------
function buildEntriesSection(sec, onTitleChange) {
  const node = tpl("entriesTpl");
  const wrap = document.createElement("div");
  wrap.appendChild(node);
  bindTitleInput(wrap, sec, onTitleChange);

  if (!Array.isArray(sec.entries)) sec.entries = [];
  if (!sec.trailing_line) sec.trailing_line = { label: "Other", items: [] };
  const rowsList = wrap.querySelector(".rows-list");

  function renderEntries() {
    rowsList.innerHTML = "";
    sec.entries.forEach((ent, i) => rowsList.appendChild(buildEntry(ent, i)));
  }
  function buildEntry(ent, i) {
    const t = tpl("entryTpl");
    const el = t.firstElementChild;
    const f = (s) => el.querySelector(s);
    el.querySelector(".entry-title").textContent = (ent.name || `Entry ${i + 1}`).trim() || `Entry ${i + 1}`;
    f(".f-name").value = ent.name || "";
    f(".f-duration").value = ent.duration || "";
    f(".f-sub").value = ent.subtitle || "";
    f(".f-link").value = ent.link || "";
    f(".f-link-label").value = ent.link_label || "";
    f(".f-bullets").value = (ent.bullets || []).join("\n");

    const sync = () => {
      ent.name = f(".f-name").value;
      ent.duration = f(".f-duration").value;
      ent.subtitle = f(".f-sub").value;
      ent.link = f(".f-link").value;
      ent.link_label = f(".f-link-label").value;
      ent.bullets = f(".f-bullets").value.split("\n").map(s => s.trim()).filter(Boolean);
      el.querySelector(".entry-title").textContent = ent.name?.trim() || `Entry ${i + 1}`;
    };
    $$("input, textarea", el).forEach(x => x.addEventListener("input", sync));
    el.querySelector(".entry-head").appendChild(makeVisToggle(ent, el));
    el.querySelector(".remove").addEventListener("click", () => {
      sec.entries.splice(i, 1); renderEntries();
    });
    el.querySelector(".move-up").addEventListener("click", () => {
      if (move(sec.entries, i, i - 1)) renderEntries();
    });
    el.querySelector(".move-down").addEventListener("click", () => {
      if (move(sec.entries, i, i + 1)) renderEntries();
    });
    return el;
  }
  wrap.querySelector(".add-row").addEventListener("click", () => {
    sec.entries.push({ name: "New entry", duration: "", subtitle: "", link: "", bullets: [] });
    renderEntries();
  });

  // Trailing line
  const tl = wrap.querySelector(".f-trailing-label");
  const ti = wrap.querySelector(".f-trailing-items");
  tl.value = sec.trailing_line.label || "";
  ti.value = (sec.trailing_line.items || []).join("\n");
  const syncTL = () => {
    sec.trailing_line.label = tl.value;
    sec.trailing_line.items = ti.value.split("\n").map(s => s.trim()).filter(Boolean);
  };
  tl.addEventListener("input", syncTL);
  ti.addEventListener("input", syncTL);

  renderEntries();
  return wrap;
}

// -------- bullet_list --------
function buildBulletListSection(sec, onTitleChange) {
  const node = tpl("bulletListTpl");
  const wrap = document.createElement("div");
  wrap.appendChild(node);
  bindTitleInput(wrap, sec, onTitleChange);

  if (!Array.isArray(sec.items)) sec.items = [];
  const rowsList = wrap.querySelector(".rows-list");

  function renderItems() {
    rowsList.innerHTML = "";
    sec.items.forEach((it, i) => rowsList.appendChild(buildItem(it, i)));
  }
  function buildItem(it, i) {
    const t = tpl("bulletItemTpl");
    const el = t.firstElementChild;
    const f = (s) => el.querySelector(s);
    el.querySelector(".entry-title").textContent = it.title?.trim() || `Item ${i + 1}`;
    f(".f-bi-title").value = it.title || "";
    f(".f-meta").value = it.meta || "";
    f(".f-link").value = it.link || "";
    const sync = () => {
      it.title = f(".f-bi-title").value;
      it.meta = f(".f-meta").value;
      it.link = f(".f-link").value;
      el.querySelector(".entry-title").textContent = it.title?.trim() || `Item ${i + 1}`;
    };
    $$("input", el).forEach(x => x.addEventListener("input", sync));
    el.querySelector(".entry-head").appendChild(makeVisToggle(it, el));
    el.querySelector(".remove").addEventListener("click", () => {
      sec.items.splice(i, 1); renderItems();
    });
    el.querySelector(".move-up").addEventListener("click", () => {
      if (move(sec.items, i, i - 1)) renderItems();
    });
    el.querySelector(".move-down").addEventListener("click", () => {
      if (move(sec.items, i, i + 1)) renderItems();
    });
    return el;
  }
  wrap.querySelector(".add-row").addEventListener("click", () => {
    sec.items.push({ title: "New item", meta: "", link: "" });
    renderItems();
  });
  renderItems();
  return wrap;
}

// -------- education --------
function buildEducationSection(sec, onTitleChange) {
  const node = tpl("educationTpl");
  const wrap = document.createElement("div");
  wrap.appendChild(node);
  bindTitleInput(wrap, sec, onTitleChange);

  if (!Array.isArray(sec.entries)) sec.entries = [];
  const rowsList = wrap.querySelector(".rows-list");

  function renderEntries() {
    rowsList.innerHTML = "";
    sec.entries.forEach((ent, i) => rowsList.appendChild(buildEntry(ent, i)));
  }
  function buildEntry(ent, i) {
    const t = tpl("eduEntryTpl");
    const el = t.firstElementChild;
    const f = (s) => el.querySelector(s);
    el.querySelector(".entry-title").textContent = ent.name?.trim() || `Entry ${i + 1}`;
    f(".f-name").value = ent.name || "";
    f(".f-right").value = ent.right || "";
    f(".f-sub").value = ent.subtitle || "";
    f(".f-rsub").value = ent.right_sub || "";
    const sync = () => {
      ent.name = f(".f-name").value;
      ent.right = f(".f-right").value;
      ent.subtitle = f(".f-sub").value;
      ent.right_sub = f(".f-rsub").value;
      el.querySelector(".entry-title").textContent = ent.name?.trim() || `Entry ${i + 1}`;
    };
    $$("input", el).forEach(x => x.addEventListener("input", sync));
    el.querySelector(".entry-head").appendChild(makeVisToggle(ent, el));
    el.querySelector(".remove").addEventListener("click", () => {
      sec.entries.splice(i, 1); renderEntries();
    });
    el.querySelector(".move-up").addEventListener("click", () => {
      if (move(sec.entries, i, i - 1)) renderEntries();
    });
    el.querySelector(".move-down").addEventListener("click", () => {
      if (move(sec.entries, i, i + 1)) renderEntries();
    });
    return el;
  }
  wrap.querySelector(".add-row").addEventListener("click", () => {
    sec.entries.push({ name: "New entry", right: "", subtitle: "", right_sub: "" });
    renderEntries();
  });
  renderEntries();
  return wrap;
}

// -------- inline_list --------
function buildInlineListSection(sec, onTitleChange) {
  const node = tpl("inlineListTpl");
  const wrap = document.createElement("div");
  wrap.appendChild(node);
  bindTitleInput(wrap, sec, onTitleChange);

  if (!Array.isArray(sec.items)) sec.items = [];
  const rowsList = wrap.querySelector(".rows-list");

  function renderItems() {
    rowsList.innerHTML = "";
    sec.items.forEach((it, i) => rowsList.appendChild(buildItem(it, i)));
  }
  function buildItem(it, i) {
    const t = tpl("inlineItemTpl");
    const el = t.firstElementChild;
    const f = (s) => el.querySelector(s);
    f(".f-bold").value = it.bold || "";
    f(".f-rest").value = it.rest || "";
    const sync = () => {
      it.bold = f(".f-bold").value;
      it.rest = f(".f-rest").value;
    };
    $$("input", el).forEach(x => x.addEventListener("input", sync));
    // Insert vis toggle before the row-tools div
    const tools = el.querySelector(".row-tools");
    if (tools) el.insertBefore(makeVisToggle(it, el), tools);
    el.querySelector(".remove").addEventListener("click", () => {
      sec.items.splice(i, 1); renderItems();
    });
    el.querySelector(".move-up").addEventListener("click", () => {
      if (move(sec.items, i, i - 1)) renderItems();
    });
    el.querySelector(".move-down").addEventListener("click", () => {
      if (move(sec.items, i, i + 1)) renderItems();
    });
    return el;
  }
  wrap.querySelector(".add-row").addEventListener("click", () => {
    sec.items.push({ bold: "", rest: "" });
    renderItems();
  });
  renderItems();
  return wrap;
}

// -------- reference --------
function buildReferenceSection(sec, onTitleChange) {
  const node = tpl("referenceTpl");
  const wrap = document.createElement("div");
  wrap.appendChild(node);
  bindTitleInput(wrap, sec, onTitleChange);

  // Migrate old single-reference shape on the fly
  if (!Array.isArray(sec.items)) {
    const legacy = { name: sec.name || "", rest: sec.rest || "", details: sec.details || "" };
    sec.items = (legacy.name || legacy.rest || legacy.details) ? [legacy] : [];
    delete sec.name; delete sec.rest; delete sec.details;
  }
  const rowsList = wrap.querySelector(".rows-list");

  function renderItems() {
    rowsList.innerHTML = "";
    sec.items.forEach((it, i) => rowsList.appendChild(buildItem(it, i)));
  }
  function buildItem(it, i) {
    const t = tpl("refItemTpl");
    const el = t.firstElementChild;
    const f = (s) => el.querySelector(s);
    el.querySelector(".entry-title").textContent = it.name?.trim() || `Reference ${i + 1}`;
    f(".f-ref-name").value = it.name || "";
    f(".f-rest").value = it.rest || "";
    f(".f-details").value = it.details || "";
    const sync = () => {
      it.name = f(".f-ref-name").value;
      it.rest = f(".f-rest").value;
      it.details = f(".f-details").value;
      el.querySelector(".entry-title").textContent = it.name?.trim() || `Reference ${i + 1}`;
    };
    $$("input", el).forEach(x => x.addEventListener("input", sync));
    el.querySelector(".entry-head").appendChild(makeVisToggle(it, el));
    el.querySelector(".remove").addEventListener("click", () => {
      sec.items.splice(i, 1); renderItems();
    });
    el.querySelector(".move-up").addEventListener("click", () => {
      if (move(sec.items, i, i - 1)) renderItems();
    });
    el.querySelector(".move-down").addEventListener("click", () => {
      if (move(sec.items, i, i + 1)) renderItems();
    });
    return el;
  }
  wrap.querySelector(".add-row").addEventListener("click", () => {
    sec.items.push({ name: "", rest: "", details: "" });
    renderItems();
  });
  renderItems();
  return wrap;
}

// ============================ persistence ===========================
async function loadData() {
  const r = await fetch("/api/data");
  state = await r.json();
  state.header ??= { contact_items: [] };
  state.sections ??= [];
  state.images ??= {};
  renderHeader();
  renderSections();
  refreshImagePreviews();
}

function syncHeaderInputs() {
  state.header.name = $("#hName").value;
  state.header.tagline = $("#hTagline").value;
}

function refreshImagePreviews() {
  const setPreview = (id, kind) => {
    const box = $("#" + id);
    box.innerHTML = "";
    const fname = state.images?.[kind];
    if (fname) {
      const img = document.createElement("img");
      img.src = `/assets/${encodeURIComponent(fname)}?t=${Date.now()}`;
      img.alt = kind;
      box.appendChild(img);
    } else {
      const span = document.createElement("span");
      span.className = "empty";
      span.textContent = `No ${kind} uploaded`;
      box.appendChild(span);
    }
  };
  setPreview("profilePreview", "profile");
  setPreview("signaturePreview", "signature");
}

async function uploadImage(kind, file) {
  const fd = new FormData();
  fd.append("kind", kind);
  fd.append("file", file);
  const r = await fetch("/api/upload-image", { method: "POST", body: fd });
  const data = await r.json();
  if (!r.ok || !data.ok) {
    toast(data.error || "Upload failed", "error");
    return;
  }
  state.images = state.images || {};
  state.images[kind] = data.filename;
  refreshImagePreviews();
  toast(`${kind} uploaded`, "ok");
}

async function removeImage(kind) {
  if (!state.images?.[kind]) return;
  if (!confirm(`Remove ${kind} image?`)) return;
  const r = await fetch("/api/remove-image", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ kind }),
  });
  const data = await r.json();
  if (!r.ok || !data.ok) {
    toast(data.error || "Remove failed", "error");
    return;
  }
  state.images[kind] = "";
  refreshImagePreviews();
  toast(`${kind} removed`, "ok");
}

async function saveData() {
  syncHeaderInputs();
  const r = await fetch("/api/data", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(state),
  });
  if (r.ok) toast("Saved", "ok"); else toast("Save failed", "error");
}

async function openExportModal() {
  await saveData();
  const r = await fetch("/api/defaults");
  const d = await r.json();
  $("#expFilename").value = d.default_filename || "CV";
  $("#expFolder").value = "";
  $("#expFolder").placeholder = d.default_folder || "";
  $("#expDocx").checked = true;
  $("#expPdf").checked = true;
  $("#expCv1").checked = true;
  // Default CV2 to checked if a profile/signature image exists
  const hasCv2 = !!(state.images?.profile || state.images?.signature);
  $("#expCv2").checked = hasCv2;
  const overlay = $("#exportModal");
  overlay.classList.remove("hidden");
  overlay.setAttribute("aria-hidden", "false");
  setTimeout(() => $("#expFilename").focus(), 50);
}

function closeExportModal() {
  const overlay = $("#exportModal");
  overlay.classList.add("hidden");
  overlay.setAttribute("aria-hidden", "true");
}

async function exportCV() {
  const folder = $("#expFolder").value.trim();
  const filename = $("#expFilename").value.trim();
  const wantDocx = $("#expDocx").checked;
  const wantPdf  = $("#expPdf").checked;
  const wantCv1  = $("#expCv1").checked;
  const wantCv2  = $("#expCv2").checked;
  if (!wantDocx && !wantPdf) {
    toast("Choose DOCX or PDF", "error");
    return;
  }
  if (!wantCv1 && !wantCv2) {
    toast("Choose CV1 or CV2", "error");
    return;
  }
  closeExportModal();
  toast("Generating files…", "");

  const r = await fetch("/api/export", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      folder, filename,
      docx: wantDocx, pdf: wantPdf,
      cv1: wantCv1, cv2: wantCv2,
    }),
  });
  const data = await r.json();
  if (!r.ok || !data.ok) {
    toast(data.error || "Export failed", "error");
    return;
  }

  const links = $("#exportLinks");
  links.innerHTML = "";

  const where = document.createElement("div");
  where.className = "where";
  where.textContent = `Saved to: ${data.folder}`;
  links.appendChild(where);

  for (const f of data.files || []) {
    const node = document.createElement(f.url ? "a" : "span");
    node.className = "file-pill";
    const icon = f.kind === "pdf" ? "🧾" : "📄";
    const filename = f.path.split(/[\\/]/).pop();
    node.textContent = `${icon} ${f.style} · ${filename}`;
    if (f.url) {
      node.href = f.url;
      node.download = filename;
    }
    links.appendChild(node);
  }
  for (const e of (data.pdf_errors || [])) {
    const note = document.createElement("span");
    note.className = "err";
    note.textContent = `${e.style} PDF failed: ${e.error}`;
    links.appendChild(note);
  }
  $("#exportResult").classList.remove("hidden");
  toast("Done", "ok");
}

async function resetData() {
  if (!confirm("Discard local edits and reload defaults from the original CV?")) return;
  const r = await fetch("/api/reset", { method: "POST" });
  const data = await r.json();
  state = data.data;
  state.header ??= { contact_items: [] };
  state.sections ??= [];
  state.images ??= {};
  renderHeader();
  renderSections();
  refreshImagePreviews();
  toast("Reset", "ok");
}

// =============================== wiring ===============================
window.addEventListener("DOMContentLoaded", () => {
  loadData();

  $("#hName").addEventListener("input", syncHeaderInputs);
  $("#hTagline").addEventListener("input", syncHeaderInputs);

  // Image upload triggers
  document.querySelectorAll("[data-upload]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const kind = btn.getAttribute("data-upload");
      const fileInput = $("#" + kind + "File");
      fileInput.value = "";
      fileInput.click();
    });
  });
  $("#profileFile").addEventListener("change", (e) => {
    if (e.target.files[0]) uploadImage("profile", e.target.files[0]);
  });
  $("#signatureFile").addEventListener("change", (e) => {
    if (e.target.files[0]) uploadImage("signature", e.target.files[0]);
  });
  document.querySelectorAll("[data-remove]").forEach((btn) => {
    btn.addEventListener("click", () => removeImage(btn.getAttribute("data-remove")));
  });

  $("#addContact").addEventListener("click", () => {
    state.header.contact_items.push({ text: "", link: "", style: "" });
    renderHeader();
  });

  $("#addSection").addEventListener("click", () => {
    const type = $("#newSectionType").value;
    const make = NEW_SECTION_DEFAULTS[type];
    if (!make) return;
    state.sections.push(make());
    renderSections();
  });

  $("#btnSave").addEventListener("click", saveData);
  $("#btnExport").addEventListener("click", openExportModal);
  $("#btnReset").addEventListener("click", resetData);
  $("#btnQuit")?.addEventListener("click", async () => {
    if (!confirm("Stop the CV Writer server? You'll need to relaunch run.bat (or CV Updater) next time.")) return;
    try { await fetch("/api/quit", { method: "POST" }); } catch (e) {}
    document.body.innerHTML =
      `<div style="display:flex;align-items:center;justify-content:center;
                   height:100vh;color:#8a93a6;font-family:system-ui;
                   text-align:center;padding:1rem;">
         <div>
           <h2 style="color:#e7eaf0;margin:0 0 .5rem;">CV Writer stopped.</h2>
           <p style="margin:.4rem 0;">You can close this tab now.</p>
         </div>
       </div>`;
  });

  // Export modal wiring
  $("#exportClose").addEventListener("click", closeExportModal);
  $("#exportCancel").addEventListener("click", closeExportModal);
  $("#exportConfirm").addEventListener("click", exportCV);
  $("#exportModal").addEventListener("click", (e) => {
    if (e.target.id === "exportModal") closeExportModal();
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && !$("#exportModal").classList.contains("hidden")) {
      closeExportModal();
    }
  });

  document.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "s") {
      e.preventDefault();
      saveData();
    }
  });
});
