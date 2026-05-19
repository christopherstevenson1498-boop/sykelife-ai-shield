"""
Sykelife™ AI Shield — Backend API
Cross-platform scam/threat detection powered by Claude AI
Deploy on Render: https://render.com
"""

import os
import re
import json
import hashlib
import sqlite3
import datetime
import base64
from flask import Flask, request, jsonify, send_from_directory, render_template
from flask_cors import CORS
import anthropic

# ── App Setup ────────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, "..", "frontend")
STATIC_DIR = os.path.join(FRONTEND_DIR, "static")
TEMPLATE_DIR = os.path.join(FRONTEND_DIR, "templates")

app = Flask(__name__, static_folder=STATIC_DIR, template_folder=TEMPLATE_DIR)
CORS(app)

# ── Anthropic Client ─────────────────────────────────────────────────────────
client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY", ""))

# ── Database ─────────────────────────────────────────────────────────────────
DB_PATH = os.path.join(BASE_DIR, "shield.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        input_hash TEXT NOT NULL,
        input_type TEXT,
        input_value TEXT,
        risk_level TEXT,
        verdict TEXT,
        report_count INTEGER DEFAULT 1,
        first_seen TEXT,
        last_seen TEXT
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS community_flags (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        input_hash TEXT NOT NULL,
        flagged_at TEXT,
        flag_type TEXT
    )""")
    conn.commit()
    conn.close()

init_db()

# ── Helpers ───────────────────────────────────────────────────────────────────
def hash_input(value: str) -> str:
    return hashlib.sha256(value.strip().lower().encode()).hexdigest()

def get_community_count(input_hash: str) -> int:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT report_count FROM reports WHERE input_hash=?", (input_hash,))
    row = c.fetchone()
    conn.close()
    return row[0] if row else 0

def save_report(input_hash, input_type, input_value, risk_level, verdict):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    now = datetime.datetime.utcnow().isoformat()
    existing = c.execute("SELECT id, report_count FROM reports WHERE input_hash=?", (input_hash,)).fetchone()
    if existing:
        c.execute("UPDATE reports SET report_count=?, last_seen=? WHERE input_hash=?",
                  (existing[1] + 1, now, input_hash))
    else:
        c.execute("INSERT INTO reports VALUES (NULL,?,?,?,?,?,1,?,?)",
                  (input_hash, input_type, input_value[:300], risk_level, verdict, now, now))
    conn.commit()
    conn.close()

def flag_community(input_hash, flag_type="scam"):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    now = datetime.datetime.utcnow().isoformat()
    c.execute("INSERT INTO community_flags VALUES (NULL,?,?,?)", (input_hash, now, flag_type))
    existing = c.execute("SELECT id, report_count FROM reports WHERE input_hash=?", (input_hash,)).fetchone()
    if existing:
        c.execute("UPDATE reports SET report_count=? WHERE input_hash=?", (existing[1] + 1, input_hash))
    conn.commit()
    conn.close()

# ── AI Analysis ───────────────────────────────────────────────────────────────
SYSTEM_PROMPT = """You are Sykelife™ AI Shield — an expert cybersecurity AI specializing in detecting scams, phishing, malware, fake profiles, AI-generated content, crypto fraud, and all forms of online threats.

Analyze whatever is given and respond ONLY with a valid JSON object. No markdown, no extra text — pure JSON only.

Required JSON structure:
{
  "verdict": "safe" | "warning" | "danger",
  "risk_level": "low" | "medium" | "high",
  "risk_score": <integer 0-100>,
  "emoji": "✅" | "⚠️" | "❌",
  "summary": "<one sentence>",
  "reasons": ["<reason>", ...],
  "suspicious_patterns": ["<pattern>", ...],
  "similar_known_scams": ["<scam name>", ...],
  "recommendations": ["<action>", ...],
  "input_type_detected": "url|email|phone|username|crypto_wallet|message|domain|image|unknown",
  "domain_age_warning": true | false,
  "is_ai_generated": true | false | null,
  "urgency_language_detected": true | false,
  "fake_branding_detected": true | false
}

Detection priorities:
- Urgent / pressure language ("act now", "limited time", "you've won")
- Fake branding (logos, names mimicking real companies)
- Domain age (new domains = higher risk)
- Known phishing templates
- Suspicious crypto wallets or wallet drainer patterns
- Social media profile red flags (no posts, bought followers, new account)
- AI-generated image artifacts (deepfakes, face swaps, unnatural backgrounds)
- Phone/email spoofing patterns"""

def analyze_text(input_value: str, input_type: str = "auto") -> dict:
    msg = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": f"Analyze this (type hint: {input_type}):\n\n{input_value}"}]
    )
    raw = msg.content[0].text.strip()
    raw = re.sub(r"^```json\s*|^```\s*|\s*```$", "", raw, flags=re.MULTILINE).strip()
    return json.loads(raw)

def analyze_image(b64_data: str, media_type: str = "image/jpeg") -> dict:
    msg = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1000,
        system=SYSTEM_PROMPT,
        messages=[{
            "role": "user",
            "content": [
                {"type": "image", "source": {"type": "base64", "media_type": media_type, "data": b64_data}},
                {"type": "text", "text": "Analyze this image thoroughly: Is it AI-generated or a deepfake? Does it contain scam content, phishing screenshots, fake social profiles, suspicious messages, fraudulent branding, or any threats?"}
            ]
        }]
    )
    raw = msg.content[0].text.strip()
    raw = re.sub(r"^```json\s*|^```\s*|\s*```$", "", raw, flags=re.MULTILINE).strip()
    return json.loads(raw)

# ── Routes ────────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/analyze", methods=["POST"])
def analyze():
    data = request.get_json(silent=True) or {}
    input_value = data.get("input", "").strip()
    input_type = data.get("type", "auto")
    if not input_value:
        return jsonify({"error": "No input provided"}), 400

    input_hash = hash_input(input_value)
    community_count = get_community_count(input_hash)

    try:
        result = analyze_text(input_value, input_type)
        result["community_reports"] = community_count
        result["others_flagged"] = community_count > 0
        save_report(input_hash, result.get("input_type_detected", input_type),
                    input_value, result.get("risk_level"), result.get("verdict"))
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/analyze-image", methods=["POST"])
def api_analyze_image():
    data = request.get_json(silent=True) or {}
    b64 = data.get("image", "")
    media_type = data.get("media_type", "image/jpeg")
    if not b64:
        return jsonify({"error": "No image provided"}), 400
    if "," in b64:
        b64 = b64.split(",", 1)[1]

    input_hash = hash_input(b64[:100])
    community_count = get_community_count(input_hash)

    try:
        result = analyze_image(b64, media_type)
        result["community_reports"] = community_count
        result["others_flagged"] = community_count > 0
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/flag", methods=["POST"])
def flag():
    data = request.get_json(silent=True) or {}
    input_value = data.get("input", "").strip()
    flag_type = data.get("flag_type", "scam")
    if not input_value:
        return jsonify({"error": "No input"}), 400
    flag_community(hash_input(input_value), flag_type)
    return jsonify({"success": True, "message": "Thanks! Community report recorded."})

@app.route("/api/stats")
def stats():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    total = c.execute("SELECT COUNT(*) FROM reports").fetchone()[0]
    high = c.execute("SELECT COUNT(*) FROM reports WHERE risk_level='high'").fetchone()[0]
    flags = c.execute("SELECT COUNT(*) FROM community_flags").fetchone()[0]
    conn.close()
    return jsonify({"total_scanned": total, "high_risk_found": high, "community_flags": flags})

@app.route("/api/recent-threats")
def recent_threats():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    rows = c.execute("""
        SELECT input_type, risk_level, report_count, last_seen
        FROM reports WHERE risk_level IN ('medium','high')
        ORDER BY last_seen DESC LIMIT 20
    """).fetchall()
    conn.close()
    return jsonify([{"type": r[0], "risk": r[1], "reports": r[2], "seen": r[3]} for r in rows])

@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "service": "Sykelife™ AI Shield"})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"🛡️  Sykelife™ AI Shield — Running on http://0.0.0.0:{port}")
    app.run(debug=False, host="0.0.0.0", port=port)
