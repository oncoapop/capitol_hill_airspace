# ==============================================================================
# Deploy to Google Firebase Hosting (Part of Google Cloud Platform)
# ==============================================================================

Write-Host '==========================================================' -ForegroundColor Cyan
Write-Host 'Deploying to Firebase Hosting (Google Cloud Platform)' -ForegroundColor Cyan
Write-Host '==========================================================' -ForegroundColor Cyan

# Check if firebase is available
if (Get-Command firebase -ErrorAction SilentlyContinue) {
    Write-Host 'Logging in to Firebase...' -ForegroundColor Green
    firebase login
    Write-Host 'Deploying hosting site...' -ForegroundColor Green
    firebase deploy --only hosting
} elseif (Get-Command npx -ErrorAction SilentlyContinue) {
    Write-Host 'Using npx firebase-tools...' -ForegroundColor Green
    npx firebase-tools login
    npx firebase-tools deploy --only hosting
} else {
    Write-Host 'Firebase CLI is not yet installed.' -ForegroundColor Yellow
    Write-Host 'You can install it via: winget install Firebase.CLI' -ForegroundColor Yellow
}
