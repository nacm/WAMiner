# ML Workflow Guide: Tensor-Based Mineral Prospectivity

This guide describes the new tensor-based ML workflow for mineral prospectivity mapping using rasterized features and deep feature extraction.

## Overview

The ML workflow processes geospatial vector data through a series of transformations to create pixel-based feature cubes suitable for machine learning:

```
.gdb files → GeoParquet → Raster Stacks → Feature Cube → Trained Model
```

### Workflow Stages

1. **GDB → GeoParquet**: Convert ESRI Geodatabase to efficient columnar format
2. **GeoParquet → Raster Stacks**: Rasterize vector data to aligned grids
3. **Raster Stacks → Feature Cube**: Extract multi-dimensional features per pixel
4. **Feature Cube → ML Model**: Train prospectivity model on feature tensors

## Why This Approach?

### Advantages Over Point-Based Models

- **Spatial Context**: Captures local patterns through window features
- **Uniform Grid**: Consistent pixel-based representation across all layers
- **Scalability**: Zarr/HDF5 storage enables processing large regions
- **Feature Engineering**: Automated spatial feature generation (distance, density, etc.)
- **Deep Learning Ready**: Tensor format compatible with CNNs and transformers

### Suitable Model Types

- Gradient Boosted Trees (XGBoost, LightGBM)
- Random Forests
- Convolutional Neural Networks (CNNs)
- Vision Transformers (ViT)
- U-Net architectures

## Installation

### Prerequisites

```bash
# Python 3.9+
python --version

# GDAL (required for geopandas/fiona)
# macOS:
brew install gdal

# Ubuntu/Debian:
sudo apt-get install gdal-bin libgdal-dev

# Set GDAL version for Python bindings
export GDAL_VERSION=$(gdal-config --version)
```

### Install ML Dependencies

```bash
pip install -r ml_requirements.txt
```

### Optional: GPU Support

For XGBoost GPU acceleration:

```bash
pip install xgboost[gpu]==2.0.3
```

## Quick Start

### Run Complete Pipeline

```bash
make ml-pipeline
```

This runs all stages:
1. Convert GDBs to GeoParquet
2. Create raster stacks
3. Extract features
4. Train model

### Run Individual Stages

```bash
# Stage 1: Convert GDB to GeoParquet
make ml-convert-gdb

# Stage 2: Create raster stacks
make ml-create-rasters

# Stage 3: Extract features
make ml-extract-features

# Stage 4: Train model (requires labels)
make ml-train
```

## Detailed Workflow

### Stage 1: GDB to GeoParquet

**Script**: `convert_gdb_to_geoparquet.py`

Converts ESRI Geodatabase files to GeoParquet format, which provides:
- Better compression than Shapefiles/GeoJSON
- Columnar storage for efficient querying
- Fast I/O with Apache Arrow
- Preserves all attributes and geometries

**Usage**:

```bash
# Convert all GDBs in directory
python convert_gdb_to_geoparquet.py --base-dir data/raw/wa_dmirs

# Convert specific GDB
python convert_gdb_to_geoparquet.py \
  --gdb-path data/raw/wa_dmirs/geology/bedrock.gdb \
  --output-dir data/processed/parquet
```

**Output**: `.parquet` files (one per GDB layer) in same directory as GDB

**Key Features**:
- Automatic CRS detection and transformation to WGS84
- Preserves all attribute columns
- Validates geometry types
- Reports feature counts and file sizes

### Stage 2: Raster Stack Creation

**Script**: `create_raster_stacks.py`

Converts vector GeoParquet data to aligned raster grids, creating a multi-band "stack" of features.

**Rasterization Methods**:

| Geometry Type | Method | Output |
|--------------|---------|---------|
| Points | Density/attribute aggregation | Point count or mean/max attribute per pixel |
| Lines | Proximity with buffering | Binary presence + distance raster |
| Polygons | Attribute rasterization | Continuous or categorical values |

**Usage**:

```bash
# Basic rasterization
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

**Configuration Example** (`raster_config.yaml`):

```yaml
StateGeochem:
  attribute: AU_PPM  # Rasterize gold values
  aggregation: max   # Use maximum value per pixel

WAROX_Lithology:
  attribute: UNITNAME
  categorical: true   # Encode as integer categories

WAROX_Structures:
  buffer: 0.0002     # 20m buffer for visibility
  distance: true     # Also create distance raster
```

**Output**:
- One `.tif` file per layer (e.g., `StateGeochem_AU_PPM.tif`)
- Additional `_distance.tif` files for line features
- All rasters aligned to same grid (bounds, resolution, CRS)

**Parameters**:
- `--bounds`: Geographic extent (minx, miny, maxx, maxy) in EPSG:4326
- `--resolution`: Pixel size in degrees (0.001 ≈ 100m at equator)
- `--config`: YAML file with layer-specific settings

### Stage 3: Feature Extraction

**Script**: `extract_features.py`

Reads aligned rasters and extracts multi-dimensional feature vectors for each pixel.

**Feature Types**:

1. **Base Features**: Direct raster values (geology, geochemistry, etc.)
2. **Spatial Features**: Coordinates (x, y, lat, lon) - useful for spatial trends
3. **Window Features**: Local statistics (mean, std) for multiple window sizes

**Usage**:

```bash
# Extract features to Zarr format (efficient for large arrays)
python extract_features.py \
  --raster-dir data/processed/rasters \
  --output data/processed/features.zarr \
  --add-spatial \
  --add-windows \
  --window-sizes 3 5 7

# Extract to compressed NumPy (smaller, portable)
python extract_features.py \
  --raster-dir data/processed/rasters \
  --output data/processed/features.npz \
  --add-spatial

# Extract only specific pixels (e.g., near drill holes)
python extract_features.py \
  --raster-dir data/processed/rasters \
  --output data/processed/features_masked.npz \
  --mask data/processed/drill_hole_mask.tif
```

**Output Formats**:

| Format | Use Case | Storage |
|--------|----------|---------|
| `.zarr` | Large datasets, incremental access | Directory of chunks |
| `.npz` | Smaller datasets, portability | Single compressed file |

**Window Features**:

For each base feature and each window size (e.g., 3x3, 5x5, 7x7):
- `feature_mean_3`: Local mean in 3x3 window
- `feature_std_3`: Local standard deviation in 3x3 window

This captures local texture and variability, useful for detecting anomalies.

### Stage 4: Model Training

**Script**: `train_model.py`

Trains machine learning models on extracted feature cubes.

**Usage**:

```bash
# Train XGBoost model
python train_model.py \
  --features data/processed/features.zarr \
  --labels data/processed/labels.npz \
  --model xgboost \
  --output models/prospectivity_v1 \
  --sample-negative 10.0

# Train Random Forest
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

**Label Formats**:

Labels indicate known mineralization (1) vs background (0):

- `.tif`: Raster mask (same grid as features)
- `.npy`: NumPy array (height × width)
- `.npz`: Compressed with metadata

**Creating Labels from Drill Holes**:

```python
import numpy as np
import geopandas as gpd
import rasterio
from rasterio import features

# Load drill holes with lithium grades
drill_holes = gpd.read_parquet('data/processed/drill_holes.parquet')

# Filter for high-grade lithium
lithium_deposits = drill_holes[drill_holes['Li_ppm'] > 5000]

# Buffer to create areas of interest
lithium_deposits['geometry'] = lithium_deposits.buffer(0.01)  # ~1km buffer

# Rasterize to match feature grid
with rasterio.open('data/processed/rasters/template.tif') as src:
    transform = src.transform
    shape = (src.height, src.width)

shapes = ((geom, 1) for geom in lithium_deposits.geometry)
labels = features.rasterize(
    shapes,
    out_shape=shape,
    transform=transform,
    fill=0,
    dtype=np.uint8
)

# Save labels
np.savez_compressed('data/processed/labels.npz', labels=labels)
```

**Training Parameters**:

- `--test-size`: Validation set fraction (default: 0.2)
- `--sample-negative`: Downsample negative class (e.g., 10.0 = 10:1 negative:positive ratio)
- `--model`: `xgboost`, `random_forest`, or `both`

**Outputs**:

```
models/prospectivity_v1/
├── xgboost_model.json          # Trained model
├── scaler.pkl                   # Feature standardization
├── metadata.json                # Feature names, metrics
└── feature_importance.png       # Feature importance plot
```

**Evaluation Metrics**:

- **AUROC** (Area Under ROC Curve): Overall discrimination ability
- **AUPRC** (Area Under Precision-Recall Curve): Performance with imbalanced classes

## Advanced Topics

### Custom Feature Engineering

Create additional features from existing rasters:

```python
import numpy as np
import rasterio

# Load distance to faults
with rasterio.open('data/processed/rasters/structures_distance.tif') as src:
    dist_faults = src.read(1)
    profile = src.profile

# Create proximity zone indicator
proximity_faults = (dist_faults < 0.01).astype(np.float32)

# Save new feature
with rasterio.open('proximity_faults.tif', 'w', **profile) as dst:
    dst.write(proximity_faults, 1)
```

### Multi-Resolution Features

Create features at different scales:

```bash
# Fine-scale (100m resolution)
python create_raster_stacks.py \
  --resolution 0.001 \
  --output-dir data/processed/rasters_100m

# Coarse-scale (1km resolution)
python create_raster_stacks.py \
  --resolution 0.01 \
  --output-dir data/processed/rasters_1km
```

### Deep Learning with CNN

```python
import torch
import torch.nn as nn
import xarray as xr

# Load feature cube
ds = xr.open_zarr('data/processed/features.zarr')
X = np.stack([ds[name].values for name in ds.data_vars], axis=0)  # (features, height, width)

# Simple CNN architecture
class ProspectivityCNN(nn.Module):
    def __init__(self, in_channels):
        super().__init__()
        self.conv1 = nn.Conv2d(in_channels, 64, kernel_size=3, padding=1)
        self.conv2 = nn.Conv2d(64, 128, kernel_size=3, padding=1)
        self.conv3 = nn.Conv2d(128, 1, kernel_size=1)
        
    def forward(self, x):
        x = torch.relu(self.conv1(x))
        x = torch.relu(self.conv2(x))
        x = torch.sigmoid(self.conv3(x))
        return x

model = ProspectivityCNN(in_channels=X.shape[0])
```

## Performance Optimization

### Memory Management

For large regions, process in tiles:

```python
from rasterio.windows import Window

# Process 1000x1000 pixel tiles
tile_size = 1000

for row in range(0, height, tile_size):
    for col in range(0, width, tile_size):
        window = Window(col, row, tile_size, tile_size)
        
        # Read tile from all rasters
        tile_features = []
        for raster_path in raster_paths:
            with rasterio.open(raster_path) as src:
                tile = src.read(1, window=window)
                tile_features.append(tile)
        
        # Process tile...
```

### Parallel Processing

Use Dask for parallel rasterization:

```python
import dask.array as da

# Convert to Dask array
features_dask = da.from_zarr('data/processed/features.zarr')

# Parallel computations
mean_features = features_dask.mean(axis=(0, 1)).compute()
```

## Troubleshooting

### Common Issues

**Out of Memory**:
- Reduce `--resolution` (use coarser pixels)
- Process smaller `--bounds` regions
- Use `--mask` to extract only relevant pixels
- Disable `--add-windows` to reduce feature count

**Misaligned Rasters**:
- Verify all GeoParquet files have same CRS
- Check that `--bounds` encompass all data
- Ensure consistent `--resolution` across runs

**Poor Model Performance**:
- Check label quality (are positive samples representative?)
- Increase `--sample-negative` to balance classes
- Add more diverse features (geochemistry, geophysics)
- Tune model hyperparameters

**Slow Rasterization**:
- Use simpler geometries (simplify polygons first)
- Reduce `--buffer` distance for line features
- Process layers in parallel (run multiple scripts)

## References

### File Formats

- [GeoParquet Specification](https://geoparquet.org/)
- [Zarr Format](https://zarr.readthedocs.io/)
- [Cloud Optimized GeoTIFF](https://www.cogeo.org/)

### Machine Learning

- [XGBoost GPU Support](https://xgboost.readthedocs.io/en/stable/gpu/index.html)
- [Scikit-learn Feature Extraction](https://scikit-learn.org/stable/modules/feature_extraction.html)

### Geospatial ML

- [Rasterio Cookbook](https://rasterio.readthedocs.io/en/latest/topics/index.html)
- [GeoPandas User Guide](https://geopandas.org/en/stable/docs/user_guide.html)

## Next Steps

1. **Label Creation**: Create high-quality labels from drill hole data
2. **Feature Selection**: Use model feature importance to identify key layers
3. **Hyperparameter Tuning**: Optimize model parameters with cross-validation
4. **Ensemble Models**: Combine XGBoost + Random Forest predictions
5. **Uncertainty Quantification**: Use model ensembles to estimate prediction confidence
6. **Production Deployment**: Export model to ONNX for fast inference
