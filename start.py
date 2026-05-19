#!/usr/bin/env python3
"""
Sykelife™ AI Shield — Cross-Platform Startup Script
Runs on macOS, Windows, Linux, and via Render (cloud)
"""

import os
import sys
import subprocess
import platform
import webbrowser
import time

def check_python():
    if sys.version_info < (3, 9):
        print("❌ Python 3.9+ required.")
        sys.exit(1)
    print(f"✅ Python {sys.version.split()[0]}")

def install_requirements():
    req = os.path.join(os.path.dirname(__file__), "backend", "requirements.txt")
    print("📦 Installing dependencies...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", req, "-q"])
    print("✅ Dependencies installed")

def check_api_key():
    key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not key:
        # Try loading from .env
        env_path = os.path.join(os.path.dirname(__file__), ".env")
        if os.path.exists(env_path):
            with open(env_path) as f:
                for line in f:
                    if line.startswith("ANTHROPIC_API_KEY="):
                        os.environ["ANTHROPIC_API_KEY"] = line.strip().split("=", 1)[1]
                        print("✅ API key loaded from .env")
                        return
        print("\n⚠️  ANTHROPIC_API_KEY not set!")
        print("   Option 1: Set environment variable: export ANTHROPIC_API_KEY=your_key")
        print("   Option 2: Create .env file (copy .env.example)")
        print("   Get your key at: https://console.anthropic.com\n")
        key = input("Paste your API key now (or press Enter to skip): ").strip()
        if key:
            os.environ["ANTHROPIC_API_KEY"] = key
            # Save to .env
            with open(env_path, "w") as f:
                f.write(f"ANTHROPIC_API_KEY={key}\n")
            print("✅ Key saved to .env")
        else:
            print("⚠️  Continuing without API key — analysis will fail until key is set.")
    else:
        print("✅ API key found")

def start_server():
    backend = os.path.join(os.path.dirname(__file__), "backend")
    port = int(os.environ.get("PORT", 5000))
    url = f"http://localhost:{port}"
    print(f"\n🛡️  Starting Sykelife™ AI Shield...")
    print(f"   Platform: {platform.system()} {platform.machine()}")
    print(f"   URL: {url}")
    print(f"   Press Ctrl+C to stop\n")

    # Open browser after short delay
    def open_browser():
        time.sleep(2)
        webbrowser.open(url)

    import threading
    threading.Thread(target=open_browser, daemon=True).start()

    # Start Flask
    app_path = os.path.join(backend, "app.py")
    env = os.environ.copy()
    env["FLASK_ENV"] = "development"
    subprocess.run([sys.executable, app_path], env=env)

if __name__ == "__main__":
    print("=" * 50)
    print("   Sykelife™ AI Shield — Startup")
    print("=" * 50)
    check_python()
    install_requirements()
    check_api_key()
    start_server()
