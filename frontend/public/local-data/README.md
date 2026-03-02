# Frontend Local Data

This directory contains local GeoJSON data files for the MineExplorer frontend.

## Files

### ML Prospectivity Predictions

#### prospectivity_gridded.geojson
Aggregated ML prospectivity predictions in grid cells.

**Current Status:** Contains example/placeholder data (3 features)

**To generate real predictions:**
```bash
make ml-predict
# Or run complete pipeline:
make ml-pipeline
```

**Properties:**
- `confidence` - Mean prospectivity score (0-1)
- `min` - Minimum score in cell
- `max` - Maximum score in cell
- `std` - Standard deviation in cell
- `x`, `y` - Grid coordinates

#### prospectivity_heatmap.geojson
Pixel-level ML prospectivity predictions as points.

**Current Status:** Contains example/placeholder data (6 features)

**To generate real predictions:**
```bash
make ml-predict
# Or run complete pipeline:
make ml-pipeline
```

**Properties:**
- `confidence` - Prospectivity score (0-1)
- `x`, `y` - Pixel coordinates

## Generating Real Predictions

The placeholder files above are minimal examples to demonstrate the data structure. To generate actual ML predictions:

### Prerequisites
1. **Features extracted:** Run `make ml-extract-features`
2. **Model trained:** Run `make ml-train`
3. **Labels created:** Create `data/processed/labels.npz` from drill hole data

### Generate Predictions
```bash
# Option 1: Just predictions (if model already trained)
make ml-predict

# Option 2: Complete pipeline
make ml-pipeline
```

This will:
1. Load trained XGBoost/RF model from `models/prospectivity_v1/`
2. Generate predictions for all feature pixels
3. Export GeoJSON files to this directory
4. Override placeholder files with real data

### Output Sizes
- **Gridded:** ~2-5 KB (100-500 cells)
- **Heatmap:** ~10-50 KB (1000-5000 points, sampled)

## Troubleshooting

### "Prospectivity data not available" warning in console
This is normal if you haven't run the ML pipeline yet. The app will use placeholder data for demonstration.

### Files exist but map shows no predictions
1. Check browser console for errors
2. Verify files are valid JSON: `jq .type prospectivity_gridded.geojson`
3. Check coordinates are within map bounds (Western Australia: ~115-129°E, -35 to -13.5°N)

### Want to reset to placeholders
```bash
git checkout frontend/public/local-data/prospectivity_*.geojson
```

## See Also
- [FRONTEND_ML_INTEGRATION.md](../../../FRONTEND_ML_INTEGRATION.md) - Complete frontend ML guide
- [ML_WORKFLOW_GUIDE.md](../../../ML_WORKFLOW_GUIDE.md) - ML workflow documentation
- [predict_prospectivity.py](../../../predict_prospectivity.py) - Prediction export script
