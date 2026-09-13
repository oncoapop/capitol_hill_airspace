# Capitol Hill Airspace Observatory

An independent, empirical, data-driven civic advocacy platform for residents of **Capitol Hill and Burnaby, BC**, documenting the verified flight path and altitude changes following YVR's 27 November 2025 arrival route redesign.

Based on 573 usable days of public `adsb.lol` records analyzed by **Damian Yap, PhD** (*Aircraft Overflight of Capitol Hill, Burnaby, Jan 2025–Aug 2026*).

---

## Key Verified Findings Featured
1. **10x Surge**: Summit arrivals (<500m horizontally) rose from **2.2/day** to a peak of **22.0/day** in August 2026.
2. **-2,337 ft Lower**: Arriving airliners plunge to **5,338 ft MSL** (from 7,675 ft) and are **0.74 km closer** to the summit (1.52 km direct distance).
3. **9.3 min Median Interval**: Rapid succession, with **25% of gaps being <= 4 minutes**.
4. **Night Curfew Disruption**: Averaging **3.9 flights/night** between 11:00 PM and 6:00 AM.
5. **Acoustic Power**: Inverse-square law calculation shows a **+3.8x acoustic energy surge** at ground level.

---

## Included Features
- **Data-Driven Visualizations**: Interactive SVG elevation cross-section schematic recreating page 2 of the study.
- **Official Google Form Integration**: Direct link and embedded reporting form for residents to log overflights.
- **1-Click Complaint Generator**: Pre-formatted, formal submissions citing the specific data points for:
  - **YVR Airport Noise Management Office** (`noise@yvr.ca`)
  - **Nav Canada Airspace Consultations** (`service@navcanada.ca`)
  - **Transport Canada Civil Aviation** (`mintc@tc.gc.ca`)
  - **City of Burnaby Mayor & Council** (`mayor@burnaby.ca`, `clerks@burnaby.ca`)
- **Direct Contact Directory**: Addresses, phone numbers, and emails for all four regulatory bodies.

---

## How to Test Locally
Double-click `public/index.html` to open directly in Google Chrome, Microsoft Edge, or Firefox. No server or build step required.

---

## Deploying to Google Cloud Platform (GCP)

### Prerequisites
1. You have a Google Cloud Platform account / subscription.
2. The Google Cloud SDK (`gcloud`) is installed on your computer. (If not, run `winget install Google.CloudSDK` in PowerShell or download from [cloud.google.com/sdk](https://cloud.google.com/sdk)).

### Deploy in 1 Command
Run the included deployment script:

**On Windows (PowerShell):**
```powershell
.\deploy-gcp.ps1
```

**On Linux / Mac / Google Cloud Shell:**
```bash
chmod +x deploy-gcp.sh
./deploy-gcp.sh
```

### What Happens During Deployment:
1. `gcloud run deploy` packages this lightweight project into a secure **Nginx Alpine container** (~18 MB).
2. GCP Cloud Run builds and deploys the container in region `northamerica-northeast1` (Montreal) or `us-west1` (Oregon).
3. GCP assigns a live **`https://capitol-hill-airspace-[xyz].run.app`** URL with automatic Google-managed SSL.
4. **Cost**: **$0.00 / month**. Cloud Run scales to zero instances when nobody is browsing, falling entirely within GCP's permanent Free Tier (2 million requests/month free).

### Mapping a Custom Domain (Optional)
To point your own domain (e.g. `capitolhillairspace.ca` or `burnabynoise.org`):
1. In the GCP Console, navigate to **Cloud Run** > **Custom Domains**.
2. Click **Add Mapping** and select the `capitol-hill-airspace` service.
3. Follow the DNS instructions to add the CNAME / A records at your domain registrar. GCP will provision a free SSL certificate automatically within minutes.
