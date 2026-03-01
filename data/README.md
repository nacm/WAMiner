# Data Directory

This directory contains local raw data files that will be uploaded to Google Cloud Storage for processing.

## Directory Structure

```
data/
└── raw/
    ├── ga_drill_holes/       # Geoscience Australia drill hole data
    ├── gswa_faults/          # GSWA geological fault lines
    ├── landgate_tenements/   # WA tenement boundaries  
    ├── geophysical/          # Magnetic & gravity survey data
    └── sentinel2/            # Satellite imagery indices
```

## Workflow

### 1. Add Your CSV Files

Place your WA resources sector CSV files in the appropriate subdirectory:

```bash
# Example: Add drill hole data
cp ~/Downloads/wa_drill_holes.csv data/raw/ga_drill_holes/
```

### 2. Verify Local Files

```bash
make list-local-data
```

### 3. Upload to GCS (Manual)

Upload all data files at once:

```bash
make upload-data
```

Or upload specific file types:

```bash
gsutil cp data/raw/ga_drill_holes/*.csv gs://YOUR_BUCKET/raw/ga_drill_holes/
```

### 4. Run Pipeline (Upload + Process)

The pipeline now automatically uploads and processes your local file:

```bash
make run-ga-pipeline --file=wa_drill_holes.csv
```

This will:
1. Upload `data/raw/ga_drill_holes/wa_drill_holes.csv` to GCS
2. Run the Dataflow pipeline to process it into BigQuery

### 5. Verify Upload

```bash
make list-gcs-data
```

## Expected CSV Format

### GA Drill Holes (`ga_drill_holes/`)

Required columns:
- `hole_id` - Unique drill hole identifier
- `latitude` - WGS84 latitude coordinate
- `longitude` - WGS84 longitude coordinate
- `depth_from` - Sample start depth (meters)
- `depth_to` - Sample end depth (meters)
- `Li_ppm` - Lithium concentration in ppm
- `Li2O_percent` - Lithium oxide percentage
- `lithology` - Rock type
- `alteration` - Alteration type
- `company` - Exploration company name
- `state` - State code (e.g., "WA")

Example:
```csv
hole_id,latitude,longitude,depth_from,depth_to,Li_ppm,Li2O_percent,lithology,alteration,company,state
DH001,-31.9505,115.8605,0.0,1.5,1200,0.26,pegmatite,feldspar,MinCo,WA
DH001,-31.9505,115.8605,1.5,3.0,8500,1.84,spodumene pegmatite,greisen,MinCo,WA
```

## Data Sources

### Recommended Sources for WA Resources Sector Data:

1. **Geoscience Australia - Drill Holes**
   - URL: https://www.ga.gov.au/scientific-topics/minerals-energy-geoscience/mineral-occurrences
   - Format: CSV
   - License: CC BY 4.0

2. **DEMIRS (WA Dept of Mines)**
   - URL: https://www.dmp.wa.gov.au/Geoscience/Geoinformation-1429.aspx
   - Format: GeoJSON API / CSV
   - License: Free (with attribution)

3. **GSWA Geological Maps**
   - URL: https://www.dmp.wa.gov.au/Geology/Online-maps-1422.aspx
   - Format: WMS/WFS
   - License: Free

4. **Landgate WA - Tenements**
   - URL: https://www.landgate.wa.gov.au/web/guest/maps-and-data
   - Format: WFS API & CSV
   - License: Free (registration required)

## Notes

- **Data files are NOT committed to Git** - See [../.gitignore](../.gitignore)
- Maximum file size for local storage: Limited only by your disk
- GCS upload supports files up to 5TB per file
- For large datasets (>1GB), consider using `gsutil -m` for parallel uploads
- All timestamps are in UTC

## Troubleshooting

### Error: File not found
```bash
# Check if file exists
ls -lh data/raw/ga_drill_holes/

# Ensure file is in correct directory
mv ~/Downloads/myfile.csv data/raw/ga_drill_holes/
```

### Error: GCS bucket not found
```bash
# Verify GCP setup
make gcp-verify

# Check bucket exists
gsutil ls gs://YOUR_PROJECT_ID-minerals-ai-data/
```

### Error: Permission denied uploading to GCS
```bash
# Re-authenticate
gcloud auth login

# Check service account permissions
gcloud projects get-iam-policy YOUR_PROJECT_ID
```
