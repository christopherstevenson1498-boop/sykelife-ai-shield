# Sykelife™ AI Shield 🛡️

**Next-Gen AI-powered Scam · Phishing · Hacker · Malware Detection**

Powered by Claude AI · Deployable on Render · Runs on macOS, Windows, Linux, iOS, Android & Web

---

## 🚀 Quick Start (Local)

### 1. Get Your API Key
Go to [console.anthropic.com](https://console.anthropic.com) and create an API key.

### 2. Set Up Environment
```bash
cp .env.example .env
# Edit .env and paste your ANTHROPIC_API_KEY
```

### 3. Run the App

**macOS / Linux:**
```bash
chmod +x start_mac_linux.sh
./start_mac_linux.sh
```

**Windows:**
```
Double-click start_windows.bat
```

**Or directly with Python:**
```bash
python3 start.py
```

The app opens automatically at **http://localhost:5000**

---

## ☁️ Deploy to Render (Free Cloud Hosting)

1. Push this folder to a GitHub repo
2. Go to [render.com](https://render.com) → New → Web Service
3. Connect your GitHub repo
4. Render auto-detects `render.yaml` — click **Deploy**
5. In Render dashboard → Environment → Add `ANTHROPIC_API_KEY`
6. Your app is live at `https://your-app-name.onrender.com` 🎉

> The included `render.yaml` handles everything automatically.

---

## 🧩 Browser Extension Install

**Chrome / Edge / Brave:**
1. Go to `chrome://extensions/`
2. Enable "Developer Mode" (top right)
3. Click "Load Unpacked"
4. Select the `extension/` folder
5. Update `API_BASE` in `extension/content.js` to your Render URL

**Firefox:**
1. Go to `about:debugging`
2. Click "Load Temporary Add-on"
3. Select `extension/manifest.json`

---

## 📱 Mobile (iOS & Android)

Since the backend is a web API deployed on Render, mobile access is automatic:

- **Web App:** Open your Render URL in Safari/Chrome — it's fully responsive
- **iOS PWA:** In Safari → Share → "Add to Home Screen" for app-like experience
- **Android PWA:** In Chrome → Menu → "Add to Home Screen"
- **Native App (advanced):** Use React Native or Flutter, point API calls to your Render URL

---

## 🔍 What It Can Analyze

| Input | Examples |
|-------|---------|
| 🔗 URLs / Links | `https://paypal-secure-login.xyz` |
| 📧 Emails | `support@amaz0n-help.net` |
| 📱 Phone Numbers | `+1 800 555 0199` |
| 👤 Usernames / Profiles | `@username` on Instagram, TikTok, X |
| ₿ Crypto Wallets | `0x742d35Cc6634C0532925a3b8D4C9E2f9B1E4c5A` |
| 💬 Messages / Texts | Paste any suspicious message |
| 🌐 Domains | `totally-real-bank.com` |
| 📷 Images | Screenshots, profile photos, documents |

---

## 🎨 Risk Levels

| Badge | Level | Meaning |
|-------|-------|---------|
| ✅ | Safe / Low | Appears legitimate |
| ⚠️ | Warning / Medium | Suspicious — proceed with caution |
| ❌ | Danger / High | Likely scam/phishing/malware |

---

## 🏗️ Project Structure

```
sykelife-ai-shield/
├── backend/
│   ├── app.py              ← Flask API server
│   ├── requirements.txt    ← Python dependencies
│   └── shield.db           ← SQLite database (auto-created)
├── frontend/
│   ├── templates/
│   │   └── index.html      ← Main web UI
│   └── static/
│       ├── css/main.css    ← Styles (dark green theme)
│       ├── js/main.js      ← Frontend logic
│       └── images/
│           └── logo-eye.png ← Sykelife™ eye logo
├── extension/
│   ├── manifest.json       ← Browser extension config
│   ├── content.js          ← Page scanning script
│   └── popup.html          ← Extension popup UI
├── render.yaml             ← Render deployment config
├── start.py                ← Cross-platform launcher
├── start_windows.bat       ← Windows launcher
├── start_mac_linux.sh      ← macOS/Linux launcher
├── .env.example            ← Environment template
└── README.md               ← This file
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/analyze` | Analyze text (URL, email, message, etc.) |
| POST | `/api/analyze-image` | Analyze uploaded image (base64) |
| POST | `/api/flag` | Community report a threat |
| GET | `/api/stats` | Get scan statistics |
| GET | `/api/recent-threats` | Get recent threat feed |
| GET | `/api/health` | Health check |

**Example request:**
```bash
curl -X POST https://your-app.onrender.com/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"input": "https://suspicious-site.xyz", "type": "url"}'
```

---

## 🛠️ Tech Stack

- **Backend:** Python 3.11, Flask, SQLite, Gunicorn
- **AI:** Anthropic Claude (claude-sonnet-4)
- **Frontend:** HTML5, CSS3 (custom dark green theme), Vanilla JS
- **Deployment:** Render (cloud), local on any OS
- **Extension:** Chrome Manifest V3

---

## 🔐 Privacy

- No data is sold or shared
- Scanned inputs are stored locally (SQLite) for community threat tracking only
- Image data is not persistently stored
- You can self-host for 100% privacy

---

*Sykelife™ AI Shield — Detect. Protect. Expose.*
