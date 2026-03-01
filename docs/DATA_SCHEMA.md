# Data Schema Documentation

## Overview
This document defines the BigQuery table schemas for the Critical Minerals AI platform.

---

## Dataset: `raw_data`

Raw data ingested directly from external sources.

### Table: `raw_data.ga_drill_holes`

GA Drill Hole logs with lithium assays.

| Field Name | Type | Mode | Description |
|------------|------|------|-------------|
| `hole_id` | STRING | REQUIRED | Unique drill hole identifier |
| `latitude` | FLOAT64 | REQUIRED | WGS84 latitude coordinate |
| `longitude` | FLOAT64 | REQUIRED | WGS84 longitude coordinate |
| `depth_from` | FLOAT64 | NULLABLE | Sample start depth (meters) |
| `depth_to` | FLOAT64 | NULLABLE | Sample end depth (meters) |
| `interval_length` | FLOAT64 | NULLABLE | Interval length = depth_to - depth_from |
| `Li_ppm` | FLOAT64 | NULLABLE | Lithium concentration in ppm |
| `Li2O_percent` | FLOAT64 | NULLABLE | Lithium oxide percentage (2.5% = 18,284 ppm) |
| `lithology` | STRING | NULLABLE | Rock type (e.g., "spodumene pegmatite", "granodiorite") |
| `alteration` | STRING | NULLABLE | Alteration type (e.g., "clay", "feldspar") |
| `company` | STRING | NULLABLE | Exploration company name |
| `state` | STRING | NULLABLE | Australian state code (e.g., "WA") |
| `ingestion_timestamp` | TIMESTAMP | REQUIRED | UTC timestamp when record was ingested |

#### Partitioning
- **Partition Field:** `ingestion_timestamp` (daily)
- **Optimization:** Reduces query costs for recent data

#### Clustering
- **Cluster Fields:** `state`, `lithology`
- **Optimization:** Speeds up spatial and lithology-based queries

---

### Table: `raw_data.gswa_faults` (Phase 2)

Geological faults from GSWA mapping.

| Field Name | Type | Mode | Description |
|------------|------|------|-------------|
| `fault_id` | STRING | REQUIRED | Unique fault identifier |
| `fault_name` | STRING | NULLABLE | Named fault (e.g., "Pilbara Shear Zone") |
| `fault_geometry` | GEOGRAPHY | REQUIRED | WGS84 fault line (LINESTRING) |
| `fault_type` | STRING | NULLABLE | Strike-slip, dip-slip, thrust, etc. |
| `age_min_ma` | INT64 | NULLABLE | Minimum age (million years ago) |
| `age_max_ma` | INT64 | NULLABLE | Maximum age (million years ago) |
| `ingestion_timestamp` | TIMESTAMP | REQUIRED | UTC timestamp |

---

### Table: `raw_data.landgate_tenements` (Phase 2)

Tenement boundaries and metadata.

| Field Name | Type | Mode | Description |
|------------|------|------|-------------|
| `tenement_id` | STRING | REQUIRED | Unique tenement number |
| `tenement_type` | STRING | REQUIRED | E.g., "EL" (Exploration License) |
| `holder_name` | STRING | NULLABLE | Company holding tenement |
| `issue_date` | DATE | NULLABLE | Date tenement was granted |
| `expiry_date` | DATE | NULLABLE | Expiry date of tenement |
| `area_km2` | FLOAT64 | NULLABLE | Area in square kilometers |
| `geometry` | GEOGRAPHY | REQUIRED | WGS84 polygon boundary |
| `ingestion_timestamp` | TIMESTAMP | REQUIRED | UTC timestamp |

---

### Table: `raw_data.geophysical_grid` (Phase 3)

Magnetic and gravity survey data on regular grid.

| Field Name | Type | Mode | Description |
|------------|------|------|-------------|
| `grid_cell_id` | STRING | REQUIRED | Cell identifier (e.g., "E=450000_N=7500000") |
| `latitude` | FLOAT64 | REQUIRED | Grid cell center latitude |
| `longitude` | FLOAT64 | REQUIRED | Grid cell center longitude |
| `magnetic_nanoTesla` | FLOAT64 | NULLABLE | Magnetic field strength |
| `gravity_mGal` | FLOAT64 | NULLABLE | Gravity anomaly (milligals) |
| `survey_date` | DATE | NULLABLE | Survey date |
| `survey_agency` | STRING | NULLABLE | E.g., "Geoscience Australia" |
| `ingestion_timestamp` | TIMESTAMP | REQUIRED | UTC timestamp |

#### Clustering
- **Cluster Fields:** `latitude`, `longitude`

---

### Table: `raw_data.sentinel2_indices` (Phase 4)

Satellite-derived surface indices.

| Field Name | Type | Mode | Description |
|------------|------|------|-------------|
| `scene_id` | STRING | REQUIRED | Sentinel-2 scene identifier |
| `latitude` | FLOAT64 | REQUIRED | Pixel center latitude |
| `longitude` | FLOAT64 | REQUIRED | Pixel center longitude |
| `acquisition_date` | DATE | NULLABLE | Image acquisition date |
| `NDVI` | FLOAT64 | NULLABLE | Normalized Difference Vegetation Index |
| `EVI` | FLOAT64 | NULLABLE | Enhanced Vegetation Index |
| `mineral_index` | FLOAT64 | NULLABLE | Custom alteration index |
| `cloud_percentage` | FLOAT64 | NULLABLE | Cloud cover percentage |

---

## Dataset: `feature_store`

Engineered features ready for ML training.

### Table: `feature_store.lithium_features`

All features derived for lithium prospectivity modeling.

| Field Name | Type | Mode | Description |
|------------|------|------|-------------|
| `feature_id` | STRING | REQUIRED | Unique feature record ID |
| `hole_id` | STRING | REQUIRED | Original drill hole ID (FK) |
| `latitude` | FLOAT64 | REQUIRED | WGS84 latitude |
| `longitude` | FLOAT64 | REQUIRED | WGS84 longitude |
| `depth_from` | FLOAT64 | NULLABLE | Sample depth start |
| `depth_to` | FLOAT64 | NULLABLE | Sample depth end |
| `interval_length` | FLOAT64 | NULLABLE | Computed interval length |
| `lithology_encoded` | INT64 | NULLABLE | Label-encoded lithology |
| `alteration_encoded` | INT64 | NULLABLE | Label-encoded alteration |
| `distance_to_fault_km` | FLOAT64 | NULLABLE | Distance to nearest fault |
| `magnetic_score` | FLOAT64 | NULLABLE | Normalized magnetic value |
| `gravity_score` | FLOAT64 | NULLABLE | Normalized gravity value |
| `ndvi_mean` | FLOAT64 | NULLABLE | Mean NDVI in 1km buffer |
| `mineral_index_mean` | FLOAT64 | NULLABLE | Alteration index in buffer |
| `tenement_area_km2` | FLOAT64 | NULLABLE | Host tenement area |
| `avg_grade_Li_ppm` | FLOAT64 | NULLABLE | Average Li grade at hole |
| `max_grade_Li_ppm` | FLOAT64 | NULLABLE | Maximum observed Li grade |
| `prospective_label` | INT64 | NULLABLE | Target: 1=high prospect, 0=low |
| `feature_timestamp` | TIMESTAMP | REQUIRED | When features were computed |
| **Model Metadata** | | | |
| `feature_version` | STRING | NULLABLE | Schema version (e.g., "1.0") |
| `pipeline_run_id` | STRING | NULLABLE | Dataflow job ID |

#### Partitioning & Clustering
- **Partition Field:** `feature_timestamp` (daily)
- **Cluster Fields:** `latitude`, `longitude`, `prospective_label`

---

## Dataset: `ml_models`

Trained models, predictions, and evaluation results.

### Table: `ml_models.model_registry`

Metadata about trained models.

| Field Name | Type | Mode | Description |
|------------|------|------|-------------|
| `model_id` | STRING | REQUIRED | Unique model identifier (e.g., "xgb_v1.2") |
| `model_type` | STRING | REQUIRED | E.g., "XGBoost", "RandomForest", "Ensemble" |
| `gcs_path` | STRING | REQUIRED | GCS path to saved model artifacts |
| `training_dataset_version` | STRING | NULLABLE | Feature store version used |
| `training_date` | DATE | REQUIRED | When model was trained |
| `train_accuracy` | FLOAT64 | NULLABLE | Accuracy on training set |
| `validation_accuracy` | FLOAT64 | NULLABLE | Accuracy on validation set |
| `test_accuracy` | FLOAT64 | NULLABLE | Accuracy on hold-out test set |
| `num_features` | INT64 | NULLABLE | Number of input features |
| `feature_importance_json` | STRING | NULLABLE | Top features as JSON |
| `status` | STRING | REQUIRED | "ACTIVE", "ARCHIVED", "CANDIDATE" |
| `created_timestamp` | TIMESTAMP | REQUIRED | Creation timestamp |

### Table: `ml_models.prospectivity_predictions` (Phase 2+)

Batch predictions of prospectivity scores.

| Field Name | Type | Mode | Description |
|------------|------|------|-------------|
| `prediction_id` | STRING | REQUIRED | Unique prediction ID |
| `grid_cell_id` | STRING | REQUIRED | Regular grid cell |
| `latitude` | FLOAT64 | REQUIRED | Cell center latitude |
| `longitude` | FLOAT64 | REQUIRED | Cell center longitude |
| `prospectivity_score` | FLOAT64 | REQUIRED | Probability 0-1 of high prospect |
| `prospectivity_class` | STRING | REQUIRED | "HIGH" (>0.7), "MEDIUM" (0.4-0.7), "LOW" (<0.4) |
| `confidence_interval_lower` | FLOAT64 | NULLABLE | 95% CI lower bound |
| `confidence_interval_upper` | FLOAT64 | NULLABLE | 95% CI upper bound |
| `model_id` | STRING | REQUIRED | Model used for prediction (FK) |
| `prediction_timestamp` | TIMESTAMP | REQUIRED | Prediction time |

#### Partitioning & Clustering
- **Partition Field:** `prediction_timestamp` (daily)
- **Cluster Fields:** `latitude`, `longitude`

---

## View: `prospectivity_summary`

Aggregated prospectivity scores per tenement.

```sql
SELECT
  tenement_id,
  ARRAY_AGG(DISTINCT prospectivity_class) as classes_present,
  COUNT(*) as grid_cells,
  AVG(prospectivity_score) as avg_prospectivity,
  PERCENTILE_CONT(prospectivity_score, 0.9) OVER () as p90_prospectivity,
  SUM(CASE WHEN prospectivity_score > 0.7 THEN 1 ELSE 0 END) as high_prospect_cells,
  MAX(prediction_timestamp) as latest_update
FROM ml_models.prospectivity_predictions p
JOIN raw_data.landgate_tenements t
  ON ST_CONTAINS(t.geometry, ST_GEOGPOINT(p.longitude, p.latitude))
GROUP BY tenement_id
ORDER BY avg_prospectivity DESC;
```

---

## Encoding Reference

### Lithology Encoding (Label encoded)
Common mappings used in feature store:
```
1 = Spodumene Pegmatite
2 = Lepidolite Pegmatite
3 = Granite/Granodiorite
4 = Metasediments
5 = Micaceous Schist
6 = Other
0 = Unknown
```

### Alteration Encoding
```
1 = Clay
2 = Feldspar
3 = Mica
4 = Silica
5 = Multiple
0 = None/Unknown
```

---

## Query Examples

### Find Top Prospective Drill Holes
```sql
SELECT
  hole_id, latitude, longitude,
  avg_grade_Li_ppm,
  MAX(prospectivity_label) as is_prospective,
  COUNT(*) as num_samples
FROM feature_store.lithium_features
WHERE prospectivity_label = 1
  AND avg_grade_Li_ppm > 500
GROUP BY hole_id, latitude, longitude
ORDER BY avg_grade_Li_ppm DESC
LIMIT 20;
```

### Model Performance Comparison
```sql
SELECT
  model_id, model_type,
  training_date,
  validation_accuracy,
  test_accuracy,
  num_features
FROM ml_models.model_registry
WHERE status = 'ACTIVE'
ORDER BY test_accuracy DESC;
```

### Spatial Prospectivity Grid
```sql
SELECT
  grid_cell_id, latitude, longitude,
  prospectivity_score,
  prospectivity_class,
  t.tenement_id,
  t.holder_name
FROM ml_models.prospectivity_predictions p
LEFT JOIN raw_data.landgate_tenements t
  ON ST_CONTAINS(t.geometry, ST_GEOGPOINT(p.longitude, p.latitude))
WHERE prospectivity_score > 0.6
  AND prediction_timestamp = CURRENT_DATE()
ORDER BY prospectivity_score DESC;
```

---

## Import/Export

### Export to GeoJSON
```bash
bq extract \
  --format=NEWLINE_DELIMITED_JSON \
  ml_models.prospectivity_predictions \
  gs://YOUR_BUCKET/exports/prospectivity.ndjson

# Convert to GeoJSON for Mapbox
python scripts/ndjson_to_geojson.py \
  gs://YOUR_BUCKET/exports/prospectivity.ndjson \
  gs://YOUR_BUCKET/exports/prospectivity.geojson
```

### Import from CSV
```bash
python etl/pipelines/01_ga_drill_holes.py \
  --input=gs://YOUR_BUCKET/raw/ga_drill_holes/data.csv \
  --output=YOUR_PROJECT:raw_data.ga_drill_holes
```

