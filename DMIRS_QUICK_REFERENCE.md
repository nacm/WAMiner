# 📋 WA DMIRS Quick Reference Guide

## 🔍 Your Data Sources at a Glance

### What You Have ✅
```
Mineral Exploration Drillholes (Geoscience Australia)
├─ Records:    1,610,620 drill locations
├─ File Size:  407 MB
├─ Format:     CSV (extracted from ESRI GDB)
├─ Status:     Ready for pipeline ✓
└─ Location:   data/raw/ga_drill_holes/extracted_drillholes.csv
```

### What's Available 📥
The WA Department of Energy, Mines, Industry Regulation and Safety provides **100+ datasets** that you can integrate for richer feature engineering.

---

## 📊 Critical Datasets for Your Project

### PHASE 2 - MUST HAVE ⭐⭐⭐

| # | Dataset | File ID | Use | Size* |
|---|---------|---------|-----|-------|
| 1 | **GSWA Geochemistry** | 1925 | Lithium/REE signatures | ~50 MB |
| 2 | **WAROX Samples** | 4680 | Sample descriptions | ~100 MB |
| 3 | **WAROX Lithology** | 4686 | Rock types | ~50 MB |
| 4 | **MAGIX Survey Points** | 3780 | Magnetic anomalies | ~100 MB |
| 5 | **Tectonic Units 500K** | 3485 | Fault systems | ~50 MB |
| 6 | **Bedrock Geology 100K** | 1932 | Lithology units | ~80 MB |

**Quick Download:**
```bash
python3 download_dmirs_datasets.py --phase=2
```

**Estimated Time:** 15-30 minutes (depending on internet)

---

### PHASE 3 - HIGH PRIORITY ⭐⭐

| # | Dataset | File ID | Use | Critical? |
|---|---------|---------|-----|-----------|
| 7 | **MINEDEX Lithium** | 4721 | Known deposits | YES ✓ |
| 8 | **Rare Element Pegmatites** | 3657 | Pegmatite systems | YES ✓ |
| 9 | **Tenements - Current** | 2054 | Claim boundaries | YES ✓ |
| 10 | **Major Projects** | 3985 | Active exploration | YES ✓ |

**Quick Download:**
```bash
python3 download_dmirs_datasets.py --phase=3
```

---

### PHASE 4+ - OPTIONAL 🔮

| Dataset | File ID | Advanced Use |
|---------|---------|--------------|
| GSWA Geochronology | 1928 | Age dating correlations |
| Operating Mines | 3991 | Success validation |
| Geological Maps (various) | 3462-3475 | Multi-scale analysis |

---

## 🚀 Quick Start Commands

### See What's Available
```bash
# List ALL datasets
python3 download_dmirs_datasets.py --list

# List Phase 2 only
python3 download_dmirs_datasets.py --list-phase=2

# Show Phase 2 recommendations
python3 download_dmirs_datasets.py --recommended
```

### Download
```bash
# Download PHASE 2 datasets (recommended)
python3 download_dmirs_datasets.py --phase=2

# Download PHASE 3 datasets
python3 download_dmirs_datasets.py --phase=3

# Download single dataset
python3 download_dmirs_datasets.py --dataset=gswa_geochemistry_gdb

# Custom output location
python3 download_dmirs_datasets.py --phase=2 --output=/path/to/dir
```

---

## 📁 Where Data Gets Stored

After downloading, your directory structure will be:

```
data/raw/
├── ga_drill_holes/                  ✓ Done
│   ├── extracted_drillholes.csv
│   └── MINERAL_Expl_Drillholes.../
│
└── wa_dmirs/
    ├── geochemistry/                ← Phase 2
    │   └── GSWA_Geochemistry_*.gdb
    ├── warox/
    │   ├── WAROX_Lithology_*.gdb
    │   ├── WAROX_Samples_*.gdb
    │   └── WAROX_Structures_*.gdb
    ├── geophysics/
    │   └── MAGIX_Survey_Points_*.gdb
    ├── geology/
    │   ├── Bedrock_Geology_100K_*.gdb
    │   └── Tectonic_Units_500K_*.gdb
    ├── minedex/                     ← Phase 3
    │   ├── MINEDEX_Lithium_*.gdb
    │   ├── MINEDEX_Major_Projects_*.gdb
    │   └── MINEDEX_Operating_Mines_*.gdb
    ├── mineral_systems/
    │   └── Rare_Element_Pegmatite_*.gdb
    └── tenements/
        └── Tenements_Current_*.gdb
```

---

## 🔗 Download URLs (Manual)

If automated download fails, manually download ZIPs from:

**PHASE 2 Key Datasets:**
```
GSWA Geochemistry:      https://dasc.dmirs.wa.gov.au/download/file/1925
WAROX Samples:          https://dasc.dmirs.wa.gov.au/download/file/4680
WAROX Lithology:        https://dasc.dmirs.wa.gov.au/download/file/4686
WAROX Structures:       https://dasc.dmirs.wa.gov.au/download/file/4677
MAGIX Survey Points:    https://dasc.dmirs.wa.gov.au/download/file/3780
Tectonic Units 500K:    https://dasc.dmirs.wa.gov.au/download/file/3485
Bedrock Geology 100K:   https://dasc.dmirs.wa.gov.au/download/file/1932
```

**PHASE 3 Key Datasets:**
```
MINEDEX Lithium:        https://dasc.dmirs.wa.gov.au/download/file/4721
Rare Element Pegmatites: https://dasc.dmirs.wa.gov.au/download/file/3657
Tenements - Current:    https://dasc.dmirs.wa.gov.au/download/file/2054
Major Projects:         https://dasc.dmirs.wa.gov.au/download/file/3985
```

---

## 🎯 How They Integrate Into Your Pipeline

### PHASE 2: Feature Engineering

```
Drill Holes (1.6M records)
       ↓
  + GSWA Geochemistry (spatial join)
  + WAROX Samples (lithology, structure)
  + MAGIX Geophysics (magnetic anomalies)
  + Geology Maps (lithology, tectonic context)
       ↓
  = ENRICHED FEATURE SET
       ↓
  Feature Store (BigQuery)
  ├─ Drill coordinates
  ├─ Lithium anomalies
  ├─ Geochemical signatures
  ├─ Rock types
  ├─ Structural features
  ├─ Magnetic signatures
  ├─ Distance to faults
  └─ Tectonic unit classification
```

### PHASE 3: Prospectivity Mapping

```
Feature Store
       ↓
  + MINEDEX Lithium (validation labels)
  + Rare Element Pegmatites (target systems)
  + Tenements (exclusion zones)
  + Major Projects (active areas)
       ↓
  = ML TRAINING DATASET
       ↓
  Prospectivity Heatmap / Model
```

---

## 📊 Data Format Compatibility

All DMIRS datasets use:
- **Coordinate System:** GDA2020 (compatible with WGS84)
- **Format:** ESRI File Geodatabase (.gdb) + alternatives
- **License:** Creative Commons 4.0 (CC-BY-4.0)
- **Update Frequency:** Regular (monthly/quarterly)

**Convert to GeoParquet** (for ML workflow):
```bash
python3 convert_gdb_to_geoparquet.py --input data/raw/wa_dmirs/geochemistry/GSWA_Geochemistry.gdb
```

---

## ⚠️ Important Notes

1. **File Sizes:** GDB files are large (100-500 MB each when compressed). Uncompressed may be 1-5 GB+
   
2. **Extraction Required:** DMIRS provides GDB/Shape files. Extract to CSV like we did for drill holes

3. **Coordinate System:** All in GDA2020. Auto-converts to WGS84 during pipeline

4. **License:** All datasets are CC-BY-4.0 (must cite DMIRS in publications)

5. **Update Schedule:** Check DASC for latest versions

---

## 🌟 Five Most Important Datasets

### Ranked by Impact

1. **MINEDEX Lithium** (4721) - Your validation target
2. **GSWA Geochemistry** (1925) - Core geochemical features
3. **WAROX Samples** (4680) - Detailed logging
4. **MAGIX Survey Points** (3780) - Magnetic anomalies
5. **Tenements Current** (2054) - Claim boundaries

**Combined Time to Download:** ~60 minutes  
**Combined Uncompressed Size:** ~3-5 GB  
**Pipeline Processing Time:** ~30-60 minutes

---

## 📚 Next Steps

### Week 2 Plan

- [ ] Download Phase 2 datasets (recommended)
- [ ] Extract GDB files to CSV format
- [ ] Create spatial join pipeline (drill holes + geochemistry)
- [ ] Engineer features (distance calculations, anomaly scores)
- [ ] Add to BigQuery feature store
- [ ] Validate with Phase 3 datasets

### Commands for Week 2

```bash
# Download all Phase 2 data
python3 download_dmirs_datasets.py --phase=2

# Run complete ML pipeline
make ml-pipeline

# Or run individual stages:
make ml-convert-gdb      # Stage 1: GDB → GeoParquet
make ml-create-rasters   # Stage 2: Vector → Raster stacks
make ml-extract-features # Stage 3: Raster → Feature tensors
make ml-train           # Stage 4: Train ML model

# See ML_WORKFLOW_GUIDE.md for detailed instructions
```

---

## ✅ Checklist for Phase 2

- [ ] Download PHASE 2 datasets: `python3 download_dmirs_datasets.py --phase=2`
- [ ] Extract GDB files to CSV format (parallel processing)
- [ ] Upload CSVs to GCS: `make upload-data`
- [ ] Create Dataflow pipeline for spatial joins
- [ ] Publish enriched drill hole data to BigQuery
- [ ] Validate feature counts and null handling
- [ ] Document features in DATA_SCHEMA.md

---

## 🔗 Resources

**Official DMIRS Portal:**  
https://dasc.dmirs.wa.gov.au

**WA Department of Energy, Mines:**  
https://www.dmirs.wa.gov.au

**Dataset Index (Updated):**  
Dynamic datasets in GDA2020 – January 2024

**License Info:**  
Creative Commons Attribution 4.0 International (CC BY 4.0)

---

**Last Updated:** 1 March 2026  
**Script Version:** download_dmirs_datasets.py v1.0  
**Data Currency:** January 2024
