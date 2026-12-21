const state = { status: null, auditEvents: [], auditFilter: "ALL" };

async function api(url, opts = {}) {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...opts,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Request failed");
  }
  return res.json();
}

function applyPersonaTheme(persona) {
  document.documentElement.style.setProperty("--accent", persona.accent);
  document.documentElement.style.setProperty("--accent-dim", persona.secondary);
  document.getElementById("persona-title").textContent = persona.name;
  document.getElementById("persona-role").textContent = persona.role;
}

function addMessage(text, who = "bot", meta = "") {
  const log = document.getElementById("chat-log");
  const div = document.createElement("div");
  div.className = `msg ${who}`;
  div.textContent = text;
  if (meta) {
    const m = document.createElement("span");
    m.className = "meta";
    m.textContent = meta;
    div.appendChild(m);
  }
  log.appendChild(div);
  log.scrollTop = log.scrollHeight;
}

function renderPersonas(personas, activeId) {
  const wrap = document.getElementById("persona-switcher");
  wrap.innerHTML = "";
  personas.forEach((p) => {
    const btn = document.createElement("button");
    btn.className = `persona-btn ${p.id === activeId ? "active" : ""}`;
    btn.textContent = p.name;
    btn.onclick = async () => {
      const out = await api("/api/persona", {
        method: "POST",
        body: JSON.stringify({ persona_id: p.id }),
      });
      addMessage(out.active.greeting, "bot", `persona:${out.active.id}`);
      await refreshAll();
    };
    wrap.appendChild(btn);
  });
}

function renderSentry(sentry) {
  document.getElementById("risk-score").textContent = sentry.risk_score;
  document.getElementById("scanned-files").textContent = sentry.scanned_files;
  document.getElementById("findings-count").textContent = sentry.findings_count;

  const pill = document.getElementById("posture-pill");
  pill.textContent = sentry.posture;
  pill.className = `v posture ${sentry.posture.toLowerCase()}`;

  const orbLabel = document.getElementById("orb-label");
  if (orbLabel) orbLabel.textContent = sentry.posture;

  const riskBar = document.getElementById("risk-bar");
  if (riskBar) {
    riskBar.style.width = `${sentry.risk_score}%`;
    riskBar.style.background =
      sentry.risk_score >= 50 ? "var(--danger)" : sentry.risk_score >= 15 ? "var(--warn)" : "var(--ok)";
  }

  const list = document.getElementById("findings-list");
  list.innerHTML = "";
  if (!sentry.findings.length) {
    list.innerHTML = `<div class="muted">No exposed secrets or high-risk files detected.</div>`;
    return;
  }
  sentry.findings.forEach((f) => {
    const row = document.createElement("div");
    row.className = "row-item";
    row.innerHTML = `<span><strong>${f.severity}</strong> · ${f.file}<br><span class="muted">${f.detail}</span></span>`;
    list.appendChild(row);
  });
}

function renderApprovals(items) {
  const pending = items.filter((i) => i.status === "pending");
  document.getElementById("pending-badge").textContent = pending.length;
  const list = document.getElementById("queue-list");
  list.innerHTML = "";
  if (!pending.length) {
    list.innerHTML = `<div class="muted">No pending approvals.</div>`;
    return;
  }
  pending.forEach((item) => {
    const row = document.createElement("div");
    row.className = "row-item";
    const info = document.createElement("span");
    info.innerHTML = `<strong>${item.reason}</strong><br><span class="muted">${item.action}</span>`;
    const actions = document.createElement("div");
    actions.className = "actions";
    const yes = document.createElement("button");
    yes.className = "btn small approve";
    yes.textContent = "ALLOW";
    yes.onclick = async () => {
      await api(`/api/approvals/${item.id}/approve`, { method: "POST" });
      await refreshAll();
    };
    const no = document.createElement("button");
    no.className = "btn small deny";
    no.textContent = "DENY";
    no.onclick = async () => {
      await api(`/api/approvals/${item.id}/deny`, { method: "POST" });
      await refreshAll();
    };
    actions.append(yes, no);
    row.append(info, actions);
    list.appendChild(row);
  });
}

function renderVersion(ver, snaps) {
  document.getElementById("version-pill").textContent = `v${ver.version}`;
  const flagsEl = document.getElementById("flags-list");
  flagsEl.innerHTML = "";
  Object.entries(ver.feature_flags).forEach(([flag, enabled]) => {
    const row = document.createElement("div");
    row.className = "row-item";
    const label = document.createElement("span");
    label.textContent = flag;
    const btn = document.createElement("button");
    btn.className = `btn small ${enabled ? "approve" : "deny"}`;
    btn.textContent = enabled ? "ON" : "OFF";
    btn.onclick = async () => {
      await api("/api/version/flags", {
        method: "POST",
        body: JSON.stringify({ flag, enabled: !enabled }),
      });
      await refreshAll();
    };
    row.append(label, btn);
    flagsEl.appendChild(row);
  });

  const snapsEl = document.getElementById("snapshots-list");
  snapsEl.innerHTML = "";
  if (!snaps.length) {
    snapsEl.innerHTML = `<div class="muted">No snapshots saved yet.</div>`;
    return;
  }
  snaps.slice(0, 5).forEach((s) => {
    const row = document.createElement("div");
    row.className = "row-item";
    const label = document.createElement("span");
    label.innerHTML = `<strong>${s.label}</strong><br><span class="muted">${s.id} · v${s.version}</span>`;
    const rb = document.createElement("button");
    rb.className = "btn small";
    rb.textContent = "ROLLBACK";
    rb.onclick = async () => {
      await api(`/api/version/rollback/${s.id}`, { method: "POST" });
      addMessage(`Rolled back configuration to ${s.id} (${s.label}).`, "bot", "versioning");
      await refreshAll();
    };
    row.append(label, rb);
    snapsEl.appendChild(row);
  });
}

function renderRoadmap(roadmap) {
  const wrap = document.getElementById("roadmap-list");
  if (!wrap || !roadmap) return;
  wrap.innerHTML = "";
  roadmap.forEach((m) => {
    const card = document.createElement("div");
    card.className = `roadmap-item ${m.status === "current" ? "current" : ""}`;
    card.innerHTML = `
      <div class="rm-head">
        <span>v${m.version} // ${m.codename}</span>
        <span class="rm-tag">${m.status}</span>
      </div>
      <p>${m.summary}</p>
    `;
    wrap.appendChild(card);
  });
}

function renderAudit(events) {
  state.auditEvents = events;
  const list = document.getElementById("audit-list");
  list.innerHTML = "";
  const filtered = state.auditFilter === "ALL"
    ? events
    : events.filter((e) => e.decision === state.auditFilter);
  if (!filtered.length) {
    list.innerHTML = `<div class="muted">No audit events match filter: ${state.auditFilter}.</div>`;
    return;
  }
  filtered.slice(0, 40).forEach((e) => {
    const row = document.createElement("div");
    row.className = "row-item";
    row.innerHTML = `<span><strong>${e.decision}</strong> · ${e.summary}</span><span class="muted">${e.risk_level || "LOW"}</span>`;
    list.appendChild(row);
  });
}

async function refreshAll() {
  const [status, approvals, ver, snaps, audit] = await Promise.all([
    api("/api/status"),
    api("/api/approvals"),
    api("/api/version"),
    api("/api/version/snapshots"),
    api("/api/audit?limit=15"),
  ]);
  state.status = status;
  applyPersonaTheme(status.persona);
  renderPersonas(status.personas, status.persona.id);
  renderSentry(status.sentry);
  renderApprovals(approvals.items);
  renderVersion(ver, snaps.snapshots);
  renderRoadmap(ver.roadmap);
  renderAudit(audit.events);
}

async function sendCommand(msg) {
  addMessage(msg, "user");
  const out = await api("/api/command", {
    method: "POST",
    body: JSON.stringify({ message: msg }),
  });
  const extras = [];
  if (out.decision) extras.push(`policy:${out.decision.decision}`);
  if (out.provider) extras.push(`via:${out.provider}`);
  if (out.redacted_count) extras.push(`redacted:${out.redacted_count}`);
  addMessage(out.reply, "bot", extras.join(" | "));
  await refreshAll();
}

document.getElementById("command-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const input = document.getElementById("command-input");
  const msg = input.value.trim();
  if (!msg) return;
  input.value = "";
  await sendCommand(msg);
});

document.querySelectorAll("[data-cmd]").forEach((btn) => {
  btn.addEventListener("click", () => sendCommand(btn.dataset.cmd));
});

document.getElementById("scan-btn").addEventListener("click", async () => {
  const r = await api("/api/sentry/scan", { method: "POST" });
  addMessage(`Cyber Sentry scan complete: ${r.posture} (${r.findings_count} findings).`, "bot", "sentry");
  await refreshAll();
});

document.getElementById("snapshot-btn").addEventListener("click", async () => {
  const snap = await api("/api/version/snapshots", {
    method: "POST",
    body: JSON.stringify({ label: "manual-hud-snapshot" }),
  });
  addMessage(`Snapshot created: ${snap.id}.`, "bot", "versioning");
  await refreshAll();
});

function switchView(viewId) {
  document.querySelectorAll("#view-nav .nav-item").forEach((b) => {
    b.classList.toggle("active", b.dataset.view === viewId);
  });
  document.querySelectorAll(".view").forEach((v) => {
    v.classList.toggle("active", v.id === `view-${viewId}`);
  });
}

document.querySelectorAll("#view-nav .nav-item").forEach((btn) => {
  btn.addEventListener("click", () => switchView(btn.dataset.view));
});

document.querySelectorAll("#audit-filters button").forEach((btn) => {
  btn.addEventListener("click", () => {
    state.auditFilter = btn.dataset.filter;
    document.querySelectorAll("#audit-filters button").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    renderAudit(state.auditEvents);
  });
});

// Live UTC clock
function tickClock() {
  const el = document.getElementById("live-clock");
  if (el) el.textContent = new Date().toISOString().slice(11, 19);
}
tickClock();
setInterval(tickClock, 1000);

// Spotlight Command Palette (Ctrl+K / Cmd+K)
const paletteBackdrop = document.getElementById("palette-backdrop");
const paletteInput = document.getElementById("palette-input");
const paletteList = document.getElementById("palette-list");

const PALETTE_ACTIONS = [
  { label: "View: Command Console", hint: "01", run: () => switchView("command") },
  { label: "View: Security & Approvals", hint: "02", run: () => switchView("security") },
  { label: "View: Versions & Flags", hint: "03", run: () => switchView("versions") },
  { label: "View: Audit Log", hint: "04", run: () => switchView("audit") },
  { label: "Action: Run Cyber Sentry Scan", hint: "sentry", run: () => document.getElementById("scan-btn").click() },
  { label: "Action: Create Config Snapshot", hint: "version", run: () => document.getElementById("snapshot-btn").click() },
  { label: "Persona: Switch to ULTRON", hint: "crimson", run: () => api("/api/persona", { method: "POST", body: JSON.stringify({ persona_id: "ultron" }) }).then(refreshAll) },
  { label: "Persona: Switch to JARVIS", hint: "cyan", run: () => api("/api/persona", { method: "POST", body: JSON.stringify({ persona_id: "jarvis" }) }).then(refreshAll) },
  { label: "Persona: Switch to FRIDAY", hint: "amber", run: () => api("/api/persona", { method: "POST", body: JSON.stringify({ persona_id: "friday" }) }).then(refreshAll) },
  { label: "Persona: Switch to TACTICAL", hint: "emerald", run: () => api("/api/persona", { method: "POST", body: JSON.stringify({ persona_id: "tactical" }) }).then(refreshAll) },
];

function renderPalette(query = "") {
  const q = query.trim().toLowerCase();
  paletteList.innerHTML = "";
  const matches = PALETTE_ACTIONS.filter((a) => !q || a.label.toLowerCase().includes(q) || a.hint.includes(q));
  matches.forEach((a) => {
    const btn = document.createElement("button");
    btn.className = "palette-item";
    btn.innerHTML = `<span>${a.label}</span><span class="hint">${a.hint}</span>`;
    btn.onclick = () => { closePalette(); a.run(); };
    paletteList.appendChild(btn);
  });
  if (q && !matches.length) {
    const runBtn = document.createElement("button");
    runBtn.className = "palette-item";
    runBtn.innerHTML = `<span>Run command: "${query}"</span><span class="hint">exec</span>`;
    runBtn.onclick = () => { closePalette(); switchView("command"); sendCommand(query); };
    paletteList.appendChild(runBtn);
  }
}

function openPalette() {
  paletteBackdrop.hidden = false;
  paletteInput.value = "";
  renderPalette();
  paletteInput.focus();
}

function closePalette() {
  paletteBackdrop.hidden = true;
}

document.getElementById("palette-btn").addEventListener("click", openPalette);
paletteBackdrop.addEventListener("click", (e) => { if (e.target === paletteBackdrop) closePalette(); });
paletteInput.addEventListener("input", (e) => renderPalette(e.target.value));
paletteInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter") {
    const first = paletteList.querySelector(".palette-item");
    if (first) first.click();
  }
});
document.addEventListener("keydown", (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
    e.preventDefault();
    paletteBackdrop.hidden ? openPalette() : closePalette();
  } else if (e.key === "Escape" && !paletteBackdrop.hidden) {
    closePalette();
  }
});

(async () => {
  await refreshAll();
  if (state.status?.persona?.greeting) {
    addMessage(state.status.persona.greeting, "bot", `v${state.status.version} | boot`);
  }
})();
