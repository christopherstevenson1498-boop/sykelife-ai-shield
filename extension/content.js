/* Sykelife™ AI Shield — Content Script
   Runs on every page, scans for suspicious indicators in real-time */

const API_BASE = "https://sykelife-ai-shield.onrender.com"; // Change to your Render URL

let warningBannerShown = false;

// ── Auto-scan current URL ────────────────────────────────────────────────────
async function scanCurrentPage() {
  const url = window.location.href;
  if (url.startsWith("chrome://") || url.startsWith("about:")) return;

  try {
    const res = await fetch(`${API_BASE}/api/analyze`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ input: url, type: "url" })
    });
    const data = await res.json();
    if (!data.error && (data.verdict === "danger" || data.verdict === "warning")) {
      showWarningBanner(data);
    }
  } catch (e) {
    // Silent fail — don't interrupt browsing
  }
}

// ── Warning Banner ───────────────────────────────────────────────────────────
function showWarningBanner(data) {
  if (warningBannerShown) return;
  warningBannerShown = true;

  const isDanger = data.verdict === "danger";
  const banner = document.createElement("div");
  banner.id = "sykelife-shield-banner";
  banner.innerHTML = `
    <div style="
      position:fixed; top:0; left:0; right:0; z-index:2147483647;
      background:${isDanger ? "#1a0005" : "#1a1000"};
      border-bottom:2px solid ${isDanger ? "#ff2244" : "#ffaa00"};
      color:${isDanger ? "#ff2244" : "#ffaa00"};
      font-family:'Courier New',monospace;
      padding:12px 20px;
      display:flex; align-items:center; gap:16px;
      box-shadow: 0 4px 20px ${isDanger ? "rgba(255,34,68,0.4)" : "rgba(255,170,0,0.3)"};
    ">
      <span style="font-size:1.4rem">${isDanger ? "❌" : "⚠️"}</span>
      <div style="flex:1">
        <strong style="font-size:0.95rem">Sykelife™ AI Shield: ${isDanger ? "DANGER DETECTED" : "WARNING"}</strong>
        <div style="font-size:0.8rem; opacity:0.85; margin-top:3px">${data.summary || "This page may be unsafe."}</div>
        ${data.community_reports > 0 ? `<div style="font-size:0.75rem; color:#ffaa00; margin-top:2px">🚩 Flagged by ${data.community_reports} users</div>` : ""}
      </div>
      <span style="font-size:0.8rem; background:${isDanger ? "rgba(255,34,68,0.2)" : "rgba(255,170,0,0.15)"}; padding:4px 10px; border-radius:4px; border:1px solid currentColor;">Risk: ${data.risk_score}/100</span>
      <button onclick="document.getElementById('sykelife-shield-banner').remove()" style="
        background:transparent; border:1px solid currentColor;
        color:inherit; padding:4px 12px; cursor:pointer; border-radius:4px; font-size:0.8rem;
      ">✕ Dismiss</button>
    </div>
  `;
  document.documentElement.insertBefore(banner, document.documentElement.firstChild);
}

// ── Scan on load ─────────────────────────────────────────────────────────────
if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", scanCurrentPage);
} else {
  scanCurrentPage();
}

// ── Listen for messages from popup ───────────────────────────────────────────
chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (msg.action === "getPageUrl") {
    sendResponse({ url: window.location.href });
  }
});
