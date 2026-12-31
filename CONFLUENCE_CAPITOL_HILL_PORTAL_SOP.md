# CONFLUENCE SOP: Capitol Hill Airspace Portal & Daily Explorer

- **Space Key & Reference:** `CAPITOL-HILL / Operations / SOP-01`
- **Project / Workstream:** Capitol Hill Airspace Portal (`capitol-hill-airspace` / AssistantYou `AY-3`)
- **Last Updated:** 2026-12-30
- **Live Hosting URLs:**
  - Main Portal: `https://capitol-hill-airspace.web.app/`
  - Daily Planes & Noise Explorer: `https://capitol-hill-airspace.web.app/explorer.html`
  - Metadata JSON: `https://capitol-hill-airspace.web.app/data/meta.json`
- **Source Repositories:**
  - Portal Hosting Repo: `https://github.com/oncoapop/capitol_hill_airspace` (`main`)
  - Upstream Analysis & Acquisition Repo: `https://github.com/oncoapop/flight-tracker`

---

## 1. Platform Architecture

The portal is a zero-backend static web application hosted on **Firebase Hosting** (`capitol-hill-airspace`) with security headers enforced via `firebase.json`.

- **`public/index.html`**: Main community/regulator briefing portal summarizing the Jan 2025 – Aug 2026 independent `adsb.lol` trajectory study, official NAV CANADA VAMP charts, side-by-side live radar embeds (YVR WebTrak + Capitol Hill OpenSky tracker), reporting form, and regulatory directory.
- **`public/explorer.html`**: Interactive Daily Planes & Noise Explorer powered by static JSON exports under `public/data/` (`daily_summary.json`, `meta.json`, and `months/2026-06.json`–`2026-12.json`).
- **`scripts/build_explorer_data.py`** combines adsb.lol passage extracts with summer policy dispositions, summer selected peaks and fall WebTrak candidate comparisons.
- **PWA Assets**: `public/site.webmanifest` (`display: standalone`), `public/sw.js` (network-first Service Worker), `icon-192.png`, `icon-512.png`, `icon-512-maskable.png`.

---

## 2. Data Integrity, Press-Scrutiny & Security Controls

1. **Passages and coverage**
   - Check the 35,437 archived passages and 5,122 usable comparisons against the [release summary](README.md). Summer row details cover selected peaks only. The fall table includes 4,225 candidates from 11,242 passages.
   - Check September 5 for unavailable sound data, September 7 for two usable comparisons and December 30 for a partial archive day ending at 16:00 Vancouver time (with December 15 now complete at 99 passages / 19 selected peaks).
2. **Selection and attribution**
   - Check the 2,396 selected peaks and 800 at or above 60 dBA. Include the sensitivity analysis with three suspected artifacts and keep both source type codes in the export.
   - Check the 58.6 dBA median and 56.4–60.8 dBA IQR. Present 219 conflicting and 39 unavailable type comparisons separately.
3. **Reader guidance**
   - Every expanded row verification drawer states that outdoor 1-second NMT readings are screening measurements and require YVR ANOMS reconciliation for formal attribution.
   - OpenSky tracker attribution explicitly describes it as an automated OpenSky Network API collector (`1.5 km` radius).
4. **HTTP Security Headers (`firebase.json`):**
   - `X-Content-Type-Options: nosniff`
   - `X-Frame-Options: SAMEORIGIN`
   - `X-XSS-Protection: 1; mode=block`
   - `Referrer-Policy: strict-origin-when-cross-origin`
5. **UTF-8 File Encoding Invariant:**
   - All `.html`, `.json`, `.js`, `.md`, `.py`, and `.webmanifest` edits must use UTF-8 without BOM (never PowerShell `Set-Content`).

---

## 3. Standard Deployment & Verification Pipeline (`E:\CODEX\capitol-hill-airspace`)

All builds, verification runs, Firebase deployments, and Git commands must execute on local SSD (`E:\`), never directly on Google Drive (`H:\`).

1. **Rebuild JSON Data (when upstream data updates):**
   ```powershell
   C:\Users\damia\.local\bin\uv.exe run --link-mode=copy --with tzdata python E:\CODEX\capitol-hill-airspace\scripts\build_explorer_data.py
   ```
2. **Multi-Platform Responsive & PWA Verification (`5 Target Viewports`):**
   - Verified viewports: iPhone 14 Pro (`393x852`), iPhone SE (`375x667`), Android Pixel 7 (`412x915`), Windows Desktop (`1920x1080`), MacBook Air (`1440x900`).
   - Run:
     ```powershell
     C:\Users\damia\.local\bin\uv.exe run --link-mode=copy --with playwright python E:\CODEX\capitol-hill-airspace\scripts\verify_site.py
     ```
   - Expected pass criteria: `0` BOMs/mojibake, `0` local 404s, `0` JS errors, `scrollWidth <= innerWidth` on all 5 viewports for both `/index.html` and `/explorer.html`, functional filter/drawer/date-switch assertions pass, `sw_active=True`.
3. **Deploy to Firebase Hosting:**
   ```powershell
   Set-Location E:\CODEX\capitol-hill-airspace
   firebase deploy --only hosting
   ```
4. **Git Checkpoint (`.netrc` at `E:/CODEX/.netrc`):**
   ```powershell
   $env:NETRC = "E:/CODEX/.netrc"
   $env:GCM_INTERACTIVE = "false"
   $env:GIT_TERMINAL_PROMPT = 0
   git add .
   git commit -m "checkpoint: <summary>"
   git push origin main
   ```
5. **Google Drive Backup Mirror (`H:\`):**
   ```powershell
   robocopy "E:\CODEX\capitol-hill-airspace" "h:\My Drive\Projects\Aircraft-Noise Burnaby" /E /XD .firebase node_modules .git /XF firebase-debug.log
   ```
