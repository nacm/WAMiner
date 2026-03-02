# Critical Minerals Targeting AI – Platform Repository

An AI-powered exploration platform to predict high-probability drill targets for lithium and critical minerals in Western Australia.

## Application Overview

MineExplorer is an end-to-end mineral targeting application that turns fragmented exploration datasets into practical drilling intelligence. It combines geospatial data ingestion, cloud ETL, feature engineering, and map-based delivery so exploration teams can move from raw files to ranked target zones in a repeatable workflow.

The application is built to answer:
- Where are the most promising areas for follow-up drilling?
- Which geological and geophysical signals influence each recommendation?
- How can technical teams review and prioritize targets quickly on a map?

## Why This Application Is Useful

MineExplorer helps teams reduce decision latency and improve consistency in early-stage exploration planning.

- Faster targeting: automated ingestion and processing replace manual data stitching.
- Better prioritization: ranked spatial outputs help direct limited drilling budgets.
- Shared context: map-first visualization gives geologists, data teams, and planners a common operational view.
- Repeatable analysis: standardized pipeline steps make outputs easier to compare across runs.
- Scalable workflow: cloud-native processing supports larger datasets and new data sources over time.

## Why This Is Reliable

Reliability is grounded in the platform design, not only the model layer.

- Reproducible ETL: Apache Beam/Dataflow templates provide consistent batch execution.
- Controlled infrastructure: Terraform-managed resources reduce configuration drift.
- Structured outputs: schema-based storage in BigQuery supports validation and traceable transformations.
- Modular architecture: ETL, API, and frontend are separated, reducing cross-component failure risk.
- Operational visibility: GCP logging and monitoring support troubleshooting and run-level checks.
- Documentation-backed operations: setup and schema docs enable repeatable onboarding and handover.

## Quick Start

### Prerequisites
```bash
# Install Python dependencies
pip install -r etl/requirements.txt  # For ETL pipelines
pip install -r ml_requirements.txt   # For ML workflow
```

### Option A: Traditional ETL Workflow

### 1. GCP Setup (Week 1)
```bash
cd infrastructure
chmod +x setup_gcp.sh
./setup_gcp.sh
```

### 2. Download Dependencies
```bash
pip install -r etl/requirements.txt
source .env.gcp
```

### 3. Deploy Dataflow Pipeline (Week 2)
```bash
cd etl
python deploy_templates.py --project=$GCP_PROJECT_ID --gcs-bucket=$GCS_BUCKET
```

### 4. Run Local API (Week 3)
```bash
cd backend
pip install -r requirements.txt
python -m uvicorn api.main:app --reload
```

### 5. Start Frontend (Week 3)
```bash
cd frontend
npm install
npm run dev
```

### Option B: ML Tensor Workflow (Recommended)

The new ML workflow uses rasterized features and tensor-based training for better spatial modeling:

```bash
# Complete ML pipeline
make ml-pipeline

# Or run individual stages:
make ml-convert-gdb        # .gdb → GeoParquet
make ml-create-rasters     # GeoParquet → Raster stacks
make ml-extract-features   # Raster → Feature cube
make ml-train              # Train prospectivity model
make ml-predict            # Generate prediction maps (new!)
```

**Frontend Features:** 🎨
- Interactive map with drill hole data
- **ML Prospectivity predictions** - Confidence-based color-coded heatmaps
- Real-time layer toggling with sidebar controls
- Click features to view prediction scores

**Documentation:**
- **Frontend Integration:** [FRONTEND_ML_INTEGRATION.md](FRONTEND_ML_INTEGRATION.md) – Frontend setup and prediction display
- **Architecture:** [DATA_ARCHITECTURE_RECOMMENDATION.md](DATA_ARCHITECTURE_RECOMMENDATION.md) – Data format strategy and rationale
- **Detailed Guide:** [ML_WORKFLOW_GUIDE.md](ML_WORKFLOW_GUIDE.md) – Complete implementation documentation
- **Quick Commands:** [ML_WORKFLOW_QUICK_REFERENCE.md](ML_WORKFLOW_QUICK_REFERENCE.md) – All commands and recipes

---

## Project Structure

```
├── proejct_plan.md              # Project plan and milestones
├── .env.example                 # Environment template
│
├── infrastructure/              # GCP Infrastructure & IaC
│   ├── setup_gcp.sh            # Automated GCP setup script
│   ├── main.tf                 # Terraform configuration
│   └── variables.tf            # Terraform variables
│
├── etl/                         # ETL Pipelines (Dataflow)
│   ├── pipelines/
│   │   ├── 01_ga_drill_holes.py     # GA drill hole ingestion
│   │   ├── 02_gswa_faults.py        # GSWA fault lines
│   │   ├── 03_geophysical.py        # Geophysical data
│   │   └── 04_sentinel2.py          # Satellite imagery
│   ├── base.py                 # Base pipeline utilities
│   ├── deploy_templates.py     # Deploy pipelines to Dataflow
│   ├── requirements.txt        # Python dependencies
│   └── setup.py               # Dataflow worker setup
│
├── backend/                     # Cloud Run API
│   ├── api/
│   │   ├── main.py            # FastAPI application
│   │   ├── routes/
│   │   │   ├── prospectivity.py
│   │   │   ├── drill_targets.py
│   │   │   └── analytics.py
│   │   └── models/
│   ├── ml/
│   │   ├── train.py           # Model training scripts
│   │   └── predict.py         # Batch prediction
│   ├── Dockerfile             # Container image
│   ├── requirements.txt        # Backend dependencies
│   └── .cloudbuild.yaml       # Cloud Build CI/CD
│
├── frontend/                    # React Web Interface
│   ├── src/
│   │   ├── components/
│   │   │   ├── Map.tsx        # Mapbox GL heatmap
│   │   │   ├── Dashboard.tsx  # Analytics dashboard
│   │   │   └── ...
│   │   ├── pages/
│   │   ├── services/          # API clients
│   │   └── hooks/
│   ├── package.json
│   ├── next.config.js         # Next.js config
│   ├── tailwind.config.js
│   └── Dockerfile
│
└── docs/                        # Documentation
    ├── GCP_SETUP_GUIDE.md      # Complete setup instructions
    ├── API_SCHEMA.md           # REST API endpoints
    ├── DATA_SCHEMA.md          # BigQuery schema definitions
    ├── DEPLOYMENT.md           # Production deployment guide
    └── CONTRIBUTING.md         # Development guidelines
```

---

## Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Cloud Infrastructure** | Google Cloud Platform | Scale & reliability |
| **Data Storage** | Cloud Storage + BigQuery | Raw data & feature store |
| **Data Processing** | Apache Beam / Dataflow | ETL pipelines |
| **ML Training** | Vertex AI + Scikit-learn/XGBoost | Model development |
| **API Backend** | FastAPI / Cloud Run (planned) | REST API for predictions |
| **Frontend** | React + Vite + Leaflet | Interactive web interface |
| **Database** | Firestore (planned) | User sessions, metadata |
| **IaC** | Terraform | Infrastructure automation |

---

## Development Phases

Development phases are documented in [docs/DEVELOPMENT_PHASES.md](docs/DEVELOPMENT_PHASES.md).

---

## Getting Started

### Prerequisites
- Python 3.9+
- Node.js 18+
- GCP Account with billing
- gcloud CLI

### Installation

1. **Clone and setup environment**
   ```bash
   git clone https://github.com/yourusername/MineExplorer.git
   cd MineExplorer
   cp .env.example .env.gcp
   ```

2. **Initialize GCP (Week 1)**
   ```bash
   cd infrastructure
   bash setup_gcp.sh
   cd -
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   source .env.gcp
   ```

---

## Running Pipelines

### Deploy Dataflow Templates
```bash
cd etl
python deploy_templates.py \
  --project=$GCP_PROJECT_ID \
  --gcs-bucket=$GCS_BUCKET \
  --region=australia-southeast1
```

### Run Specific Pipeline
```bash
python -m pipelines.01_ga_drill_holes \
  --input=gs://your-bucket/raw/ga_drill_holes/data.csv \
  --output=your-project:raw_data.ga_drill_holes \
  --project=$GCP_PROJECT_ID \
  --staging-location=$DATAFLOW_BUCKET/staging \
  --temp-location=$DATAFLOW_BUCKET/temp
```

---

## API Endpoints

### Prospectivity Scores
```bash
GET /api/prospectivity?north=LAT&south=LAT&east=LON&west=LON&resolution=100
```

### Drill Target Rankings
```bash
GET /api/drill-targets?limit=10&min_probability=0.5
```

### Model Information
```bash
GET /api/model-info
```

API endpoint documentation will be added in a dedicated API schema document as backend routes are finalized.

---

## Deployment

### Cloud Run Deployment
```bash
cd backend
gcloud run deploy minerals-ai-api \
  --source . \
  --platform managed \
  --region australia-southeast1 \
  --service-account cloudrun-sa@PROJECT_ID.iam.gserviceaccount.com
```

### Frontend Deployment
```bash
cd frontend
npm run build
# Deploy to Cloud Storage + Cloud CDN or Vercel
```

See [docs/GCP_SETUP_GUIDE.md](docs/GCP_SETUP_GUIDE.md) for current infrastructure and deployment setup steps.

---

## Monitoring & Logging

### View Dataflow Logs
```bash
gcloud dataflow jobs log JOB_ID --region=australia-southeast1
```

### Query BigQuery
```bash
bq query --use_legacy_sql=false \
  "SELECT COUNT(*) as record_count FROM raw_data.ga_drill_holes"
```

### Check API Metrics
```bash
gcloud monitoring timeseries list \
  --filter='metric.type="run.googleapis.com/request_count"'
```

---

## Success Metrics

- **Data Quality:** 95%+ records with valid coordinates & assays
- **Model Accuracy:** ≥80% validation accuracy on drill prospectivity
- **API Performance:** <500ms response time for heatmap queries
- **Code Coverage:** >70% for critical pipeline code
- **Documentation:** All APIs and pipeline steps documented

---

## Contributing

1. Create a feature branch: `git checkout -b feature/your-feature`
2. Commit changes with clear messages
3. Push and create a Pull Request
4. Ensure tests pass and CI/CD builds successfully

Use clear commit messages and keep documentation updated with any infrastructure or data-pipeline changes.

---

## License & Attribution

- Data sources: Geoscience Australia, WA Dept of Mines, Landgate (public domain)
- Built with: Google Cloud Platform, Apache Beam, React, Mapbox

---

## Support & Issues

- 📖 [GCP Setup Guide](docs/GCP_SETUP_GUIDE.md)
- 📊 [Data Schema](docs/DATA_SCHEMA.md)
- 🗺️ [Development Phases](docs/DEVELOPMENT_PHASES.md)
- 📝 [Week 1 Summary](docs/WEEK_1_SUMMARY.md)

