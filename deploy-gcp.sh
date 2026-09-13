#!/usr/bin/env bash
set -e

SERVICE_NAME="capitol-hill-airspace"
REGION="northamerica-northeast1"

echo "=========================================================="
echo "Deploying Capitol Hill Airspace Observatory to GCP Cloud Run"
echo "=========================================================="

gcloud run deploy "$SERVICE_NAME" \
    --source . \
    --region "$REGION" \
    --platform managed \
    --allow-unauthenticated \
    --port 8080 \
    --memory 256Mi \
    --cpu 1

echo ""
echo "Deployment Complete! Check the HTTPS URL provided above."
