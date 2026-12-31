# Capitol Hill Airspace Information Portal

An independent, measurement-based civic portal for residents, press, and regulators reviewing aircraft overflight and ground-level noise data for **Capitol Hill, Burnaby, BC**.

- **Main Portal:** https://capitol-hill-airspace.web.app/
- **Daily Planes & Noise Explorer:** https://capitol-hill-airspace.web.app/explorer.html
- **Companion Telemetry & Acoustic Analysis Repo:** https://github.com/oncoapop/flight-tracker

---

## Evidence through December 30, 2026

The [original study](public/aircraft-overflight-capitol-hill-study.pdf) counts each aircraft once per usable day. Its tables give 700 likely commercial arrivals within 500 m in 317 days and 3,416 in 256 days, a 6.04-fold change. The difference between medians is 2,337 ft lower and 0.74 km closer. See the [corrections](https://capitol-hill-airspace.web.app/#study-corrections) for the original PDF’s inconsistent conclusion and acoustic interpretation.

The Explorer counts repeat passages within 1.5 km. Both periods now use adsb.lol. The earlier release combined the summer sample with OpenSky in fall, so its 3,168 selected rows are a different sample. The archive extracts contain 24,156 (Jan 2025–Aug 2026), 9,935 (Sep 1–Dec 15 UTC), and 1,346 (Dec 16–30 UTC) passages. The September 1 UTC archive adds 39 records to August 31 Vancouver time, and the December 16 UTC archive adds 40 records to December 15 Vancouver time.

| Vancouver dates in 2026 | Usable sound comparisons | Selected peaks | At least 60 dBA |
|---|---:|---:|---:|
| June 13 to August 31 | 1,245 | 565 | 205 |
| September 1 to December 30 | 3,877 | 1,831 | 595 |
| Combined | 5,122 | 2,396 | 800 |

The 33.4% share is conditional on selection. Of the 2,396 peaks, 774 exceeded 60 dBA, 96 reached 65 dBA and 248 fell in the 23:00–07:00 interval. The median was 58.6 dBA (IQR 56.4–60.8). Including three suspected calibration artifacts raises the maximum from 78.6 to 91.0 dBA and the count at or above 60 to 803. A station log is needed to verify the cause.

Type comparisons require matching codes from both sources. The sample includes 1,300 jet rows, 838 non-jet rows and 258 with conflicting or missing evidence. Timing and type agreement alone cannot establish which aircraft generated a sound. These selected windows cannot quantify a change in residential exposure.

The builder reads local upstream CSVs listed in [the script](scripts/build_explorer_data.py), including the summer disposition file alongside the selected rows. The public JSON supports summary checks. Rebuilding from the original measurements requires the upstream archives and analysis.

---

## Interactive Features & Architecture

- **Daily Planes & Noise Explorer (`public/explorer.html`):**
  - Static JSON architecture (`public/data/daily_summary.json`, `public/data/meta.json`, `public/data/months/2026-06.json`–`2026-12.json`) generated deterministically by `scripts/build_explorer_data.py`.
  - Daily totals count passages. The field `scr` counts usable central and reference comparisons. A null value denotes unavailable coverage. Partial days are flagged, and every day with readings covers selected windows only.
  - The inspector lists selected summer peaks or fall candidate rows. The CSV separates peak and closest approach timestamps in Vancouver time and UTC and preserves both type codes.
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
