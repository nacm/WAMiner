# 🗺️ WA DMIRS Dynamic Datasets Integration Guide

## Overview

The Western Australia Department of Energy, Mines, Industry Regulation and Safety (DMIRS) provides **100+ dynamic datasets** in multiple formats via the DASC (Data and Software Centre). These datasets are **updated regularly** and available under Creative Commons CC4.0 license.

**Source:** https://dasc.dmirs.wa.gov.au

---

## 📊 Datasets Mapped to Your Project Phases

### ✅ PHASE 1 - Already Using

#### Mineral Exploration Drillholes (Open File) ✓
You've already extracted this! It's the core drill hole dataset.

| Format | File ID | URL |
|--------|---------|-----|
| **ESRI File Geodatabase** | 1969 | https://dasc.dmirs.wa.gov.au/download/file/1969 |
| ESRI Shape File | 1970 | https://dasc.dmirs.wa.gov.au/download/file/1970 |
| MapInfo TAB | 1971 | https://dasc.dmirs.wa.gov.au/download/file/1971 |

**Your Status:** ✅ 1,610,620 records extracted

---

### 🔄 PHASE 2 - Feature Engineering (RECOMMENDED)

These datasets should be integrated in Week 2 for feature engineering:

#### 1. **GSWA Geochemistry** 🔬
Surface sample geochemistry data from Geoscience WA surveys.

| Format | File ID |
|--------|---------|
| ESRI File Geodatabase | 1925 |
| ESRI Shape File | 1926 |
| MapInfo TAB | 1927 |

**Use Case:** Lithium and critical mineral geochemical signatures  
**Integration:** Spatial join with drill holes, add geochemical feature columns

---

#### 2. **WAROX Data** (Lithology, Samples, Structures) 📍
Western Australian Rock and Ore eXchange - detailed logging data

| Data Type | CSV | GDB | Shape File |
|-----------|-----|-----|-----------|
| **Lithology** | 4684 | 4686 | 4685 |
| **Samples** | 4678 | 4680 | 4679 |
| **Structures** | 4012 | 4677 | 4013 |
| **Notes** | 4681 | 4683 | 4682 |

**Use Case:** Rock types, structural features, sample descriptions  
**Integration:** Join with drill holes by HOLE_ID for detailing

---

#### 3. **MAGIX Geophysics** 🧲
Magnetic and gravity survey data from WA exploration.

**Survey Points (detailed measurements):**
- File IDs: 3780 (GDB), 3778 (Shape), 3779 (KMZ), 3777 (TAB)

**Survey Lines (survey transects):**
- File IDs: 3784 (GDB), 3782 (Shape), 3783 (KMZ), 3781 (TAB)

**Survey Polygons (coverage areas):**
- File IDs: 3788 (GDB), 3786 (Shape), 3787 (KMZ), 3785 (TAB)

**Use Case:** Magnetic anomalies, gravity signatures for prospectivity  
**Integration:** Grid-based spatial join with drill locations

---

#### 4. **1:500,000 Tectonic Units** 🏔️
Structural geology and fault systems.

| Format | File ID |
|--------|---------|
| ESRI File Geodatabase | 3485 |
| ESRI Shape File | 3487 |
| MapInfo TAB | 3488 |

**Use Case:** Distance-to-fault calculations, tectonic block features  
**Integration:** Buffer analysis, proximity metrics

---

#### 5. **1:500,000 Interpreted Bedrock Geology** 🪨
Lithological units and rock types.

| Format | File ID |
|--------|---------|
| ESRI File Geodatabase | 3472 |
| ESRI Shape File | 3474 |
| MapInfo TAB | 3475 |

**Use Case:** Lithology classes as categorical features  
**Integration:** Point-in-polygon join with drill holes

---

### 🎯 PHASE 3 - Prospectivity Targets (HIGH PRIORITY)

#### **MINEDEX - Lithium Resource Estimates** 💎
Official WA lithium project data - YOUR PRIMARY TARGET!

| Format | File ID |
|--------|---------|
| CSV | 4720 |
| ESRI File Geodatabase | 4721 |
| ESRI Shape File | 4722 |
| MapInfo TAB | 4723 |

**Use Case:** Known lithium deposits as training labels  
**Integration:** Used to validate prospectivity model predictions

---

#### **Major Resource Projects Map** 🏢
Active and planned resource projects in WA.

| Format | File ID |
|--------|---------|
| CSV | 3986 |
| ESRI File Geodatabase | 3985 |
| ESRI Shape File | 3983 |
| KML | 3987 |
| MapInfo TAB | 3984 |

**Use Case:** Current exploration activity, company investment  
**Integration:** Mask/overlay for validation region

---

#### **Operating Mines Map** ⛏️
Current operating mines (success cases).

| Format | File ID |
|--------|---------|
| CSV | 3992 |
| ESRI File Geodatabase | 3991 |
| ESRI Shape File | 3989 |
| KML | 3993 |
| MapInfo TAB | 3990 |

**Use Case:** Known deposit locations for model validation

---

#### **Mineral Systems Atlas - Rare Element Pegmatite System** ⭐
Specifically designed for rare element (including lithium) targeting!

| Format | File ID |
|--------|---------|
| ESRI File Geodatabase | 3657 |
| ESRI Shape File | 3658 |
| MapInfo TAB | 3659 |

**Use Case:** Pegmatite systems (major lithium hosts)  
**Integration:** High-confidence exploration zones

---

### 📈 PHASE 4+ - Advanced Analysis

#### **GSWA Geochronology** 🕐
Age dating and isotope geology data.

| Format | File ID |
|--------|---------|
| ESRI File Geodatabase | 1928 |
| ESRI Shape File | 1930 |
| KML | 1929 |
| MapInfo TAB | 1931 |

**Use Case:** Geochronological markers for mineral system timing  
**Integration:** Temporal features for sequence analysis

---

#### **Mineral Systems Atlas - Other Systems**
- Iron formation system (3657-3658)
- Komatiite nickel (1987-1988)
- Vanadium system (3663-3665)
- Manganese system (4344-4347)

---

#### **Tenements Data** 📋
Current and historical mining/exploration tenements.

**Current (Live and Pending) - MOST IMPORTANT:**
| Format | File ID |
|--------|---------|
| CSV | 2053 |
| ESRI File Geodatabase | 2054 |
| ESRI Shape File | 2056 |
| KML | 2055 |
| MapInfo TAB | 2057 |
| XLS Spreadsheet | 2058 |

**Use Case:** Tenement ownership, exclusion zones, claim boundaries  
**Integration:** Combine drill holes with current/dead tenements

---

#### **MINEDEX - Operating Mines by Commodity**
Specific commodity breakdowns:

**Lithium (YOUR FOCUS):**
- CSV: 4720, GDB: 4721, Shape: 4722, TAB: 4723

**Gold** (training data diversity):
- CSV: 3961, GDB: 3960, Shape: 3958, TAB: 3959

**Nickel, Copper, Silver, Alumina:** Also available

---

### 🔮 PHASE 5+ - Advanced Modeling

#### **Abandoned Mine Features** 🏚️
Historical mining activity.

| Format | File ID |
|--------|---------|
| CSV | 4011 |
| ESRI File Geodatabase | 4850 |
| ESRI Shape File | 4851 |
| MapInfo TAB | 4852 |

**Use Case:** Historical mining success indicator

---

#### **Geological Map Series** 🗺️
Multiple scales available:

| Scale | Format | GDB ID | Shape ID | TAB ID |
|-------|--------|--------|----------|--------|
| 1:2.5M | GDB | 3468 | 3470 | 3471 |
| 1:500K | GDB | 3472 | 3474 | 3475 |
| 1:100K | GDB | 1932 | 1933 | 1934 |
| 1:10M (Tectonic) | GDB | 3462 | 3464 | 3465 |

---

## 📥 How to Download

### Option 1: Manual Download
Visit: https://dasc.dmirs.wa.gov.au/download/file/[FILE_ID]

Example for Lithium MINEDEX (GDB):
```
https://dasc.dmirs.wa.gov.au/download/file/4721
```

### Option 2: Automated Script (Coming Soon)
I'll create a download script to fetch all recommended datasets.

### Option 3: Direct GCS Upload
For large files, upload directly to GCS:
```bash
gsutil cp downloaded_file.gdb gs://YOUR_BUCKET/raw/wa_dmirs/
```

---

## 🔗 Integration with Your Pipeline

### Data Flow

```
WA DMIRS DASC
    ↓
┌─────────────────────────────────────┐
│ 1. LOCAL STORAGE (data/raw/)        │
│    ├─ ga_drill_holes/               │
│    ├─ wa_geochemistry/              │
│    ├─ wa_warox/                     │
│    ├─ wa_geophysics/                │
│    ├─ wa_geology/                   │
│    └─ wa_tenements/                 │
└─────────────────────────────────────┘
    ↓ make upload-data
┌─────────────────────────────────────┐
│ 2. GCS BUCKETS                      │
│    gs://bucket/raw/wa_dmirs/        │
└─────────────────────────────────────┘
    ↓ Dataflow ETL
┌─────────────────────────────────────┐
│ 3. BIGQUERY TABLES                  │
│    ├─ raw_data.ga_drill_holes       │
│    ├─ raw_data.wa_geochemistry      │
│    ├─ raw_data.wa_warox_samples     │
│    └─ ...                           │
└─────────────────────────────────────┘
    ↓ Feature Engineering
┌─────────────────────────────────────┐
│ 4. FEATURE STORE                    │
│    feature_store.lithium_features   │
│    (joined & enriched)              │
└─────────────────────────────────────┘
```

---

## 🎯 Recommended Download Priority

### ⭐ PHASE 2 (Essential for Feature Engineering)

1. **GSWA Geochemistry** (1925) - Geochemical signatures
2. **WAROX Samples** (4680) - Detailed sample logging
3. **WAROX Lithology** (4686) - Rock type classification
4. **MAGIX Geophysics - Points** (3780) - Magnetic/gravity anomalies
5. **Tectonic Units** (3485) - Structural features
6. **Bedrock Geology** (3472) - Lithological units

### ⭐⭐ PHASE 3 (High Priority)

7. **MINEDEX Lithium** (4721) - Known deposits (validation)
8. **Rare Element Pegmatite System** (3657) - Pegmatite targeting
9. **Mineral Systems Atlas** (3657-3659) - Systems modeling
10. **Tenements - Current** (2054) - Claim boundaries

### ⭐⭐⭐ PHASE 4+ (Advanced)

11. **GSWA Geochronology** (1928) - Age dating
12. **MINEDEX Operating Mines** (3991) - Success cases
13. **Geological Map Series** - Various scales
14. **MAGIX Survey Lines/Polygons** - Survey coverage

---

## 📋 Data Organization Proposal

Update your `data/` directory structure:

```
data/raw/
├── ga_drill_holes/               ✓ (done)
│   └── extracted_drillholes.csv
│
├── wa_dmirs/                     ← Add this
│   ├── 01_geochemistry/
│   │   └── GSWA_Geochemistry_GDA2020.gdb
│   ├── 02_warox/
│   │   ├── WAROX_Lithology_GDA2020.gdb
│   │   ├── WAROX_Samples_GDA2020.gdb
│   │   └── WAROX_Structures_GDA2020.gdb
│   ├── 03_geophysics/
│   │   ├── MAGIX_Survey_Points_GDA2020.gdb
│   │   ├── MAGIX_Survey_Lines_GDA2020.gdb
│   │   └── MAGIX_Survey_Polygons_GDA2020.gdb
│   ├── 04_geology/
│   │   ├── Bedrock_Geology_100K_GDA2020.gdb
│   │   ├── Tectonic_Units_500K_GDA2020.gdb
│   │   └── Lithology_Map_GDA2020.gdb
│   ├── 05_minedex/
│   │   ├── MINEDEX_Lithium_GDA2020.gdb
│   │   ├── MINEDEX_Major_Projects_GDA2020.gdb
│   │   └── MINEDEX_Operating_Mines_GDA2020.gdb
│   └── 06_tenements/
│       └── Tenements_Current_GDA2020.gdb
```

---

## 🔧 Next Steps

### Week 2 Phase 2 Tasks

1. **Create download script** to automate DMIRS dataset retrieval
2. **Extract GSWA Geochemistry** (similar to drill holes)
3. **Extract WAROX Samples** for lithology/structure data
4. **Create spatial join pipeline** for drill holes + geochemistry
5. **Add feature engineering** (distance to fault, geochemical signature)
6. **Validate with MINEDEX** known deposits

### Commands to Add to Makefile

```bash
# Download specific dataset
make download-dmirs --dataset=geochemistry --file=1925

# Extract and convert DMIRS datasets
make process-dmirs-data

# Run feature engineering pipeline
make engineer-features
```

---

## 📚 Resources

**DMIRS Data Centre:** https://dasc.dmirs.wa.gov.au

**License:** Creative Commons 4.0 International (CC BY 4.0)  
Details included in downloaded ZIP files

**Update Frequency:** Regular (specified in DASC metadata)

**Coordinate System:** All datasets in GDA2020 (WGS84 compatible)

---

## ✅ Your Current Status

| Dataset | Status | Records | File Size |
|---------|--------|---------|-----------|
| Mineral Expl. Drillholes (GA) | ✅ Ready | 1.6M | 407 MB |
| GSWA Geochemistry | 📥 To Download | ~50K | TBD |
| WAROX Samples | 📥 To Download | ~100K | TBD |
| MAGIX Geophysics | 📥 To Download | Survey Data | TBD |
| MINEDEX Lithium | 📥 To Download | Known Deposits | TBD |
| Tenements | 📥 To Download | Polygons | TBD |

---

## 🎯 Phase 2 Feature Engineering Plan

```python
# Pseudocode for Phase 2
features = {
    # From drill holes (already have)
    'latitude': float,
    'longitude': float,
    'hole_id': str,
    'operator': str,
    'max_depth': float,
    
    # Add from GSWA Geochemistry
    'li_ppm': float,          ← KEY!
    'be_ppm': float,
    'ta_ppm': float,
    'nb_ppm': float,
    'geochemistry_anomaly': float,
    
    # Add from WAROX Samples
    'lithology_code': str,
    'structure_type': str,
    'weathering_grade': str,
    
    # Add from MAGIX Geophysics
    'magnetic_nanoTesla': float,
    'gravity_mGal': float,
    'magnetic_anomaly': float,
    
    # Add from Geology
    'bedrock_lithology': str,
    'tectonic_unit': str,
    'distance_to_fault_km': float,
    
    # Add from Tenements
    'tenement_id': str,
    'current_tenement': bool,
}
```

---

**Next Action:** Ready to download DMIRS datasets?  
Run: `python3 download_dmirs_datasets.py` (script coming Week 2)

---

**Document Created:** 1 March 2026  
**Status:** Ready for Phase 2 Implementation  
**Last Updated:** WA DMIRS Dataset Index - January 2024
