# Data Architecture Recommendation for MineExplorer Startup

**Date:** 2 March 2026  
**Status:** Final Recommendation  
**Version:** 1.0

---

## Executive Summary

This document formalizes the recommended data architecture for MineExplorer's mineral exploration ML platform. The strategy balances storage efficiency, spatial analytics performance, and machine learning integration through a three-format conversion pipeline.

---

## Recommended Architecture

### Download Stage
**Source Format:** ESRI File Geodatabase (.gdb)

```
Download as GDB:
├── Survey Lines   (ESRI GDB)
├── Survey Points  (ESRI GDB)
└── Survey Polygons (ESRI GDB)
```

**Rationale:**
- ESRI GDB is the standard format provided by geospatial agencies (GA, DMIRS, USGS)
- Maintains full spatial topology and relationships
- Includes metadata and coordinate system specifications
- Direct compatibility with existing geospatial tools

---

### Internal Conversion Pipeline

```
        GDB Input
           ↓
    ┌──────┴──────┐
    ↓             ↓
GeoParquet    Raster Stack
(Vector)      (COG GeoTIFF)
    ↓             ↓
    └──────┬──────┘
           ↓
    Feature Matrix
    (CSV for ML)
           ↓
      ML Model
```

#### 1. **GeoParquet** (Vector Data)
- **Format:** Apache Parquet with GeoArrow encoding
- **Use Case:** Interactive spatial queries, data exploration, API responses
- **Advantages:**
  - Columnar storage (10-100x compression vs. Shapefile)
  - Cloud-native (S3, GCS compatible)
  - Supports spatial indexing (Hilbert curves)
  - Language-agnostic (Python, R, Julia, Spark)
  - Direct integration with DuckDB, Polars, GeoPandas

**Implementation:**
```bash
python3 convert_gdb_to_geoparquet.py --input data/raw/wa_dmirs/survey_lines.gdb
```

---

#### 2. **Cloud Optimized GeoTIFF** (Raster Data)
- **Format:** GeoTIFF with internal tiling and overviews
- **Use Case:** Rasterized features, anomaly maps, satellite integration
- **Advantages:**
  - Efficient streaming (read only needed tiles)
  - HTTP range requests (no need to download full file)
  - Compatible with Web mapping (WMTS, TMS)
  - Standard for cloud geospatial (AWS, Google Cloud, Azure)
  - Faster than vector for pixel-based operations

**Implementation:**
```bash
python3 create_raster_stacks.py --input data/processed/*_geoparquet.parquet \
                               --resolution 100 \
                               --output data/processed/survey_rasters/
```

---

#### 3. **Feature Matrix** (ML Format Only)
- **Format:** CSV or Zarr arrays
- **Use Case:** Machine learning model training
- **Advantages:**
  - Tabular format for scikit-learn, XGBoost, LightGBM
  - Efficient tensor operations with NumPy/JAX
  - Supports batching and memory-mapped access
  - Direct integration with training pipelines

**Implementation:**
```bash
python3 extract_features.py --raster-stack data/processed/*.tif \
                           --output-zarr features.zarr
```

---

## Data Flow: MineExplorer Stack

```mermaid
graph TD
    A["ESRI GDB<br/>(Download)"] -->|convert_gdb_to_geoparquet| B["GeoParquet<br/>(Storage)"]
    A -->|create_raster_stacks| C["COG GeoTIFF<br/>(Rasters)"]
    B -->|Interactive| D["Web API<br/>(PostGIS/DuckDB)"]
    C -->|Streaming| E["Web Maps<br/>(Leaflet/Mapbox)"]
    B -->|Pixels| C
    C -->|extract_features| F["Feature Tensors<br/>(Zarr)"]
    F -->|train_model| G["ML Model<br/>(XGBoost)"]
    G -->|Predictions| H["Prospectivity Maps<br/>(Frontend)"]
```

---

## Why This Architecture?

### ✅ Storage Efficiency
- **GeoParquet:** 10-100x compression vs. Shapefile/GeoJSON
- **COG GeoTIFF:** Supports lossless compression (5-50x reduction)
- **CSV/Zarr:** Columnar storage for ML features (minimal overhead)

### ✅ Cloud-Native
- All formats stream efficiently from cloud storage (S3, GCS)
- No need to download entire datasets locally
- Supports serverless functions (Lambda, Cloud Functions)

### ✅ Performance
- **Spatial Queries:** DuckDB on Parquet ~100x faster than Shapefile
- **Raster Operations:** COG allows tile-based processing
- **ML Training:** Zarr enables memory-mapped access to 100+ GB datasets

### ✅ Tool Compatibility
- **GeoParquet:** GeoPandas, DuckDB, Polars, SF (R), Julia Geo
- **COG GeoTIFF:** GDAL, Rasterio, QGIS, ArcGIS, Leaflet, Mapbox
- **CSV/Zarr:** NumPy, Pandas, scikit-learn, XGBoost, PyTorch, TensorFlow

### ✅ Cost Optimization
- Reduced storage: Pay for 10-50 MB instead of 1-5 GB
- Reduced egress: Stream only needed data
- Reduced compute: Optimized formats reduce processing time

---

## Implementation Status

### ✅ Completed
- [x] ML workflow implemented with all 4 stages
- [x] `convert_gdb_to_geoparquet.py` - GDB → GeoParquet conversion
- [x] `create_raster_stacks.py` - Vector → Raster stacks (COG-optimized)
- [x] `extract_features.py` - Raster → Feature tensors
- [x] `train_model.py` - Feature tensors → Models
- [x] Makefile targets for full pipeline
- [x] Comprehensive documentation in `ML_WORKFLOW_GUIDE.md`

### 🔄 In Progress
- [ ] Download all Phase 2 + Phase 3 DMIRS datasets
- [ ] Generate labels from high-grade drill holes
- [ ] Train baseline prospectivity model

### 📋 Upcoming
- [ ] Deploy to production (GCP or AWS)
- [ ] Set up automated monthly retraining
- [ ] Integrate web API (PostGIS/DuckDB)

---

## Quick Start Commands

```bash
# 1. Download data
python3 download_dmirs_datasets.py --phase=2,3

# 2. Run complete ML pipeline
make ml-pipeline
  # OR run individual stages:
  # make ml-convert-gdb
  # make ml-create-rasters
  # make ml-extract-features
  # make ml-train

# 3. Verify outputs
ls -lh data/processed/*.parquet      # GeoParquet files
ls -lh data/processed/rasters/*.tif  # COG GeoTIFF files
ls -lh features.zarr/                # Feature tensors
ls -lh models/prospectivity_v1/      # Trained model
```

---

## References

- **Installation:** [ML_WORKFLOW_GUIDE.md](ML_WORKFLOW_GUIDE.md#installation)
- **Commands:** [ML_WORKFLOW_QUICK_REFERENCE.md](ML_WORKFLOW_QUICK_REFERENCE.md)
- **Technical Details:** [docs/DATA_SCHEMA.md](docs/DATA_SCHEMA.md)
- **GeoParquet Spec:** https://geoparquet.org/
- **COG Spec:** https://www.cogeo.org/

---

**Approved By:** MineExplorer Technical Team  
**Last Updated:** 2 March 2026
