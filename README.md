# Critical Minerals Targeting AI – Platform Repository

An AI-powered exploration platform to predict high-probability drill targets for lithium and critical minerals in Western Australia.

## Quick Start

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
│   │   ├── 02_gswa_faults.py        # GSWA fault lines (Phase 2)
│   │   ├── 03_geophysical.py        # Geophysical data (Phase 3)
│   │   └── 04_sentinel2.py          # Satellite imagery (Phase 4)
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
| **API Backend** | FastAPI / Cloud Run | REST API for predictions |
| **Frontend** | React / Next.js + Mapbox GL | Interactive web interface |
| **Database** | Firestore | User sessions, metadata |
| **IaC** | Terraform | Infrastructure automation |

---

## Development Phases

### Phase 1: MVP (Weeks 1–3)
- ✓ GCP infrastructure setup
- ✓ GA drill hole data ingestion
- ✓ Basic REST API deployed
- ✓ Minimal React map with drill locations

### Phase 2: Spatial Context (Weeks 4–6)
- Add GSWA faults & Landgate tenements
- Compute spatial features (distance_to_fault)
- Train initial XGBoost prospectivity model
- Display color-coded heatmap

### Phase 3: Geophysical Integration (Weeks 7–9)
- Ingest GA geophysical grids
- Merge magnetic & gravity scores
- Ensemble model with geophysical features
- Confidence score visualization

### Phase 4: Satellite & Analytics (Weeks 10–12)
- Sentinel-2 satellite imagery integration
- Final ensemble model
- Analytics dashboard
- Production deployment & documentation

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

See [docs/API_SCHEMA.md](docs/API_SCHEMA.md) for full documentation.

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

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for complete instructions.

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

See [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md) for detailed guidelines.

---

## License & Attribution

- Data sources: Geoscience Australia, WA Dept of Mines, Landgate (public domain)
- Built with: Google Cloud Platform, Apache Beam, React, Mapbox

---

## Support & Issues

- 📖 [GCP Setup Guide](docs/GCP_SETUP_GUIDE.md)
- 🔧 [Troubleshooting](docs/TROUBLESHOOTING.md)
- 📊 [Data Schema](docs/DATA_SCHEMA.md)
- 💬 [Report Issues](https://github.com/yourusername/MineExplorer/issues)

