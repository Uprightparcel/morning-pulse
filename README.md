# 🌓 Morning Pulse — Local Morning Dashboard (Dark Mode)

A fast, dark Streamlit dashboard that shows fresh headlines for **Tech**, **Economy/Finance**, **Robotics/AI**, and **General news**, plus a **markets snapshot** for your watchlist.

## ✨ Features
- Dark mode by default (customizable via `.streamlit/config.toml`)
- Curated default RSS feeds (uses Google News + trusted publishers)
- Quick **Markets snapshot** via `yfinance` (stocks, indexes, crypto)
- Sidebar controls for **watchlist**, **articles per source**, and **time window**
- Easy to customize feeds in `sources.yaml`
- One-click refresh button

---

## 🚀 Setup (Windows — recommended steps)

1. **Install Python** (3.10+). Get it from the Microsoft Store or python.org. During install, check “Add Python to PATH”.
2. **Unzip this folder** somewhere you'll keep it (e.g. `Documents\MorningPulse`).  
3. **Open PowerShell** in that folder and run:
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   python -m streamlit run app.py
   ```
   Your default browser will open the dashboard.
4. **Pin it** (optional): set this page as your browser **home/start page** so it appears whenever you open the browser.

### Start automatically when you log in (Windows)
1. Make sure the app runs by double‑clicking `start-windows.bat` (it will use `venv` if present).
2. Press `Win + R`, type `shell:startup`, hit Enter. This opens your **Startup** folder.
3. Right‑click → **New > Shortcut**. Browse to `start-windows.bat` in this folder and create the shortcut.
4. Now the dashboard will launch at login.

> Tip: If SmartScreen warns about `.bat`, choose *More info → Run anyway*. It only calls `python -m streamlit run app.py`.

---

## 🍏 Setup (macOS)

1. Install **Python 3** (via Xcode Command Line Tools, Homebrew, or python.org).  
   With Homebrew: `brew install python`
2. Open Terminal in the project folder:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   python3 -m streamlit run app.py
   ```
3. (Optional) To auto‑start at login:  
   - Right‑click `start-mac.command` → **Open** (first time to bypass Gatekeeper).  
   - Go to **System Settings → General → Login Items → Open at Login** → add `start-mac.command`.

---

## 🛠️ Customize

- **Feeds**: edit `sources.yaml`. Add/remove RSS URLs under each section.  
- **Watchlist**: change it in the sidebar or in `sources.yaml` (tickers like `NVDA`, `^GSPC`, `BTC-USD`).  
- **Theme**: tweak `.streamlit/config.toml` (colors, dark/light).  
- **Articles per source**: adjust the slider in the app (saves per run).

If a site blocks RSS or returns few items, Google News queries in the defaults keep things fresh.

---

## ❓ Troubleshooting

- **Blank page / errors**: try the **Refresh** button or restart the app.  
- **Yahoo Finance throttling**: reduce the watchlist size; it updates each minute by default.  
- **Firewall pop‑up**: allow Python on first run so Streamlit can serve the page locally.  
- **Port conflict**: if something else is on port 8501, run:  
  ```bash
  streamlit run app.py --server.port 8502
  ```

---

## 📄 Files

- `app.py` — the Streamlit app
- `sources.yaml` — your RSS feeds + default tickers
- `requirements.txt` — Python libs to install
- `.streamlit/config.toml` — dark theme settings
- `start-windows.bat` — quick starter for Windows
- `start-mac.command` — quick starter for macOS

Enjoy your calmer, darker mornings ✨
