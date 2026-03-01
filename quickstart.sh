#!/bin/bash

# Quick Start Setup for Critical Minerals Targeting AI
# Usage: bash quickstart.sh

set -e

echo "🚀 Critical Minerals Targeting AI - Quick Start"
echo ""

# Check prerequisites
echo "Checking prerequisites..."

if ! command -v gcloud &> /dev/null; then
    echo "❌ gcloud CLI not found"
    echo "Install from: https://cloud.google.com/sdk/docs/install"
    exit 1
fi

if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found"
    exit 1
fi

if ! command -v git &> /dev/null; then
    echo "❌ Git not found"
    exit 1
fi

echo "✓ All prerequisites satisfied"
echo ""

# Step 1: Authenticate with GCP
echo "📝 Step 1: Authenticate with Google Cloud"
gcloud auth application-default login
echo "✓ Authenticated"
echo ""

# Step 2: Get/Create Project
echo "📝 Step 2: Select or create GCP Project"
echo "Current project:"
gcloud config get-value project
echo ""
read -p "Use this project? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Creating new project..."
    read -p "Enter project name: " PROJECT_NAME
    PROJECT_ID="${PROJECT_NAME// /-}-$(date +%s)"
    gcloud projects create "$PROJECT_ID" --name="$PROJECT_NAME"
    gcloud config set project "$PROJECT_ID"
fi

PROJECT_ID=$(gcloud config get-value project)
echo "Using project: $PROJECT_ID"
echo ""

# Step 3: Run automation script
echo "📝 Step 3: Setting up GCP Infrastructure"
cd infrastructure
bash setup_gcp.sh
cd -
echo ""

# Step 4: Install Python dependencies
echo "📝 Step 4: Installing Python Dependencies"
pip install -q -r etl/requirements.txt
echo "✓ Dependencies installed"
echo ""

# Step 5: Deploy Dataflow templates
echo "📝 Step 5: Deploying Dataflow Templates"
BUCKET="${PROJECT_ID}-minerals-ai-data"

if gsutil ls -b "gs://${BUCKET}" &> /dev/null; then
    echo "Deploying templates to gs://${BUCKET}..."
    cd etl
    python deploy_templates.py \
        --project="$PROJECT_ID" \
        --region=australia-southeast1 \
        --gcs-bucket="gs://${BUCKET}"
    cd -
    echo "✓ Templates deployed"
else
    echo "⚠ Bucket not yet created, skipping template deployment"
    echo "Run: python etl/deploy_templates.py --project=$PROJECT_ID --gcs-bucket=gs://${BUCKET}"
fi
echo ""

# Step 6: Quick verification
echo "📝 Step 6: Verification"
echo "Checking BigQuery datasets..."
bq ls --project_id="$PROJECT_ID"
echo ""
echo "Checking Cloud Storage buckets..."
gsutil ls -p "$PROJECT_ID" | head -5
echo ""

# Summary
echo "✅ Setup complete!"
echo ""
echo "📊 Project Configuration:"
echo "  Project ID: $PROJECT_ID"
echo "  Region: australia-southeast1"
echo "  Data Bucket: gs://${BUCKET}"
echo ""
echo "🎯 Next steps:"
echo ""
echo "  1. Upload sample GA drill hole CSV:"
echo "     gsutil cp your_drill_holes.csv gs://${BUCKET}/raw/ga_drill_holes/"
echo ""
echo "  2. Run the GA drill holes pipeline:"
echo "     cd etl && python -m pipelines.01_ga_drill_holes \\"
echo "       --input=gs://${BUCKET}/raw/ga_drill_holes/data.csv \\"
echo "       --output=${PROJECT_ID}:raw_data.ga_drill_holes \\"
echo "       --project=${PROJECT_ID} \\"
echo "       --staging-location=gs://${BUCKET}/dataflow/staging \\"
echo "       --temp-location=gs://${BUCKET}/dataflow/temp"
echo ""
echo "  3. Monitor job in Cloud Console:"
echo "     gcloud dataflow jobs list --region=australia-southeast1"
echo ""
echo "  4. Query results in BigQuery:"
echo "     bq query --use_legacy_sql=false \\"
echo "       'SELECT COUNT(*) FROM raw_data.ga_drill_holes'"
echo ""
echo "📖 Full documentation: docs/GCP_SETUP_GUIDE.md"
echo "🔗 Repository: https://github.com/yourusername/MineExplorer"
echo ""
