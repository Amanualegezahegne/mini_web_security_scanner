/**
 * script.js
 * Handles URL validation, API calls, and rendering the Security_Report.
 */

const API_BASE = "http://localhost:5000";
const MAX_URL_LENGTH = 2048;

// DOM refs
const form        = document.getElementById("scanForm");
const urlInput    = document.getElementById("urlInput");
const urlError    = document.getElementById("urlError");
const scanBtn     = document.getElementById("scanBtn");
const loader      = document.getElementById("loader");
const errorBanner = document.getElementById("errorBanner");
const errorMsg    = document.getElementById("errorBannerMsg");
const retryBtn    = document.getElementById("errorRetry");
const report      = document.getElementById("report");

// ── Validation ────────────────────────────────────────────────────────────────

function validateUrl(value) {
  if (!value || !value.trim()) return "URL is required";
  if (value.length > MAX_URL_LENGTH) return `URL must not exceed ${MAX_URL_LENGTH} characters`;
  try {
    const parsed = new URL(value);
    if (!["http:", "https:"].includes(parsed.protocol)) {
      return "Please enter a valid URL starting with http:// or https://";
    }
    if (!parsed.hostname) {
      return "Please enter a valid URL starting with http:// or https://";
    }
  } catch {
    return "Please enter a valid URL starting with http:// or https://";
  }
  return null; // valid
}

function showFieldError(msg) {
  urlError.textContent = msg || "";
  urlInput.classList.toggle("invalid", !!msg);
}

// ── UI state helpers ──────────────────────────────────────────────────────────

function setLoading(on) {
  loader.classList.toggle("hidden", !on);
  scanBtn.disabled = on;
}

function showBannerError(msg) {
  errorMsg.textContent = msg;
  errorBanner.classList.remove("hidden");
}

function hideBannerError() {
  errorBanner.classList.add("hidden");
}

function hideReport() {
  report.classList.add("hidden");
}

// ── Form submit ───────────────────────────────────────────────────────────────

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  hideBannerError();
  hideReport();

  const url = urlInput.value.trim();
  const err = validateUrl(url);
  if (err) {
    showFieldError(err);
    return;
  }
  showFieldError(null);

  setLoading(true);
  try {
    const res = await fetch(`${API_BASE}/api/scan`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url }),
    });

    const data = await res.json();

    if (!res.ok) {
      const label =
        res.status === 400 ? "Invalid URL" :
        res.status >= 500  ? "Server error" : "Scan failed";
      showBannerError(`${label}: ${data.error || "Unknown error"}. Please correct the input and try again.`);
      return;
    }

    renderReport(data);
  } catch (fetchErr) {
    showBannerError("Could not reach the scanner API. Make sure the backend is running and try again.");
  } finally {
    setLoading(false);
  }
});

retryBtn.addEventListener("click", () => {
  hideBannerError();
  urlInput.focus();
});

// ── Render helpers ────────────────────────────────────────────────────────────

function esc(str) {
  if (str == null) return "";
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function renderReport(data) {
  renderScore(data.score, data.risk_level);
  renderInfo(data.info);
  renderHttps(data.https);
  renderHeaders(data.headers);
  renderSsl(data.ssl);
  renderIssues(data.issues);
  report.classList.remove("hidden");
  report.scrollIntoView({ behavior: "smooth" });
}

// Score
function renderScore(score, riskLevel) {
  document.getElementById("scoreDisplay").textContent = `${score} / 100`;
  const badge = document.getElementById("riskBadge");
  badge.textContent = riskLevel;
  badge.className = "risk-badge";
  if (riskLevel === "High Risk")   badge.classList.add("risk-high");
  else if (riskLevel === "Medium Risk") badge.classList.add("risk-medium");
  else badge.classList.add("risk-low");
}

// Website info
function renderInfo(info) {
  const tbody = document.querySelector("#infoTable tbody");
  const rows = [
    ["Domain",      info.domain || "—"],
    ["IP Address",  info.ip_addresses?.join(", ") || "—"],
    ["Status Code", info.status_code ?? (info.error ? `Error: ${info.error}` : "—")],
    ["Server",      info.server || "Not disclosed"],
  ];
  tbody.innerHTML = rows
    .map(([label, val]) => `<tr><td>${esc(label)}</td><td>${esc(val)}</td></tr>`)
    .join("");
}

// HTTPS
function renderHttps(https) {
  const el = document.getElementById("httpsResult");
  const icon = https.pass ? "✓" : "✗";
  const cls  = https.pass ? "pass" : "fail";
  el.innerHTML = `<span class="${cls}">${icon} ${esc(https.status)}</span>`;
  if (https.error) {
    el.innerHTML += ` <small style="color:#94a3b8">(${esc(https.error)})</small>`;
  }
}

// Security headers
function renderHeaders(headerResult) {
  const list = document.getElementById("headersList");
  list.innerHTML = headerResult.headers.map((h) => {
    const icon  = h.status === "present" ? "✓" : h.status === "missing" ? "✗" : "—";
    const cls   = `badge-${h.status}`;
    const value = h.value ? `<div class="header-value">Value: ${esc(h.value)}</div>` : "";
    return `
      <li class="header-item">
        <div class="header-row">
          <span class="${cls}">${icon}</span>
          <span>${esc(h.name)}</span>
          <span class="${cls}" style="font-size:.8rem;font-weight:400">${h.status}</span>
        </div>
        ${value}
        <div class="header-desc">${esc(h.description)}</div>
      </li>`;
  }).join("");
}

// SSL
function renderSsl(ssl) {
  const container = document.getElementById("sslContent");

  if (!ssl.applicable) {
    container.innerHTML = `<p class="ssl-na">Not Applicable — target uses HTTP</p>`;
    return;
  }

  if (ssl.status === "Error") {
    container.innerHTML = `<p class="ssl-error">Error: ${esc(ssl.error)}</p>`;
    return;
  }

  const statusClass =
    ssl.status === "Valid"         ? "ssl-valid" :
    ssl.status === "Expiring Soon" ? "ssl-expiring-soon" : "ssl-expired";

  const mismatch = ssl.hostname_mismatch
    ? `<tr><td>Hostname Match</td><td style="color:#f87171">⚠ Mismatch</td></tr>`
    : "";

  container.innerHTML = `
    <table>
      <tbody>
        <tr><td>Status</td><td class="${statusClass}">${esc(ssl.status)}</td></tr>
        <tr><td>Subject</td><td>${esc(ssl.subject || "—")}</td></tr>
        <tr><td>Issuer</td><td>${esc(ssl.issuer || "—")}</td></tr>
        <tr><td>Valid From</td><td>${esc(ssl.valid_from || "—")}</td></tr>
        <tr><td>Expires On</td><td>${esc(ssl.expires_on || "—")}</td></tr>
        <tr><td>Days Remaining</td><td>${ssl.days_remaining ?? "—"}</td></tr>
        ${mismatch}
      </tbody>
    </table>`;
}

// Issues & recommendations
function renderIssues(issues) {
  const list = document.getElementById("issuesList");
  if (!issues || issues.length === 0) {
    list.innerHTML = `<li style="color:#4ade80">✓ No issues found — great security posture!</li>`;
    return;
  }
  list.innerHTML = issues.map((issue) => `
    <li class="issue-item">
      <div class="issue-check">${esc(issue.check)}</div>
      <div class="issue-status">Status: ${esc(issue.status)}</div>
      <div class="issue-rec">💡 ${esc(issue.recommendation)}</div>
    </li>`).join("");
}
