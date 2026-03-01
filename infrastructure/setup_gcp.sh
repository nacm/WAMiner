#!/bin/bash

# GCP Project Setup Script for Critical Minerals Targeting AI
# This script initializes a GCP project with necessary resources

set -e

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${YELLOW}=== GCP Project Setup for Critical Minerals AI ===${NC}"

# Check if gcloud CLI is installed
if ! command -v gcloud &> /dev/null; then
    echo -e "${RED}Error: gcloud CLI not found. Please install it from https://cloud.google.com/sdk/docs/install${NC}"
    exit 1
fi

# Get project ID from user or environment
PROJECT_ID="${GCP_PROJECT_ID}"
if [ -z "$PROJECT_ID" ]; then
    echo -e "${YELLOW}Enter your GCP Project ID:${NC}"
    read -r PROJECT_ID
fi

if [ -z "$PROJECT_ID" ]; then
    echo -e "${RED}Error: Project ID cannot be empty${NC}"
    exit 1
fi

REGION="australia-southeast1"  # Sydney, Australia
BUCKET_NAME="${PROJECT_ID}-minerals-ai-data"
DATAFLOW_BUCKET="${PROJECT_ID}-dataflow-templates"

echo -e "${GREEN}Setting up project: $PROJECT_ID${NC}"
echo -e "${GREEN}Region: $REGION${NC}"

# Set the project
gcloud config set project "$PROJECT_ID"

# Enable required APIs
echo -e "${YELLOW}Enabling required GCP APIs...${NC}"
gcloud services enable \
    storage-api.googleapis.com \
    bigquery.googleapis.com \
    dataflow.googleapis.com \
    aiplatform.googleapis.com \
    run.googleapis.com \
    cloudfunctions.googleapis.com \
    firestore.googleapis.com \
    cloudlogging.googleapis.com \
    monitoring.googleapis.com \
    artifact-registry.googleapis.com \
    container.googleapis.com \
    compute.googleapis.com

echo -e "${GREEN}✓ APIs enabled${NC}"

# Create Cloud Storage buckets
echo -e "${YELLOW}Creating Cloud Storage buckets...${NC}"

# Main data bucket
if gsutil ls -b "gs://${BUCKET_NAME}" &> /dev/null; then
    echo -e "${YELLOW}Bucket gs://${BUCKET_NAME} already exists${NC}"
else
    gsutil mb -l "$REGION" "gs://${BUCKET_NAME}"
    echo -e "${GREEN}✓ Created gs://${BUCKET_NAME}${NC}"
fi

# Dataflow templates bucket
if gsutil ls -b "gs://${DATAFLOW_BUCKET}" &> /dev/null; then
    echo -e "${YELLOW}Bucket gs://${DATAFLOW_BUCKET} already exists${NC}"
else
    gsutil mb -l "$REGION" "gs://${DATAFLOW_BUCKET}"
    echo -e "${GREEN}✓ Created gs://${DATAFLOW_BUCKET}${NC}"
fi

# Create bucket structure
echo -e "${YELLOW}Setting up bucket directories...${NC}"
gsutil -m cp /dev/null "gs://${BUCKET_NAME}/raw/ga_drill_holes/.keep"
gsutil -m cp /dev/null "gs://${BUCKET_NAME}/raw/gswa_faults/.keep"
gsutil -m cp /dev/null "gs://${BUCKET_NAME}/raw/geophysical/.keep"
gsutil -m cp /dev/null "gs://${BUCKET_NAME}/raw/landgate_tenements/.keep"
gsutil -m cp /dev/null "gs://${BUCKET_NAME}/raw/sentinel2/.keep"
gsutil -m cp /dev/null "gs://${BUCKET_NAME}/processed/features/.keep"
gsutil -m cp /dev/null "gs://${BUCKET_NAME}/processed/models/.keep"

echo -e "${GREEN}✓ Bucket directories created${NC}"

# Create BigQuery datasets
echo -e "${YELLOW}Creating BigQuery datasets...${NC}"

bq mk --dataset \
    --description "Raw data from external sources" \
    --location="$REGION" \
    --project_id="$PROJECT_ID" \
    raw_data || echo -e "${YELLOW}Dataset raw_data already exists${NC}"

bq mk --dataset \
    --description "Feature store with engineered features" \
    --location="$REGION" \
    --project_id="$PROJECT_ID" \
    feature_store || echo -e "${YELLOW}Dataset feature_store already exists${NC}"

bq mk --dataset \
    --description "ML models and predictions" \
    --location="$REGION" \
    --project_id="$PROJECT_ID" \
    ml_models || echo -e "${YELLOW}Dataset ml_models already exists${NC}"

echo -e "${GREEN}✓ BigQuery datasets created${NC}"

# Create Artifact Registry repository for Docker images
echo -e "${YELLOW}Creating Artifact Registry repository...${NC}"

gcloud artifacts repositories create minerals-ai \
    --repository-format=docker \
    --location="$REGION" \
    --description "Docker images for Critical Minerals AI" \
    2>/dev/null || echo -e "${YELLOW}Repository already exists${NC}"

echo -e "${GREEN}✓ Artifact Registry repository created${NC}"

# Create service accounts
echo -e "${YELLOW}Creating service accounts...${NC}"

# Dataflow service account
gcloud iam service-accounts create dataflow-sa \
    --display-name="Dataflow Pipeline Service Account" \
    2>/dev/null || echo -e "${YELLOW}Service account dataflow-sa already exists${NC}"

# Cloud Run service account
gcloud iam service-accounts create cloudrun-sa \
    --display-name="Cloud Run API Service Account" \
    2>/dev/null || echo -e "${YELLOW}Service account cloudrun-sa already exists${NC}"

# Grant permissions to Dataflow service account
echo -e "${YELLOW}Granting IAM roles...${NC}"

DATAFLOW_SA="dataflow-sa@${PROJECT_ID}.iam.gserviceaccount.com"
CLOUDRUN_SA="cloudrun-sa@${PROJECT_ID}.iam.gserviceaccount.com"

gcloud projects add-iam-policy-binding "$PROJECT_ID" \
    --member="serviceAccount:${DATAFLOW_SA}" \
    --role="roles/dataflow.worker" \
    --quiet

gcloud projects add-iam-policy-binding "$PROJECT_ID" \
    --member="serviceAccount:${DATAFLOW_SA}" \
    --role="roles/storage.objectAdmin" \
    --quiet

gcloud projects add-iam-policy-binding "$PROJECT_ID" \
    --member="serviceAccount:${DATAFLOW_SA}" \
    --role="roles/bigquery.dataEditor" \
    --quiet

gcloud projects add-iam-policy-binding "$PROJECT_ID" \
    --member="serviceAccount:${CLOUDRUN_SA}" \
    --role="roles/bigquery.dataViewer" \
    --quiet

gcloud projects add-iam-policy-binding "$PROJECT_ID" \
    --member="serviceAccount:${CLOUDRUN_SA}" \
    --role="roles/storage.objectViewer" \
    --quiet

echo -e "${GREEN}✓ IAM roles assigned${NC}"

# Create Firestore database
echo -e "${YELLOW}Creating Firestore database...${NC}"

gcloud firestore databases create --region="${REGION}" --type=firestore-native \
    2>/dev/null || echo -e "${YELLOW}Firestore database already exists${NC}"

echo -e "${GREEN}✓ Firestore database created${NC}"

# Output summary
echo ""
echo -e "${GREEN}=== Setup Complete ===${NC}"
echo ""
echo "Project Configuration:"
echo "  Project ID: $PROJECT_ID"
echo "  Region: $REGION"
echo "  Data Bucket: gs://${BUCKET_NAME}"
echo "  Dataflow Templates Bucket: gs://${DATAFLOW_BUCKET}"
echo "  Dataflow Service Account: $DATAFLOW_SA"
echo "  Cloud Run Service Account: $CLOUDRUN_SA"
echo ""
echo "Next steps:"
echo "  1. Deploy Dataflow templates:"
echo "     python etl/deploy_templates.py --project=$PROJECT_ID --region=$REGION"
echo "  2. Deploy Cloud Run API:"
echo "     gcloud run deploy --project=$PROJECT_ID --region=$REGION ..."
echo ""
echo -e "${YELLOW}Save these values in .env file:${NC}"
cat > .env.gcp << EOF
GCP_PROJECT_ID=$PROJECT_ID
GCP_REGION=$REGION
GCS_BUCKET=gs://${BUCKET_NAME}
DATAFLOW_BUCKET=gs://${DATAFLOW_BUCKET}
DATAFLOW_SA=${DATAFLOW_SA}
CLOUDRUN_SA=${CLOUDRUN_SA}
ARTIFACT_REGISTRY=$REGION-docker.pkg.dev/$PROJECT_ID/minerals-ai
EOF

echo "Saved to: .env.gcp"
