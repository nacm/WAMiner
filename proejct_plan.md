# WA Lithium / Critical Minerals Targeting AI – Project Plan

## 1. Project Overview
**Objective:**  
Build an AI-powered exploration platform to predict high-probability drill targets for lithium and other critical minerals in Western Australia.  

**Outcome:**  
A ready-to-train dataset for ML models and prospectivity heatmaps for geologists and exploration companies.  

**Target Users:**  
- Junior exploration companies  
- Mining investors  
- Government exploration programs  

---

## 2. Data Sources

| Source | Description | Use Case | Access | Link | Cost |
|--------|-------------|----------|--------|------|------|
| Geoscience Australia Drill Holes | Drill hole logs, lithium assays | Train ML models | CSV Download | [https://www.ga.gov.au/scientific-topics/minerals-energy-geoscience/mineral-occurrences](https://www.ga.gov.au/scientific-topics/minerals-energy-geoscience/mineral-occurrences) | Free |
| DEMIRS (WA Gov) | Tenements, mineral occurrences | Spatial joins, features | GeoJSON API | [https://www.dmp.wa.gov.au/Geoscience/Geoinformation-1429.aspx](https://www.dmp.wa.gov.au/Geoscience/Geoinformation-1429.aspx) | Free |
| GSWA Geological Maps | Faults, lithology, geologic units | Feature engineering | WMS/WFS | [https://www.dmp.wa.gov.au/Geology/Online-maps-1422.aspx](https://www.dmp.wa.gov.au/Geology/Online-maps-1422.aspx) | Free |
| GA Geophysical Surveys | Magnetic & gravity data | Geophysical predictors | NetCDF/GeoTIFF | [https://www.ga.gov.au/data-products/data-services/data-download](https://www.ga.gov.au/data-products/data-services/data-download) | Free |
| Landgate WA Tenements | Tenement boundaries & metadata | Spatial joins | WFS API & CSV | [https://www.landgate.wa.gov.au/web/guest/maps-and-data](https://www.landgate.wa.gov.au/web/guest/maps-and-data) | Free (with registration) |
| Google Earth Engine | Sentinel-2 imagery, NDVI, alteration indices | Surface alteration detection | JS API / Python | [https://earthengine.google.com/](https://earthengine.google.com/) | Free |

---

## 3. Technology Stack

### 3.1 Backend Infrastructure (Google Cloud)
| Component | Technology | Purpose |
|-----------|-----------|----------|
| Data Ingestion & Storage | **Cloud Storage (GCS)** | Raw CSVs, shapefiles, GeoTIFFs |
| Data Warehouse | **BigQuery** | Structured feature store, spatial queries, ML serving |
| Data Processing | **Dataflow (Apache Beam)** | ETL pipelines, transforms, aggregations |
| ML Training | **Vertex AI (AutoML + Custom)** | XGBoost, Random Forest, ensemble models |
| Batch Predictions | **Vertex AI Batch Service** | Generate prospectivity scores for grid cells |
| API Backend | **Cloud Run** | FastAPI/Flask serving predictions via REST API |
| Serverless Functions | **Cloud Functions** | Cronjobs for weekly model retraining |
| Database | **Cloud Firestore** | User sessions, saved searches, metadata |

### 3.2 Frontend Web Interface
| Component | Technology | Purpose |
|-----------|-----------|----------|
| Map Visualization | **Mapbox GL JS** or **Deck.gl** | Interactive mineral prospectivity heatmaps |
| Frontend Framework | **React / Next.js** | SPA with SSR, optimized for geospatial data |
| Charting | **Apache ECharts** / **Plotly.js** | Grade distributions, model performance plots |
| Map Data | **GeoJSON + Vector Tiles** | Efficient rendering of 1000s of drill holes |
| Styling | **Tailwind CSS** | Responsive mining-focused UI |
| State Management | **Redux** or **TanStack Query** | Manage map state, filters, and API calls |

### 3.3 Geospatial & ML Libraries
| Library | Use Case |
|---------|----------|
| **GeoPandas** | Spatial joins, shapefile processing |
| **Shapely** | Polygon/line operations, distance calculations |
| **Rasterio** | GeoTIFF ingestion (geophysical grids) |
| **XGBoost / Scikit-learn** | Model training & validation |
| **GDAL/OGR** | Format conversions (shapefiles → GeoJSON) |
| **Google Earth Engine API** | Satellite feature extraction |

### 3.4 Deployment & DevOps
| Component | Technology | Purpose |
|-----------|-----------|----------|
| Container Registry | **Google Artifact Registry** | Store Docker images |
| CI/CD | **Cloud Build** | Auto-deploy on git push |
| Monitoring | **Cloud Logging + Monitoring** | Track ETL jobs, API uptime |
| Version Control | **GitHub** | Source code + data versioning |
| IaC | **Terraform** | Reproducible GCP infrastructure |

---

## 4. Data Pipeline Steps

### 4.1 Data Ingestion
- Load all CSV and shapefiles using **Pandas** and **GeoPandas**.  
- Keep raw copies untouched.

### 4.2 Data Cleaning
- Filter drill holes for lithium assays.  
- Drop rows with missing coordinates or assay values.  
- Standardize categorical values (lithology, alteration).  
- Ensure all numerical values are in standard units.

### 4.3 Feature Engineering
- `interval_length` = depth_to - depth_from  
- Compute `avg_grade_Li` and `max_grade_Li` per drill hole  
- Spatial join with tenement polygons  
- Compute `distance_to_fault_km`  
- Merge geophysical features (magnetic_score, gravity_score)  
- Optional: Add satellite indices (NDVI, alteration)

### 4.4 Encoding & Normalization
- Label encode categorical features (`lithology`, `alteration`)  
- Min-max normalize numeric features for ML

### 4.5 Dataset Output
- Final ready-to-train CSV: `features/lithium_ready_train.csv`  
- Columns:  
  `interval_length`, `magnetic_score`, `gravity_score`, `distance_to_fault_km`, `lithology`, `alteration`, `avg_grade_Li`, `max_grade_Li`, `prospective_label`  

---

## 5. ML Modeling Plan

### 5.1 Model Types
- **Gradient Boosting / XGBoost** → structured features  
- **Optional CNN / geospatial model** → satellite imagery features  
- **Ensemble model** → combine geophysical, drill, and satellite data  

### 5.2 ML Targets
- Regression: `avg_grade_Li`  
- Classification: `prospective_label` (high vs low probability)  

### 5.3 Output
- Drill target probability heatmaps (GeoJSON)  
- Prospective rankings per tenement  

---

## 6. Google Cloud Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    DATA SOURCES (External)                   │
│  GA CSVs | WA DEMIRS | GSWA Maps | Geophysical | Sentinel-2 │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ↓
        ┌─────────────────────────────┐
        │  Cloud Storage (Raw Data)   │
        └──────────────┬──────────────┘
                       │
                       ↓
    ┌──────────────────────────────────────┐
    │  Cloud Dataflow (ETL Pipeline)       │
    │  - Load, clean, join, transform      │
    └──────────────┬───────────────────────┘
                   │
                   ↓
        ┌──────────────────────┐
        │   BigQuery Tables    │
        │ (Feature Store)      │
        └──────────┬───────────┘
                   │
        ┌──────────┴──────────┐
        │                     │
        ↓                     ↓
  ┌─────────────┐    ┌──────────────────┐
  │ Vertex AI   │    │ Cloud Run API    │
  │ (Models)    │    │ (FastAPI)        │
  └──────┬──────┘    └──────────────────┘
         │                   │
         └───────────┬───────┘
                     │
                     ↓
         ┌───────────────────────┐
         │ React Web Interface   │
         │ (Mapbox + ECharts)    │
         │ - Prospectivity Maps  │
         │ - Drill Target Scores │
         │ - Analytics Dashboard │
         └───────────────────────┘
```

---

## 7. Phased MVP Approach (Start Small, Scale Per Datasource)

### Phase 1: MVP – Single Datasource (Weeks 1–3)
**Goal:** Prove the pipeline end-to-end with one dataset.  
**Scope:**
- Ingest **GA Drill Hole CSVs** only
- Build **Cloud Storage → Dataflow → BigQuery** ETL
- Deploy **basic REST API** on Cloud Run
- Create **minimal React map** with drill hole locations and lithium grades
- No ML model yet; simple spatial visualization

**Deliverable:** Drill hole map visible on web interface

### Phase 2: Spatial Context (Weeks 4–6)
**Goal:** Add geospatial features and first predictive layer.  
**Scope:**
- Add **GSWA faults & lithology** via WFS
- Compute **distance_to_fault_km** in Dataflow
- Add **Landgate tenement boundaries**
- Train **initial XGBoost model** on drill holes + spatial features
- Display **prospectivity scores** as color-coded overlay on map

**Deliverable:** Prospectivity heatmap MVP

### Phase 3: Geophysical Integration (Weeks 7–9)
**Goal:** Enrich predictions with geophysical data.  
**Scope:**
- Ingest **GA magnetic & gravity GeoTIFFs**
- Resample grids to consistent resolution
- Merge **magnetic_score, gravity_score** into feature store
- Retrain ensemble model
- Update heatmap with geophysical contribution

**Deliverable:** Enhanced prospectivity heatmap with geophysical confidence scores

### Phase 4: Satellite & Analytics (Weeks 10–12)
**Goal:** Add satellite imagery and full analytics dashboard.  
**Scope:**
- Download **Sentinel-2 NDVI & alteration indices** via Earth Engine API
- Merge satellite features into BigQuery
- Final ensemble model training
- Build **analytics dashboard**: model performance, grade distributions, top prospects
- Add **drill target ranking** by expected grade & probability

**Deliverable:** Full web platform with prospectivity maps + analytics

---

## 8. Detailed Project Milestones

| Week | Phase | Task | Datasources |
|------|-------|------|-------------|
| 1    | MVP   | Setup GCP project, Cloud Storage, Dataflow templates | - |
| 2    | MVP   | Ingest GA drill hole CSVs → BigQuery | GA Drill Holes |
| 3    | MVP   | Basic Cloud Run API + React map with drill locations | GA Drill Holes |
| 4    | Spatial | GSWA WFS ingestion, distance_to_fault calculation | GSWA Faults |
| 5    | Spatial | Landgate tenement boundaries merge | Landgate |
| 6    | Spatial | Train initial XGBoost; deploy prospectivity API | GA + GSWA + Landgate |
| 7    | Geophys | GA geophysical GeoTIFF ingestion & resampling | GA Geophysical |
| 8    | Geophys | Merge magnetic/gravity scores; model retraining | All previous |
| 9    | Geophys | Update heatmap with geophysical confidence | All previous |
| 10   | Satellite | Earth Engine integration, Sentinel-2 NDVI extraction | Sentinel-2 |
| 11   | Satellite | Final ensemble model + analytics dashboard | All datasources |
| 12   | Satellite | Documentation, GitHub repo, performance benchmarks | All datasources |

---

## 9. Deliverables

1. **Web Interface (MVP)**
   - Interactive Mapbox GL map with prospectivity heatmaps
   - React dashboard with drill target rankings
   - Analytics panel: model performance, grade distributions

2. **Backend APIs**
   - FastAPI service on Cloud Run
   - `/prospectivity` – returns prospectivity scores for grid cells
   - `/drill-targets` – ranked drill sites by probability & expected grade
   - `/model-info` – model version, features, performance metrics

3. **Data Pipeline**
   - Dataflow ETL templates for each datasource
   - Ready-to-train CSV in BigQuery
   - Feature store (normalized, encoded)

4. **ML Models**
   - XGBoost prospectivity classifier (Phase 2)
   - Ensemble model with geophysical features (Phase 3)
   - Final multi-source ensemble (Phase 4)

5. **GitHub Repository**
   - `/backend` – FastAPI, model training scripts
   - `/frontend` – React + Mapbox code
   - `/etl` – Dataflow pipelines (Python)
   - `/infrastructure` – Terraform IaC for GCP
   - `/docs` – API schemas, deployment guide, data dictionary

6. **Documentation**
   - Data schema & feature definitions
   - Model training & validation methodology
   - Deployment instructions (Cloud Build CI/CD)
   - User guide for geologists/investors  

---

## 10. Success Metrics

- ML model accuracy: ≥80% on validation set  
- Heatmap coverage of top 10% prospective locations  
- Dataset ready for Vertex AI ingestion  
- Fully documented, reproducible pipeline