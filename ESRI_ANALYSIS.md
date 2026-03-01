# ESRI Geodatabase Analysis Report

## 📦 Data Summary

**File:** `MINERAL_Expl_Drillholes_Openfile_GDA2020_GDB`
- **Format:** ESRI File Geodatabase (.gdb)
- **Location:** `data/raw/ga_drill_holes/`
- **Coordinate System:** GDA2020
- **File Size:** Multiple files (49 total files)
- **Geodatabase Status:** ✅ Valid ESRI Geodatabase

---

## 📊 Geodatabase Structure

| Component | Count | Description |
|-----------|-------|-------------|
| **Tables** | 8 | Data tables (.gdbtable files) |
| **Spatial Indexes** | 2 | Spatial search indexes (.spx files) |
| **Index Files** | 17 | Attribute indexes (.atx files) |
| **Table Indexes** | 8 | Table structure indexes (.gdbtablx) |
| **All Files** | 49 | Total files in geodatabase |

### Layers Identified
1. **MINERAL_Expl_Drillholes_Openfile** - Main drill hole data table

---

## 🔧 Data Extraction Options

### Option 1: Quick CSV Export (Recommended)

```bash
# Install required tools (if not already done)
pip3 install geopandas fiona shapely

# Run the extraction script
python3 extract_gdb_to_csv.py
```

This will:
- Read the geodatabase
- Extract coordinates from geometry
- Map fields to pipeline schema
- Output: `extracted_drillholes.csv`

### Option 2: Manual GDAL Conversion

```bash
# Install GDAL command-line tools (macOS)
brew install gdal

# List layers
ogrinfo data/raw/ga_drill_holes/MINERAL_Expl_Drillholes_Openfile_GDA2020_GDB/ESRI/GEODATABASE/MINERAL_Expl_Drillholes_Openfile.gdb

# Convert to shapefile
ogr2ogr -f "ESRI Shapefile" drillholes.shp data/raw/ga_drill_holes/MINERAL_Expl_Drillholes_Openfile_GDA2020_GDB/ESRI/GEODATABASE/MINERAL_Expl_Drillholes_Openfile.gdb

# Convert to CSV
ogr2ogr -f CSV drillholes.csv data/raw/ga_drill_holes/MINERAL_Expl_Drillholes_Openfile_GDA2020_GDB/ESRI/GEODATABASE/MINERAL_Expl_Drillholes_Openfile.gdb
```

### Option 3: ArcGIS Pro / QGIS

1. Open QGIS
2. Layer → Add Layer → GeoPackage/Geodatabase
3. Select the .gdb directory
4. Load the `MINERAL_Expl_Drillholes_Openfile` layer
5. Right-click → Export As → CSV

---

## 📋 Expected Fields

Based on the Geoscience Australia standard drill hole data schema, the geodatabase likely contains:

### Required Coordinate/Location Fields
- `LATITUDE` or similar - Latitude coordinate (WGS84)
- `LONGITUDE` or similar - Longitude coordinate (WGS84)
- `Geometry` - Point geometry (can be converted to lat/lon)

### Expected Assay Fields
- `Li_ppm` - Lithium concentration in parts per million
- `Li2O_percent` - Lithium oxide percentage
- Similar fields for other elements

### Expected Sample Data
- `HOLE_ID` - Unique drill hole identifier
- `DEPTH_FROM` - Sample start depth (meters)
- `DEPTH_TO` - Sample end depth (meters)
- `LITHOLOGY` - Rock type classification
- `ALTERATION` - Alteration type classification
- `COMPANY` - Exploration company name
- `STATE` - State/location code

---

## 🚀 Next Steps

### 1. Extract Data from Geodatabase

**Create file `extract_gdb_to_csv.py`:**

```python
import geopandas as gpd
import pandas as pd
import os

# Read the geodatabase
gdb_path = "data/raw/ga_drill_holes/MINERAL_Expl_Drillholes_Openfile_GDA2020_GDB/ESRI/GEODATABASE/MINERAL_Expl_Drillholes_Openfile.gdb"
gdf = gpd.read_file(gdb_path, layer="MINERAL_Expl_Drillholes_Openfile")

print(f"✓ Loaded {len(gdf)} drill hole records")
print(f"✓ Columns: {list(gdf.columns)}")

# Extract coordinates from geometry
if 'geometry' in gdf.columns:
    gdf['latitude'] = gdf.geometry.y
    gdf['longitude'] = gdf.geometry.x
    print(f"✓ Extracted coordinates from geometry")

# Map columns to pipeline schema (adjust as needed based on actual column names)
output_df = gdf.copy()

# Save to CSV
output_csv = "data/raw/ga_drill_holes/extracted_drillholes.csv"
output_df.to_csv(output_csv, index=False)
print(f"✓ Exported to {output_csv}")
```

### 2. Upload and Process

```bash
# Upload to GCS (automatic)
make run-ga-pipeline --file=extracted_drillholes.csv

# Or manual control
make upload-data
bq query --use_legacy_sql=false "SELECT COUNT(*) FROM raw_data.ga_drill_holes"
```

---

## 📈 Data Validation Checklist

After extraction, verify:

- [ ] CSV file has header row
- [ ] All required columns present
- [ ] Latitude/longitude values are valid (WGS84)
- [ ] No blank rows between header and data
- [ ] Coordinate reference system matches (GDA2020 ≈ WGS84)
- [ ] Sample depth values are numeric
- [ ] Lithium assay values are numeric or empty

---

## 🔗 Resources

- **Geoscience Australia Data:** https://www.ga.gov.au/data-products/data-services/data-download
- **ESRI Geodatabase Format:** https://support.esri.com/en/technical-article/000012446
- **GeoPandas Documentation:** https://geopandas.org/
- **GDAL/OGR Tools:** https://gdal.org/

---

## ⚠️ Troubleshooting

### Import Error: "fiona.errors.DriverError"
```
Solution: Make sure the directory path is correct and the .gdb is readable
```

### Slow Reading Performance
```
Solution: Large geodatabases can take 1-5 minutes to read
          Be patient or use GDAL command-line tools instead
```

### Coordinate System Issues
```
Check: print(gdf.crs) 
GDA2020 is compatible with WGS84 for our purposes
If needed: gdf = gdf.to_crs('EPSG:4326')  # Convert to WGS84
```

### Missing Lithium Values
```
Solution: Filter in pipeline using FilterLithiumAssaysFn
          Non-required assays are handled gracefully
```

---

## 📝 File Locations

| Item | Path |
|------|------|
| Geodatabase | `data/raw/ga_drill_holes/MINERAL_Expl_Drillholes_Openfile_GDA2020_GDB/` |
| Extract Script | `extract_gdb_to_csv.py` |
| Analysis Script | `analyze_esri.py` |
| Inspection Script | `inspect_gdb.py` |
| Output CSV | `data/raw/ga_drill_holes/extracted_drillholes.csv` |

---

**Generated:** 1 March 2026  
**Status:** Ready for extraction
