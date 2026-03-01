# GCP Setup Guide - Critical Minerals Targeting AI

## Overview
This guide walks through setting up the Google Cloud Platform infrastructure for the Critical Minerals Targeting AI project.

## Prerequisites

1. **GCP Account** with billing enabled
2. **gcloud CLI** installed and authenticated: https://cloud.google.com/sdk/docs/install
3. **Terraform** (optional, for IaC): https://www.terraform.io/downloads
4. **Python 3.9+** with pip
5. **macOS/Linux** environment (Windows users: use Git Bash or WSL)

### Verify Installation
```bash
gcloud --version
python --version
terraform --version
```

---

## Step 1: Create GCP Project

```bash
# Create a new project
gcloud projects create minerals-ai-001 --name="Critical Minerals AI" --set-as-default

# Or use existing project
gcloud config set project YOUR_PROJECT_ID
```

---

## Step 2: Run Automated Setup Script

The fastest way to set up all infrastructure:

```bash
cd infrastructure
chmod +x setup_gcp.sh
./setup_gcp.sh

# Enter your GCP Project ID when prompted
```

This script:
- ✓ Enables all required APIs
- ✓ Creates Cloud Storage buckets
- ✓ Creates BigQuery datasets
- ✓ Creates service accounts
- ✓ Sets up IAM roles
- ✓ Initializes Firestore

**Output:** Creates `.env.gcp` with configuration

---

## Step 3 (Alternative): Use Terraform

For reproducible infrastructure as code:

```bash
cd infrastructure

# Initialize Terraform
terraform init

# Create terraform.tfvars
cat > terraform.tfvars << EOF
project_id = "YOUR_PROJECT_ID"
region     = "australia-southeast1"
environment = "dev"
EOF

# Plan and apply
terraform plan
terraform apply
```

---

## Step 4: Download Sample Data

### GA Drill Hole Data
```bash
# Get data from Geoscience Australia
gsutil mb gs://YOUR_BUCKET_NAME
gsutil cp gs://ga-public-data/drillhole_*.csv gs://YOUR_BUCKET_NAME/raw/ga_drill_holes/

# Or download locally and upload
# https://www.ga.gov.au/scientific-topics/minerals-energy-geoscience/mineral-occurrences
```

### WA Government Data
```bash
# GSWA Geological Maps (via WFS service)
# DEMIRS tenement data from GeoVIEW.WA
# Visit: https://www.dmp.wa.gov.au/Geoscience/Geoinformation-1429.aspx
```

---

## Step 5: Set Up Local Environment

```bash
# Install Python dependencies
pip install --upgrade pip
pip install -r etl/requirements.txt

# Create .env file with GCP credentials
source .env.gcp
```

---

## Step 6: Deploy Dataflow Templates

### 6.1 Install Dataflow SDK
```bash
pip install google-cloud-dataflow
```

### 6.2 Deploy Templates
```bash
cd etl

python deploy_templates.py \
  --project=$GCP_PROJECT_ID \
  --region=australia-southeast1 \
  --gcs-bucket=$GCS_BUCKET
```

### 6.3 Or Deploy Individual Templates
```bash
python -m pipelines.01_ga_drill_holes \
  --input=gs://YOUR_BUCKET/raw/ga_drill_holes/sample.csv \
  --output=YOUR_PROJECT:raw_data.ga_drill_holes \
  --project=YOUR_PROJECT \
  --region=australia-southeast1 \
  --staging-location=gs://YOUR_BUCKET/dataflow/staging \
  --temp-location=gs://YOUR_BUCKET/dataflow/temp \
  --service-account=dataflow-sa@YOUR_PROJECT.iam.gserviceaccount.com
```

---

## Step 7: Verify Setup

### Check Service Accounts Created
```bash
gcloud iam service-accounts list
```

### Check Cloud Storage Buckets
```bash
gsutil ls -b
```

### Check BigQuery Datasets
```bash
bq ls
```

### List Active Dataflow Jobs
```bash
gcloud dataflow jobs list --region=australia-southeast1
```

---

## Step 8: Troubleshooting

### Permission Denied Errors
```bash
# Grant yourself admin role
gcloud projects add-iam-policy-binding YOUR_PROJECT \
  --member=user:YOUR_EMAIL@gmail.com \
  --role=roles/owner
```

### Dataflow Job Failures
Check logs:
```bash
gcloud dataflow jobs log JOB_ID --region=australia-southeast1
```

### BigQuery Dataset Issues
```bash
# Check dataset exists
bq show raw_data

# Check table schema
bq show --schema raw_data.ga_drill_holes
```

---

## Step 9: Monitor Costs

Set up budget alerts:
```bash
gcloud billing budgets create \
  --billing-account=YOUR_BILLING_ACCOUNT \
  --display-name="Minerals AI Budget" \
  --budget-amount=100 \
  --threshold-rule=percent=50 \
  --threshold-rule=percent=100
```

---

## File Structure

```
infrastructure/
├── setup_gcp.sh           # Automated setup script
├── main.tf                # Terraform main configuration
├── variables.tf           # Terraform variables
└── terraform.tfvars       # Terraform values (create this)

etl/
├── pipelines/
│   ├── 01_ga_drill_holes.py    # Phase 1 - GA drill holes
│   ├── 02_gswa_faults.py       # Phase 2 - GSWA faults
│   └── ...
├── base.py                # Common utilities
├── deploy_templates.py    # Deployment script
├── requirements.txt       # Python dependencies
└── setup.py              # Dataflow setup
```

---

## Next Steps

1. **Week 2:** Run GA drill holes pipeline on sample data
2. **Week 3:** Deploy Cloud Run API with drill hole data
3. **Week 4:** Add GSWA fault data and spatial joins
4. **Week 5+:** Continue with remaining phases

---

## Useful Commands

```bash
# Monitor Dataflow job
watch gcloud dataflow jobs list --region=australia-southeast1

# SSH into Dataflow worker for debugging
gcloud compute instances list --filter="labels.goog-dataflow-job:*"

# Query BigQuery results
bq query --use_legacy_sql=false "SELECT COUNT(*) FROM raw_data.ga_drill_holes"

# Stream export to GeoJSON
bq extract --format=NEWLINE_DELIMITED_JSON \
  raw_data.ga_drill_holes \
  gs://YOUR_BUCKET/exports/drill_holes.ndjson
```

---

## Support

- GCP Documentation: https://cloud.google.com/docs
- Apache Beam: https://beam.apache.org/
- Terraform GCP Provider: https://registry.terraform.io/providers/hashicorp/google
