# ==============================================================================
# 1-Click Deployment Script to Google Cloud Run (Windows PowerShell)
# ==============================================================================

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "Deploying Capitol Hill Airspace Observatory to GCP Cloud Run" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan

if (-not (Get-Command gcloud -ErrorAction SilentlyContinue)) {
    Write-Host "Error: 'gcloud' CLI was not found on your PATH." -ForegroundColor Red
    Write-Host "Please install Google Cloud SDK: https://cloud.google.com/sdk/docs/install" -ForegroundColor Yellow
    exit 1
}

$SERVICE_NAME = "capitol-hill-airspace"
$REGION = "northamerica-northeast1" # Montreal (Low latency for Canada), or 'us-west1' (Oregon)

Write-Host "Deploying service '$SERVICE_NAME' in region '$REGION'..." -ForegroundColor Green
Write-Host "Cost: $0.00/mo under GCP Free Tier (scales to 0 when idle)." -ForegroundColor Yellow
Write-Host ""

gcloud run deploy $SERVICE_NAME `
    --source . `
    --region $REGION `
    --platform managed `
    --allow-unauthenticated `
    --port 8080 `
    --memory 256Mi `
    --cpu 1

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "==========================================================" -ForegroundColor Green
    Write-Host "SUCCESS! Your site is live on Google Cloud Platform!" -ForegroundColor Green
    Write-Host "==========================================================" -ForegroundColor Green
} else {
    Write-Host ""
    Write-Host "Deployment encountered an error. Please check the logs above." -ForegroundColor Red
}
