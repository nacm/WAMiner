# ML Workflow Quick Reference

Quick command reference for the tensor-based ML workflow.

## Setup

```bash
# Install ML dependencies
pip install -r ml_requirements.txt

# Verify installation
python -c "import geopandas, xgboost, xarray; print('✓ All packages installed')"
```

## Complete Pipeline

```bash
# Run all stages
make ml-pipeline
```

## Individual Stages

### 1. Convert GDB to GeoParquet

```bash
# Convert all GDBs in directory
make ml-convert-gdb

# Or manually:
python convert_gdb_to_geoparquet.py --base-dir data/raw/wa_dmirs

# Convert specific GDB
python convert_gdb_to_geoparquet.py \
  --gdb-path data/raw/wa_dmirs/geology/bedrock.gdb
```

**Output**: `.parquet` files in same directory as `.gdb`

### 2. Create Raster Stacks

```bash
# Using Makefile
make ml-create-rasters

# Or manually:
python create_raster_stacks.py \
  --input-dir data/processed/parquet \
  --output-dir data/processed/rasters \
  --bounds 115.0 -35.0 129.0 -13.5 \
  --resolution 0.001

# With configuration file
python create_raster_stacks.py \
  --input-dir data/processed/parquet \
  --output-dir data/processed/rasters \
  --config raster_config.yaml
```

**Output**: `.tif` files in `data/processed/rasters/`

**Key Parameters**:
- `--bounds`: minx miny maxx maxy in EPSG:4326 (default: WA extent)
- `--resolution`: degrees per pixel (0.001 ≈ 100m, 0.01 ≈ 1km)

### 3. Extract Features

```bash
# Using Makefile
make ml-extract-features

# Or manually - Zarr format (best for large datasets)
python extract_features.py \
  --raster-dir data/processed/rasters \
  --output data/processed/features.zarr \
  --add-spatial \
  --add-windows \
  --window-sizes 3 5 7

# NPZ format (portable, smaller datasets)
python extract_features.py \
  --raster-dir data/processed/rasters \
  --output data/processed/features.npz \
  --add-spatial

# With mask (extract only specific pixels)
python extract_features.py \
  --raster-dir data/processed/rasters \
  --output data/processed/features_masked.npz \
  --mask data/processed/drill_hole_mask.tif
```

**Output**: `.zarr` directory or `.npz` file

**Key Parameters**:
- `--add-spatial`: Add x, y, lat, lon coordinates
- `--add-windows`: Add local statistics (mean, std) for window neighborhoods
- `--window-sizes`: Window sizes for local features (e.g., 3 5 7 for 3×3, 5×5, 7×7)
- `--mask`: Only extract features at masked pixels (saves memory)

### 4. Train Model

```bash
# Using Makefile (requires labels.npz)
make ml-train

# Or manually - XGBoost model
python train_model.py \
  --features data/processed/features.zarr \
  --labels data/processed/labels.npz \
  --model xgboost \
  --output models/prospectivity_v1 \
  --sample-negative 10.0

# Random Forest model
python train_model.py \
  --features data/processed/features.npz \
  --labels data/processed/labels.tif \
  --model random_forest \
  --output models/prospectivity_rf \
  --test-size 0.2

# Train both models
python train_model.py \
  --features data/processed/features.zarr \
  --labels data/processed/labels.npz \
  --model both \
  --output models/prospectivity_ensemble
```

**Output**: Model files in `models/prospectivity_*/`

**Key Parameters**:
- `--model`: `xgboost`, `random_forest`, or `both`
- `--test-size`: Validation fraction (default: 0.2)
- `--sample-negative`: Downsample negatives (e.g., 10.0 = 10:1 ratio)

## Creating Labels

Labels indicate known mineralization (1) vs background (0).

### From Drill Holes

```python
import numpy as np
import geopandas as gpd
import rasterio
from rasterio import features

# Load drill holes
drill_holes = gpd.read_parquet('data/processed/drill_holes.parquet')

# Filter for high-grade deposits
lithium = drill_holes[drill_holes['Li_ppm'] > 5000]

# Buffer to create target zones (~1km radius)
lithium['geometry'] = lithium.buffer(0.01)

# Load template raster for grid alignment
with rasterio.open('data/processed/rasters/template.tif') as src:
    transform = src.transform
    shape = (src.height, src.width)

# Rasterize deposits
shapes = ((geom, 1) for geom in lithium.geometry)
labels = features.rasterize(
    shapes,
    out_shape=shape,
    transform=transform,
    fill=0,
    dtype=np.uint8
)

# Save
np.savez_compressed('data/processed/labels.npz', labels=labels)
```

### From Known Deposits

```python
import geopandas as gpd

# Load known deposits shapefile
deposits = gpd.read_file('data/raw/known_deposits.shp')

# Filter for lithium deposits
lithium_deposits = deposits[deposits['commodity'] == 'Lithium']

# Continue with buffering and rasterization as above...
```

## Common Workflows

### Update with New Data

```bash
# 1. Download new DMIRS dataset
python download_dmirs_datasets.py --phase=2

# 2. Convert new GDB to parquet
python convert_gdb_to_geoparquet.py \
  --gdb-path data/raw/wa_dmirs/new_dataset.gdb

# 3. Regenerate rasters (includes new layer)
make ml-create-rasters

# 4. Re-extract features
make ml-extract-features

# 5. Retrain model
make ml-train
```

### Experiment with Resolution

```bash
# Coarse (1km pixels - fast, less detail)
python create_raster_stacks.py \
  --input-dir data/processed/parquet \
  --output-dir data/processed/rasters_1km \
  --resolution 0.01

# Fine (100m pixels - slow, more detail)
python create_raster_stacks.py \
  --input-dir data/processed/parquet \
  --output-dir data/processed/rasters_100m \
  --resolution 0.001

# Very fine (50m pixels - very slow)
python create_raster_stacks.py \
  --input-dir data/processed/parquet \
  --output-dir data/processed/rasters_50m \
  --resolution 0.0005
```

### Process Subset Region

```bash
# Focus on Pilbara region
python create_raster_stacks.py \
  --input-dir data/processed/parquet \
  --output-dir data/processed/rasters_pilbara \
  --bounds 117.0 -24.0 122.0 -20.0 \
  --resolution 0.001
```

### Extract Features for Prediction

```bash
# Extract features for entire region (no mask)
python extract_features.py \
  --raster-dir data/processed/rasters \
  --output data/processed/features_full.zarr \
  --add-spatial \
  --add-windows
```

## Troubleshooting

### Out of Memory

```bash
# Use coarser resolution
python create_raster_stacks.py ... --resolution 0.01

# Process smaller region
python create_raster_stacks.py ... --bounds 115 -35 120 -30

# Extract with mask
python extract_features.py ... --mask drill_holes.tif

# Disable window features
python extract_features.py ... # (omit --add-windows)
```

### Misaligned Rasters

```bash
# Check raster metadata
gdalinfo data/processed/rasters/layer1.tif

# Verify all rasters have same:
# - Size (width x height)
# - Origin coordinates
# - Pixel size
# - CRS

# If misaligned, regenerate with same parameters
rm -rf data/processed/rasters/*
make ml-create-rasters
```

### Poor Model Performance

```bash
# Check label distribution
python -c "import numpy as np; labels = np.load('data/processed/labels.npz')['labels']; print(f'Positive: {labels.sum()}, Negative: {(labels==0).sum()}')"

# Increase negative sampling ratio
python train_model.py ... --sample-negative 20.0

# Check feature importance
# (saved automatically in models/*/feature_importance.png)
```

## File Locations

```
data/
├── raw/
│   └── wa_dmirs/
│       ├── geology/
│       │   └── *.gdb/              # Original geodatabases
│       ├── geochemistry/
│       └── geophysics/
├── processed/
│   ├── parquet/
│   │   └── *.parquet               # Converted vector data
│   ├── rasters/
│   │   └── *.tif                   # Rasterized layers
│   ├── features.zarr/              # Extracted features (Zarr)
│   ├── features.npz                # Extracted features (NumPy)
│   └── labels.npz                  # Training labels
└── models/
    └── prospectivity_v1/
        ├── xgboost_model.json      # Trained model
        ├── scaler.pkl              # Feature scaler
        └── metadata.json           # Model metadata
```

## Performance Benchmarks

Typical processing times on 16GB RAM system:

| Stage | Resolution | Region | Time |
|-------|-----------|--------|------|
| GDB → Parquet | N/A | Full WA | ~5 min |
| Parquet → Raster | 0.001° | Full WA | ~30 min |
| Parquet → Raster | 0.01° | Full WA | ~3 min |
| Feature Extract | 0.001° | Full WA | ~45 min |
| Model Training | N/A | 100k samples | ~10 min |

## Next Steps

1. **Create labels** from drill hole data
2. **Train initial model** to establish baseline
3. **Analyze feature importance** to identify key data layers
4. **Iterate on features** by adding/removing layers
5. **Tune hyperparameters** for optimal performance
6. **Generate predictions** across full region
7. **Validate results** against known deposits

## Additional Resources

- [ML Workflow Guide](ML_WORKFLOW_GUIDE.md) - Detailed documentation
- [DMIRS Integration Guide](WA_DMIRS_INTEGRATION_GUIDE.md) - Data sources
- [Project Plan](proejct_plan.md) - Development roadmap
