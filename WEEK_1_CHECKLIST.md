# Week 1 Setup Checklist

## Prerequisites ✓
- [ ] GCP account with billing enabled
- [ ] gcloud CLI installed (`gcloud --version`)
- [ ] Python 3.9+ installed (`python --version`)
- [ ] Git installed (`git --version`)
- [ ] Terraform (optional, for IaC)

---

## Phase 1: GCP Authentication

### Option A: Quick Start (Automated) ⚡
```bash
cd MineExplorer
bash quickstart.sh
```
**Time:** ~10-15 minutes  
**Result:** Full infrastructure ready

### Option B: Step-by-Step Setup 🔧

#### Step 1: Authenticate
```bash
gcloud auth login
gcloud auth application-default login
```
- [ ] Complete login flow in browser
- [ ] Verify: `gcloud auth list`

#### Step 2: Create/Select Project
```bash
gcloud projects list
gcloud config set project YOUR_PROJECT_ID
```
- [ ] Project ID set: `gcloud config get-value project`

#### Step 3: Set Default Region
```bash
gcloud config set compute/region australia-southeast1
```

---

## Phase 2: Infrastructure Setup

### Option A: Automated Script
```bash
cd infrastructure
chmod +x setup_gcp.sh
./setup_gcp.sh
```
- [ ] Script completes successfully
- [ ] `.env.gcp` file created with values
- [ ] Check: `cat .env.gcp`

### Option B: Terraform
```bash
cd infrastructure
terraform init
cat > terraform.tfvars << EOF
project_id = "$(gcloud config get-value project)"
region     = "australia-southeast1"
EOF
terraform plan
terraform apply
```
- [ ] `terraform apply` completes successfully
- [ ] Resources visible in GCP Console

---

## Phase 3: Verification

Run verification checks:

### Check Cloud Storage
```bash
gsutil ls -b
```
- [ ] See two buckets created:
  - `{project}-minerals-ai-data`
  - `{project}-dataflow-templates`

### Check BigQuery Datasets
```bash
bq ls
```
- [ ] See datasets:
  - `raw_data`
  - `feature_store`
  - `ml_models`

### Check Service Accounts
```bash
gcloud iam service-accounts list
```
- [ ] See accounts:
  - `dataflow-sa@`
  - `cloudrun-sa@`

### Check IAM Roles
```bash
gcloud projects get-iam-policy $(gcloud config get-value project) \
  --flatten="bindings[].members" \
  --filter="bindings.role:roles/dataflow.worker" \
  --format="table(bindings.members)"
```
- [ ] Dataflow service account has `roles/dataflow.worker`

### Full Verification Command
```bash
make gcp-verify
```
- [ ] All resources listed and visible

---

## Phase 4: Install Dependencies

```bash
pip install --upgrade pip
pip install -r etl/requirements.txt
```
- [ ] No errors in installation
- [ ] Verify: `python -c "import apache_beam; print(apache_beam.__version__)"`

Create environment file:
```bash
source .env.gcp
echo $GCP_PROJECT_ID  # Should print your project ID
```
- [ ] Environment variables loaded

---

## Phase 5: Prepare Sample Data

### Download GA Drill Hole Data
Option 1: ESRI Geodatabase (Local Data)
```bash
# If you have the MINERAL_Expl_Drillholes geodatabase already:
# 1. Place it in: data/raw/ga_drill_holes/
# 2. Extract to CSV:
python3 extract_gdb_to_csv.py

# Or for quick testing (first 10,000 records):
python3 extract_gdb_to_csv.py --limit=10000 --output=data/raw/ga_drill_holes/test_drillholes.csv

# See: GEODATABASE_EXTRACTION_REPORT.md for detailed instructions
```

Option 2: Use public GA dataset
```bash
# Download from: https://www.ga.gov.au/scientific-topics/minerals-energy-geoscience/mineral-occurrences
# Save to: ~/Downloads/ga_drill_holes_sample.csv
```

Option 2: Create test CSV
```bash
cat > test_data.csv << 'EOF'
hole_id,latitude,longitude,depth_from,depth_to,Li_ppm,Li2O_percent,lithology,alteration,company,state
DH001,-28.5123,120.8456,0,10,250,0.045,Pegmatite,Clay,ExplCo,WA
DH002,-28.5134,120.8467,10,20,450,0.082,Pegmatite,Mica,ExplCo,WA
DH003,-28.5145,120.8478,0,5,100,0.018,Granite,Silica,ExplCo,WA
EOF
```

Upload to Cloud Storage:
```bash
gsutil cp test_data.csv gs://$(echo $GCS_BUCKET | sed 's/gs:\/\///')/raw/ga_drill_holes/
```
- [ ] File uploaded successfully
- [ ] Verify: `gsutil ls gs://YOUR_BUCKET/raw/ga_drill_holes/`

---

## Phase 6: Test Dataflow Pipeline

### Deploy Templates
```bash
cd etl
python deploy_templates.py \
  --project=$GCP_PROJECT_ID \
  --gcs-bucket=$GCS_BUCKET \
  --region=australia-southeast1
```
- [ ] Pipeline templates compiled
- [ ] Check Cloud Dataflow console for templates

### Run GA Drill Holes Pipeline
```bash
cd etl
python -m pipelines.01_ga_drill_holes \
  --input=gs://YOUR_BUCKET/raw/ga_drill_holes/test_data.csv \
  --output=$GCP_PROJECT_ID:raw_data.ga_drill_holes \
  --project=$GCP_PROJECT_ID \
  --region=australia-southeast1 \
  --staging-location=$DATAFLOW_BUCKET/staging \
  --temp-location=$DATAFLOW_BUCKET/temp
```
- [ ] Job submitted to Dataflow
- [ ] Monitor: `gcloud dataflow jobs list --region=australia-southeast1`

### Verify Results
```bash
# Wait 2-3 minutes for job to complete
bq query --use_legacy_sql=false "SELECT COUNT(*) FROM raw_data.ga_drill_holes"
```
- [ ] Query returns row count matching input records
- [ ] Check table schema: `bq show --schema raw_data.ga_drill_holes`

---

## Phase 7: Documentation & Handoff

- [ ] Read: [GCP_SETUP_GUIDE.md](../docs/GCP_SETUP_GUIDE.md)
- [ ] Review: [DATA_SCHEMA.md](../docs/DATA_SCHEMA.md)
- [ ] Understand: [proejct_plan.md](../proejct_plan.md) (updated Tech Stack section)
- [ ] Save environment: Keep `.env.gcp` safe (don't commit to git!)

Add to `.gitignore`:
```bash
echo ".env.gcp" >> .gitignore
echo ".env.local" >> .gitignore
```

---

## Quick Reference Commands

```bash
# View active Dataflow jobs
gcloud dataflow jobs list --region=australia-southeast1

# View job logs (replace JOB_ID)
gcloud dataflow jobs log JOB_ID --region=australia-southeast1

# Query BigQuery results
bq query "SELECT * FROM raw_data.ga_drill_holes LIMIT 5"

# Export to GeoJSON
bq extract raw_data.ga_drill_holes gs://YOUR_BUCKET/export/data.ndjson

# Clean up (CAUTION)
make gcp-teardown  # Deletes all resources!
```

---

## Troubleshooting

### Error: "Permission denied"
```bash
# Grant yourself project owner role
gcloud projects add-iam-policy-binding $(gcloud config get-value project) \
  --member=user:YOUR_EMAIL@gmail.com \
  --role=roles/owner
```

### Error: "API not enabled"
```bash
# Enable all required APIs
gcloud services enable dataflow.googleapis.com bigquery.googleapis.com \
  storage-api.googleapis.com run.googleapis.com firestore.googleapis.com
```

### Dataflow job fails
1. Check logs: `gcloud dataflow jobs log JOB_ID`
2. Verify bucket exists: `gsutil ls -b | grep minerals`
3. Check service account permissions: `make gcp-verify`

### CSV parsing errors
- Ensure CSV has headers on first row
- Check delimiter is comma (`,`)
- No extra blank lines
- Required fields: hole_id, latitude, longitude

---

## Success Criteria ✅

By end of Week 1, you should have:

- [ ] GCP project created and configured
- [ ] Cloud Storage buckets (2) created
- [ ] BigQuery datasets (3) created
- [ ] Service accounts (2) created with IAM roles
- [ ] Artifact Registry repository created
- [ ] Firestore database initialized
- [ ] Python dependencies installed
- [ ] Dataflow pipeline template compiled
- [ ] Sample data pipeline executed successfully
- [ ] Results visible in BigQuery
- [ ] Documentation reviewed

---

## Estimated Time

| Task | Time |
|------|------|
| GCP Authentication | 5 min |
| Infrastructure Setup | 10 min |
| Verification | 5 min |
| Install Dependencies | 5 min |
| Download/Create Test Data | 5 min |
| Deploy Pipeline | 5 min |
| Run Test | 10 min |
| Review Documentation | 10 min |
| **TOTAL** | **55 min** |

---

## Next: Week 2 Planning

Once Week 1 is complete:
- Size cloud budget (~$50 for 12-week project)
- Set up Cloud Monitoring alerts
- Download larger GA dataset for full pipeline test
- Begin Week 2: Build Cloud Run API

---

## Resources

- 📖 [GCP Setup Guide](../docs/GCP_SETUP_GUIDE.md)
- 📊 [Data Schema](../docs/DATA_SCHEMA.md)
- 📋 [Project Plan](../proejct_plan.md)
- 💻 [Makefile Commands](../Makefile)

---

**Completion Date:** _____________  
**Notes:** _________________________________________________________________

