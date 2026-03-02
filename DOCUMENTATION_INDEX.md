# 📑 Complete Documentation Index

## Overview
This document indexes all files created during the WA DMIRS Integration session.

---

## 📚 Documentation Files

### 1. **ML_WORKFLOW_GUIDE.md** 🤖 ML PIPELINE (NEW)
- **Purpose:** Comprehensive guide to tensor-based ML workflow
- **Audience:** Data scientists, ML engineers
- **Key Content:**
  - Complete workflow: GDB → GeoParquet → Raster → Features → Model
  - Detailed stage documentation
  - Advanced topics (CNNs, multi-resolution)
  - Performance optimization
  - Troubleshooting guide
- **Use When:** Implementing or understanding the ML prospectivity pipeline

---

### 2. **ML_WORKFLOW_QUICK_REFERENCE.md** ⚡ ML COMMANDS (NEW)
- **Purpose:** Quick command reference for ML workflow
- **Audience:** Developers, operators
- **Key Content:**
  - All make commands
  - Individual stage commands
  - Common workflows
  - Troubleshooting quick fixes
  - File locations
- **Use When:** Running ML pipeline commands or troubleshooting

---

### 3. **DATA_ARCHITECTURE_RECOMMENDATION.md** 🏗️ ARCHITECTURE (NEW)
- **Purpose:** Formal recommendation for data architecture and conversion pipeline
- **Audience:** Technical leads, architects, stakeholders
- **Key Content:**
  - Download as GDB, convert internally to GeoParquet + COG GeoTIFF + CSV
  - Three-format data pipeline rationale
  - Cost optimization analysis
  - Implementation status and quick start
  - References to technical specs and standards
- **Use When:** Making architectural decisions or understanding why we use these formats

---

### 4. **FRONTEND_ML_INTEGRATION.md** 🎨 FRONTEND (NEW)
- **Purpose:** Frontend integration guide for ML prediction display
- **Audience:** Frontend developers, ML engineers
- **Key Content:**
  - New ProspectivityLayer component
  - Map visualization of prediction confidence
  - Frontend-backend data flow
  - Configuration and styling options
  - Troubleshooting guide
- **Use When:** Displaying ML predictions on map or customizing visualizations

---

### 5. **DMIRS_QUICK_REFERENCE.md** ⭐ QUICK LOOKUP
- **Purpose:** Quick lookup guide for most important datasets
- **Audience:** Data engineers, developers
- **Key Content:**
  - Top 5 datasets ranked by importance
  - Direct download URLs
  - Quick start commands
  - Storage structure
- **Use When:** You need a dataset ID, download URL, or quick command

---

### 5. **WA_DMIRS_INTEGRATION_GUIDE.md** 🔍 COMPREHENSIVE
- **Purpose:** Complete technical integration plan
- **Audience:** Project managers, architects, scientists
- **Key Content:**
  - All 37+ datasets mapped to phases 1-4
  - Integration architecture diagrams
  - Feature engineering strategy
  - Weekly implementation roadmap
  - Data flow diagrams
- **Use When:** Planning Phase 2, understanding how datasets integrate

---

### 6. **DMIRS_SESSION_SUMMARY.md** 📋 EXECUTIVE SUMMARY
- **Purpose:** High-level summary of what was accomplished
- **Audience:** All team members
- **Key Content:**
  - What was accomplished this session
  - Files created and updated
  - Next immediate steps
  - Week 2 preparation
  - Command reference
- **Use When:** You want a quick overview or status update

---

### 7. **data/README.md** 📁 LOCAL STORAGE GUIDE
- **Purpose:** Guide for local data storage and management
- **Audience:** All technical staff
- **Key Content:**
  - Directory structure
  - Workflow (add files → upload → process)
  - Expected CSV format
  - Data sources and links
  - Troubleshooting
- **Use When:** Adding new data files locally or organizing data

---

## 🔧 Script Files

### 1. **convert_gdb_to_geoparquet.py** 🔄 GDB CONVERTER (NEW)
- **Purpose:** Convert ESRI Geodatabase to GeoParquet format
- **Key Features:**
  - Batch conversion of all layers
  - CRS transformation to WGS84
  - Compression with Snappy
  - Progress reporting
- **Usage:**
  ```bash
  python convert_gdb_to_geoparquet.py --base-dir data/raw/wa_dmirs
  make ml-convert-gdb
  ```

---

### 2. **create_raster_stacks.py** 🗺️ RASTERIZER (NEW)
- **Purpose:** Convert vector GeoParquet to aligned raster grids
- **Key Features:**
  - Multi-geometry support (points, lines, polygons)
  - Distance calculation for proximity features
  - Configurable resolution and bounds
  - YAML configuration support
- **Usage:**
  ```bash
  python create_raster_stacks.py --input-dir data/processed/parquet --output-dir data/processed/rasters
  make ml-create-rasters
  ```

---

### 3. **extract_features.py** 📊 FEATURE EXTRACTOR (NEW)
- **Purpose:** Extract pixel-based features from raster stacks
- **Key Features:**
  - Multi-format output (Zarr, NPZ)
  - Spatial coordinate features
  - Window-based texture features
  - Memory-efficient masked extraction
- **Usage:**
  ```bash
  python extract_features.py --raster-dir data/processed/rasters --output data/processed/features.zarr --add-spatial --add-windows
  make ml-extract-features
  ```

---

### 4. **train_model.py** 🎯 MODEL TRAINER (NEW)
- **Purpose:** Train ML models on feature cubes
- **Key Features:**
  - XGBoost and Random Forest support
  - Class balancing and negative sampling
  - Feature standardization
  - Model evaluation metrics (AUROC, AUPRC)
- **Usage:**
  ```bash
  python train_model.py --features data/processed/features.zarr --labels data/processed/labels.npz --model xgboost
  make ml-train
  ```

---

### 5. **predict_prospectivity.py** 🗺️ PREDICTION EXPORTER (NEW)
- **Purpose:** Generate prospectivity prediction maps from trained models
- **Key Features:**
  - Support for XGBoost and scikit-learn models
  - Multi-format output (GeoTIFF, GeoJSON)
  - Gridded aggregation for performance
  - Cloud Optimized GeoTIFF (COG) export
  - Interactive heatmap export for web
- **Usage:**
  ```bash
  python predict_prospectivity.py --features data/processed/features.zarr --model models/prospectivity_v1/xgboost_model.json
  make ml-predict
  ```

---

### 6. **download_dmirs_datasets.py** 📥 MAIN TOOL
```bash
# List all datasets
python3 download_dmirs_datasets.py --list

# Download by phase
python3 download_dmirs_datasets.py --phase=2

# Download single dataset
python3 download_dmirs_datasets.py --dataset=gswa_geochemistry_gdb
```

**34+ DMIRS datasets catalogued and available to download**

---

### 6. **inspect_gdb.py** 🔍 INSPECTOR
- Inspects geodatabase contents
- Lists tables and fields
- Shows data statistics

---

## 📋 Updated Project Files

### **Makefile** (Updated)
New commands added:
```bash
make upload-data           # Upload local data to GCS
make list-local-data       # List downloaded files
make list-gcs-data         # List files in GCS cloud storage
```

### **.gitignore** (Updated)
Data file exclusions added:
- `data/raw/**/*.csv`
- `data/raw/**/*.gdb`
- GCS credentials
- Terraform state files

### **WEEK_1_CHECKLIST.md** (Updated)
Added ESRI geodatabase options for Phase 5

---

## 🎯 Documentation by Use Case

### "I need to download a specific dataset"
→ **DMIRS_QUICK_REFERENCE.md** (get File ID)
→ Use: `python3 download_dmirs_datasets.py --dataset=NAME`

### "I need to understand the integration roadmap"
→ **WA_DMIRS_INTEGRATION_GUIDE.md**
→ Read: Phases 1-4, Feature engineering section

### "I'm new to this project, what's the status?"
→ **DMIRS_SESSION_SUMMARY.md**
→ Then: **DMIRS_QUICK_REFERENCE.md** for commands

### "I need to work with the ML workflow"
→ **ML_WORKFLOW_GUIDE.md**
→ Then: **ML_WORKFLOW_QUICK_REFERENCE.md** for commands

### "I need to understand our data architecture strategy"
→ **DATA_ARCHITECTURE_RECOMMENDATION.md**
→ Then: **ML_WORKFLOW_GUIDE.md** for implementation details

### "I need to add a new data source"
→ **data/README.md**
→ Steps: Create dir → Add files → Upload → Process

### "I need to run the pipeline"
→ **Makefile** for available commands
→ Command: `make run-ga-pipeline --file=extracted_drillholes.csv`

---

## 📊 Quick Stats

| Category | Count | Details |
|----------|-------|---------|
| **Documentation Files** | 6 | Markdown guides and references |
| **Python Scripts** | 4 | Download, extract, analyze, inspect |
| **Files Updated** | 3 | Makefile, .gitignore, WEEK_1_CHECKLIST.md |
| **Datasets Catalogued** | 37+ | Across Phases 1-4 |
| **Drill Hole Records** | 1.6M | Ready for pipeline |
| **Total Documentation** | ~50 KB | Comprehensive coverage |

---

## 🚀 Getting Started Checklist

- [ ] Read **DMIRS_QUICK_REFERENCE.md** (5 min)
- [ ] Run drill hole pipeline: `make run-ga-pipeline --file=extracted_drillholes.csv` (15-30 min)
- [ ] Verify in BigQuery: `make bq-query` (2 min)
- [ ] For Week 2, download Phase 2: `python3 download_dmirs_datasets.py --phase=2` (15-30 min)
- [ ] Read **WA_DMIRS_INTEGRATION_GUIDE.md** for Phase 2 planning (20 min)

---

## 📞 Quick Reference Commands

```bash
# See what's available
python3 download_dmirs_datasets.py --recommended

# Download
python3 download_dmirs_datasets.py --phase=2

# Manage local data
make list-local-data
make upload-data

# Run pipeline
make run-ga-pipeline --file=extracted_drillholes.csv

# Monitor
make view-jobs

# Query results
make bq-query
```

---

## 📁 File Organization

```
Project Root/
├── ML Workflow Documentation/
│   ├── ML_WORKFLOW_GUIDE.md ✓ Comprehensive guide
│   ├── ML_WORKFLOW_QUICK_REFERENCE.md ✓ Command reference
│   └── ML_WORKFLOW_IMPLEMENTATION_SUMMARY.md
│
├── DMIRS Integration/
│   ├── DMIRS_QUICK_REFERENCE.md ✓ Read first
│   ├── WA_DMIRS_INTEGRATION_GUIDE.md
│   └── DMIRS_SESSION_SUMMARY.md
│
├── ML Scripts/
│   ├── convert_gdb_to_geoparquet.py
│   ├── create_raster_stacks.py
│   ├── extract_features.py
│   ├── train_model.py
│   ├── download_dmirs_datasets.py
│   └── inspect_gdb.py
│
├── Data/
│   ├── raw/
│   │   ├── ga_drill_holes/
│   │   └── wa_dmirs/ (DMIRS GDB files)
│   ├── processed/
│   │   ├── parquet/ (GeoParquet files)
│   │   ├── rasters/ (Raster stacks)
│   │   └── features.zarr (Feature cube)
│   └── README.md
│
├── Models/
│   └── prospectivity_v1/
│       ├── xgboost_model.json
│       ├── scaler.pkl
│       └── metadata.json
│
├── Configuration/
│   ├── Makefile (with ML workflow targets)
│   ├── ml_requirements.txt
│   └── .gitignore
│
└── Frontend/
    ├── src/
    │   └── utils/geojsonLoader.js
    └── public/local-data/
```

---

## 🎓 Learning Paths

### For Project Managers
1. Read: DMIRS_SESSION_SUMMARY.md
2. Read: ML_WORKFLOW_IMPLEMENTATION_SUMMARY.md
3. Read: WA_DMIRS_INTEGRATION_GUIDE.md (Phases 1-4)

### For Data Scientists
1. Read: ML_WORKFLOW_GUIDE.md (comprehensive)
2. Use: ML_WORKFLOW_QUICK_REFERENCE.md (commands)
3. Run: `make ml-pipeline`
4. Reference: ML_WORKFLOW_IMPLEMENTATION_SUMMARY.md

### For Data Engineers  
1. Read: DMIRS_QUICK_REFERENCE.md
2. Use: download_dmirs_datasets.py
3. Use: convert_gdb_to_geoparquet.py
4. Reference: Makefile

### For Frontend Developers
1. Read: FRONTEND_ML_INTEGRATION.md
2. Reference: frontend/src/utils/geojsonLoader.js
3. Use: ML Predictions layer toggles in UI

---

## ✅ Current Deliverables

- ✅ Complete ML tensor workflow implemented
- ✅ 4 ML processing scripts (GeoParquet → Model)
- ✅ 37+ DMIRS datasets catalogued
- ✅ ML predictions integrated in frontend
- ✅ Comprehensive ML documentation (600+ lines)
- ✅ Quick reference guide for all commands
- ✅ Makefile with ML workflow targets
- ✅ GeoParquet/Zarr-based processing pipeline
- ✅ Data architecture recommendation (GDB → GeoParquet → COG GeoTIFF → CSV)

---

## 🔗 External Resources

- **DMIRS Data Centre:** https://dasc.dmirs.wa.gov.au
- **WA Department of Energy, Mines:** https://www.dmirs.wa.gov.au
- **Geoscience Australia:** https://www.ga.gov.au

---

**Last Updated:** 2 March 2026  
**Status:** ML Tensor Workflow Implemented - Ready for Production
