# Frontend ML Integration - Complete Guide

**Date:** 2 March 2026  
**Status:** Implementation Complete

---

## Overview

The frontend has been updated to display ML prospectivity predictions directly on the interactive map. Users can toggle between gridded and heatmap visualizations of model predictions, with real-time prospectivity scoring aggregated at the pixel level.

---

## What's New

### New Components

#### 1. **ProspectivityLayer.jsx** 🆕
Located: `frontend/src/components/ProspectivityLayer.jsx`

Renders ML predictions with confidence-based color coding:
- **Red** (#dc2626): >80% confidence
- **Orange** (#f97316): >60% confidence  
- **Yellow** (#eab308): >40% confidence
- **Light Green** (#84cc16): >20% confidence
- **Gray** (#9ca3af): ≤20% confidence

Supports two visualization modes:
1. **Gridded** - Polygons aggregated by grid cell with statistics (min/max/std dev)
2. **Heatmap** - Point-based pixel-level predictions

**Props:**
- `geojson` - GeoJSON FeatureCollection from predictions
- `layerType` - 'gridded' or 'heatmap'
- `visible` - Boolean to control visibility

**Features:**
- Color-coded confidence indicators
- Interactive popups showing prediction statistics
- Opacity scaled to confidence scores
- Performance-optimized rendering

---

### Updated Components

#### 2. **App.jsx** (Updated)
- Added `prospectivityLayersData` state to hold loaded prediction layers
- Added new layer keys: `prospectivityGridded`, `prospectivityHeatmap`
- New `useEffect` hook to load prospectivity data on layer toggle
- Passes `prospectivityLayersData` to MapView

#### 3. **MapView.jsx** (Updated)
- Imported `ProspectivityLayer` component
- Added props: `prospectivityLayersData`
- Renders ProspectivityLayer components for gridded and heatmap views
- Conditional rendering: only shows layers when visible and data loaded

#### 4. **Sidebar.jsx** (Updated)
- Added "ML Predictions" section with red accent (#dc2626)
- New layer toggles:
  - **Prospectivity Grid (ML)** - Gridded predictions
  - **Prospectivity Heatmap (ML)** - Pixel-level predictions
- Integrated with layer toggle system

#### 5. **geojsonLoader.js** (Updated)
- Added `PROSPECTIVITY_LAYERS` configuration
- New function: `loadProspectivityLayer(layerKey)` - Load prediction GeoJSON
- New function: `getAvailableProspectivityLayers()` - Get all prospectivity layer keys
- Loads from `/frontend/public/local-data/` directory

---

## Data Pipeline

```
ML Training            Prediction Export       Frontend Display
─────────────         ─────────────────       ──────────────

features.zarr    →    predict_prospectivity.py   →   GeoJSON files
xgboost_model         ↓                             ↓
scaler.pkl            Generates:                   prospectivity_heatmap.geojson
labels.npz            • prospectivity.tif          prospectivity_gridded.geojson
                      • Heatmap GeoJSON    
                      • Gridded GeoJSON     →       MapView Component
                                                    ↓
                                                 Interactive Map
```

---

## File Organization

```
frontend/
├── public/
│   └── local-data/
│       ├── prospectivity_heatmap.geojson    ← Pixel-level predictions
│       └── prospectivity_gridded.geojson    ← Aggregated grid cells
│
├── src/
│   ├── App.jsx                              ← Updated with prospectivity state
│   ├── components/
│   │   ├── MapView.jsx                      ← Updated to render predictions
│   │   ├── Sidebar.jsx                      ← Updated with ML layer toggles
│   │   ├── ProspectivityLayer.jsx            ← NEW: Prediction renderer
│   │   ├── HeatmapLayer.jsx
│   │   ├── Legend.jsx
│   │   └── ...
│   │
│   └── utils/
│       ├── geojsonLoader.js                 ← Updated with prospectivity loading
│       ├── api.js
│       └── helpers.js
```

---

## Using Predictions in the Frontend

### 1. Running the Pipeline

Generate predictions from trained model:

```bash
# Option A: Run complete pipeline with predictions
make ml-pipeline
# Automatically generates prospectivity GeoJSON files in frontend/public/local-data/

# Option B: Generate predictions from existing trained model
make ml-predict
# Uses existing models in models/prospectivity_v1/
```

### 2. Starting the Frontend

```bash
# Start development server
make frontend

# Or manually:
cd frontend
npm run dev
```

### 3. Viewing Predictions on Map

1. **Open Frontend:** http://localhost:5173 (or http://localhost:3001)
2. **Sidebar → ML Predictions Section:**
   - Toggle **"Prospectivity Grid (ML)"** for aggregated predictions
   - Toggle **"Prospectivity Heatmap (ML)"** for pixel-level predictions
3. **Click on Features** to see prediction confidence scores
4. **Color-Coded Legend:**
   - Red = High confidence (>80%)
   - Orange = Medium-high (>60%)
   - Yellow = Medium (>40%)
   - Light Green = Low-medium (>20%)

---

## Frontend Architecture

### Component Flow

```
App (main state)
├── Sidebar (layer toggles)
│   └── prospectivityLayerConfig
├── MapView (map container)
│   ├── TileLayer (OpenStreetMap + Terrain)
│   ├── HeatmapLayer (legacy heatmap, optional)
│   ├── ProspectivityLayer (NEW - gridded)
│   ├── ProspectivityLayer (NEW - heatmap)
│   └── Drill Hole Markers
└── Legend (layer legend)
```

### Data Loading Flow

```
Layer Toggle
    ↓
App detects prospectivity layer toggled ON
    ↓
useEffect hook triggers
    ↓
loadProspectivityLayer() called
    ↓
Fetch GeoJSON from /local-data/
    ↓
setProspectivityLayersData()
    ↓
Pass to MapView via props
    ↓
ProspectivityLayer renders features
```

---

## Technical Details

### Python Prediction Script

**File:** `predict_prospectivity.py` (425 lines)

The new script generates predictions from trained models:

```bash
python predict_prospectivity.py \
  --features data/processed/features.zarr \
  --model models/prospectivity_v1/xgboost_model.json \
  --scaler models/prospectivity_v1/scaler.pkl \
  --output-tif data/processed/prospectivity.tif \
  --output-geojson frontend/public/local-data/prospectivity_heatmap.geojson \
  --output-gridded data/processed/prospectivity_gridded.geojson
```

**Classes:**
- `ProspectivityPredictor` - Manages predictions and exports

**Methods:**
- `predict()` - Generate predictions for all pixels
- `save_geotiff()` - Export as Cloud Optimized GeoTIFF
- `create_geojson_heatmap()` - Export pixel-level GeoJSON
- `create_gridded_geojson()` - Export aggregated grid GeoJSON

**Features:**
- Supports XGBoost and scikit-learn models
- Optional StandardScaler support
- Customizable confidence thresholds
- Cloud Optimized GeoTIFF output (COG)
- Multi-format export (TIF, GeoJSON)

---

## Configuration

### Layer Styling

Edit confidence colors in `ProspectivityLayer.jsx`:

```javascript
const getConfidenceColor = (confidence) => {
  if (confidence > 0.8) return '#dc2626'; // Red
  if (confidence > 0.6) return '#f97316'; // Orange
  if (confidence > 0.4) return '#eab308'; // Yellow
  if (confidence > 0.2) return '#84cc16'; // Light green
  return '#9ca3af'; // Gray
};
```

### Prediction Thresholds

In `Makefile` ml-predict target:

```makefile
--threshold 0.3            # Only show predictions >30% confidence
--sample-rate 10           # Include 1 out of every 10 pixels (for performance)
```

### Grid Cell Aggregation

In `predict_prospectivity.py`:

```python
predictor.create_gridded_geojson(
  predictions,
  output_path,
  bin_size=10,              # Aggregate 10x10 pixel bins
  threshold=0.3             # Only include cells with mean >30%
)
```

---

## Performance Considerations

### Frontend Optimization

1. **ProspectivityLayer Component**
   - Uses React.PureComponent for memoization
   - Only re-renders when data or visibility changes
   - Conditional rendering (don't render if not visible)

2. **GeoJSON Size**
   - Heatmap layer: ~10-50 KB (sampled every 10 pixels)
   - Gridded layer: ~2-5 KB (aggregated cells)
   - Reasonable for browser rendering (<100 MS load time)

3. **Interactive Features**
   - Click to see popup with confidence scores
   - No heavy computations in render loop
   - Opacity changes handled by CSS

### Python Prediction Optimization

1. **Batch Processing**
   - Vectorized operations with NumPy
   - XGBoost GPU acceleration (if available)
   - Processes all pixels in single pass

2. **Output Formats**
   - GeoJSON: Compact JSON for web
   - GeoTIFF: Efficient raster for analysis
   - Cloud Optimized: Supports  streaming reads

---

## Makefile Targets

### New Targets

```bash
make ml-predict
  - Loads trained model
  - Generates predictions for all pixels
  - Exports GeoJSON files to frontend
  - Creates COG GeoTIFF for analysis

make ml-pipeline
  - Runs complete workflow: GDB → GeoParquet → Rasters → Features → Model → Predictions
  - Includes model training AND prediction generation
```

### Typical Workflow

```bash
# 1. Download data
python3 download_dmirs_datasets.py --phase=2,3

# 2. Create labels from drill holes (manual step)
# See ML_WORKFLOW_GUIDE.md for label creation

# 3. Run complete ML pipeline with predictions
make ml-pipeline

# 4. Start frontend
make frontend

# 5. Open browser: http://localhost:5173
# 6. Toggle "ML Predictions" layers in sidebar to view
```

---

## Troubleshooting

### Issue: "Failed to load prospectivity layer"

**Solution:** Ensure prediction GeoJSON files exist:
```bash
ls -lh frontend/public/local-data/prospectivity_*.geojson
```

If missing, run:
```bash
make ml-predict
```

### Issue: "Cannot read properties of undefined"

**Solution:** Check prediction files are valid GeoJSON:
```bash
jq .type frontend/public/local-data/prospectivity_heatmap.geojson
# Should output: "FeatureCollection"
```

### Issue: Map shows no predictions even when layer is toggled

**Solution:** Check browser console for errors:
1. Open DevTools (F12)
2. Check Console tab for fetch errors
3. Check Network tab to see if GeoJSON files load
4. If 404, predictions haven't been generated yet

### Issue: Predictions load but don't render

**Solution:** Verify GeoJSON coordinates are within map bounds:
```bash
jq '.features[0].geometry.coordinates' frontend/public/local-data/prospectivity_gridded.geojson
# Should be [longitude, latitude] in range ~[115, -30] for WA
```

---

## Next Steps

### Feature Enhancements

- [ ] Add confidence histogram in sidebar
- [ ] Support for multi-model ensemble predictions
- [ ] Time-series prospectivity updates
- [ ] Export predictions as CSV for analysis
- [ ] Compare model predictions side-by-side
- [ ] Drill target ranking based on prospectivity

### ML Improvements

- [ ] Incorporate uncertainty estimates
- [ ] Deep learning (CNN) predictions
- [ ] Multi-class prospectivity (Li, REE, Cu)
- [ ] Real-time model retraining on new data

### Integration

- [ ] Connect to backend API for on-demand predictions
- [ ] Store predictions in PostGIS/DuckDB
- [ ] Web service for batch prediction requests
- [ ] Mobile app for field use

---

## References

- **ML Workflow Guide:** [ML_WORKFLOW_GUIDE.md](../ML_WORKFLOW_GUIDE.md)
- **Frontend README:** [frontend/README.md](../../frontend/README.md)
- **Data Architecture:** [DATA_ARCHITECTURE_RECOMMENDATION.md](../DATA_ARCHITECTURE_RECOMMENDATION.md)
- **Prospectivity Script:** [predict_prospectivity.py](../predict_prospectivity.py)

---

**Last Updated:** 2 March 2026  
**Maintainer:** MineExplorer Technical Team
