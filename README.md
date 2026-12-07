# Capitol Hill Airspace Information Portal

An independent, measurement-based civic portal for residents, press, and regulators reviewing aircraft overflight and ground-level noise data for **Capitol Hill, Burnaby, BC**.

- **Main Portal:** https://capitol-hill-airspace.web.app/
- **Daily Planes & Noise Explorer:** https://capitol-hill-airspace.web.app/explorer.html
- **Companion Telemetry & Acoustic Analysis Repo:** https://github.com/oncoapop/flight-tracker

---

## Verified Dataset Summary (Jan 2025 – Dec 6, 2026)

1. **Trajectory Archive (`adsb.lol` + OpenSky Network):**
   - **1 Jan 2025 – 31 Aug 2026:** `24,156` passages from `adsb.lol` open archives (`573` usable days in the independent study; arrivals within `500 m` of the summit increased from `2.21/day` before 27 Nov 2025 to `13.34/day` after and `22.0/day` in Aug 2026, median closest altitude dropping from `7,675 ft` to `5,338 ft`).
   - **1 Sep 2026 – 6 Dec 2026:** Recorded via the automated OpenSky Network API collector (`1.5 km` Capitol Hill zone; `6,827` overflights screened against YVR WebTrak from `8 Sep – 6 Dec 2026`, while `1–7 Sep 2026` reflects WebTrak's 90-day retention roll-off).
2. **Confederation Park NMT Acoustic Correlation (Jun 13 – Dec 6, 2026):**
   - **Combined clean uniquely linked events:** **`3,168`** (`565` from `13 Jun – 31 Aug 2026` `adsb.lol` + WebTrak; `2,603` from `8 Sep – 6 Dec 2026` OpenSky + WebTrak after excluding `7` scheduled `12:00`/`18:00` NMT calibration test tones `91.0–99.9 dBA`).
   - **Threshold metrics:** **`918`** events `>= 60.0 dBA` (`29.0%`; **`883`** strictly `> 60.0 dBA`), **`111`** events `>= 65.0 dBA`, **`307`** nighttime events (`23:00–07:00` Vancouver local time).
   - **Distribution:** Median peak **`58.0 dBA`** (`IQR 55.7–60.3 dBA`).
   - **Jet vs. Non-Jet Split:** Jets (widebody + narrowbody/biz): `1,700` linked (`526 >= 60.0 dBA`); Turboprops, helicopters & light aircraft: `1,468` linked (`392 >= 60.0 dBA`).

---

## Interactive Features & Architecture

- **Daily Planes & Noise Explorer (`public/explorer.html`):**
  - Static JSON architecture (`public/data/daily_summary.json`, `public/data/meta.json`, `public/data/months/2026-06.json`–`2026-12.json`) generated deterministically by `scripts/build_explorer_data.py`.
  - Interactive Chart.js daily timeline (`Noise Era Jun–Dec 2026`, `Fall Audit Sep–Dec 2026`, `Full 2-Year Jan 2025–Dec 2026`) with vertical reference markers at `2025-11-27` (VAMP launch) and `2026-09-01` (OpenSky transition) and explicit `Archive Coverage Gap` handling on `adsb.lol` outage dates (`2026-06-20`, `2026-07-12`).
  - Day Inspector with Prev/Next/Date Picker, `Latest` / `Busiest Day` / `Most >= 60 dBA` jumps, 24-hour local distribution chart, `Confirmed Noise Events` vs `All Overflights` mode toggle, filter pills (`All`, `>= 60 dBA`, `>= 65 dBA`, `Night (23–07)`, `All Jets`, `Widebody Jets`, `Turboprop / Local`), expandable per-flight verification drawers, and client-side CSV export.
- **PWA Installability:**
  - `public/site.webmanifest` (`display: standalone`, `#0c1d33` theme), `icon-192.png`, `icon-512.png`, `icon-512-maskable.png`, network-first `public/sw.js`, and `beforeinstallprompt` install button.

---

## Local Verification & Deployment (`E:\CODEX\capitol-hill-airspace`)

Never run builds, verification scripts, or Git operations on `H:\` (Google Drive stream). Work strictly on local SSD `E:\CODEX\capitol-hill-airspace`:

```powershell
# 1. Regenerate static explorer JSONs
C:\Users\damia\.local\bin\uv.exe run --link-mode=copy --with tzdata python scripts\build_explorer_data.py

# 2. Verify UTF-8 integrity, PWA manifest/SW, and 5-viewport Playwright layout (393x852, 375x667, 412x915, 1920x1080, 1440x900)
C:\Users\damia\.local\bin\uv.exe run --link-mode=copy --with playwright python scripts\verify_site.py

# 3. Deploy to Firebase Hosting
firebase deploy --only hosting
```

---

## Regulatory References & Portal Integrations
- **Official YVR WebTrak:** https://webtrak.emsbk.com/yvr5
- **Official YVR Noise Complaint Form:** https://complaint-ca.emsbk.com/yvr8 (`noise@yvr.ca`)
- **NAV CANADA VAMP Documentation:** `https://www.navcanada.ca/en/air-traffic/airspace-reviews/vancouver-airspace-modernization.aspx`
- **Community Google Form:** Embedded on `public/index.html#community-report`
