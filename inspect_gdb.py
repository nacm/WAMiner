#!/usr/bin/env python3
"""
Extract data from ESRI Geodatabase and convert to CSV
for pipeline ingestion
"""

import os
import sys
import json

def try_import(module, pip_package=None):
    """Try to import a module, suggest install if missing"""
    try:
        return __import__(module)
    except ImportError:
        pip_pkg = pip_package or module
        print(f"❌ Missing required package: {module}")
        print(f"   Install with: pip install {pip_pkg}")
        sys.exit(1)

# Import required packages
geopandas = try_import('geopandas', 'geopandas')
fiona = try_import('fiona')
pandas = try_import('pandas')

print("🔄 ESRI Geodatabase to CSV Extraction Tool")
print("=" * 70)

gdb_path = "data/raw/ga_drill_holes/MINERAL_Expl_Drillholes_Openfile_GDA2020_GDB/ESRI/GEODATABASE/MINERAL_Expl_Drillholes_Openfile.gdb"

if not os.path.exists(gdb_path):
    print(f"❌ Geodatabase not found: {gdb_path}")
    sys.exit(1)

print(f"📍 Reading from: {gdb_path}")
print()

# List available layers
print("📋 Available layers in geodatabase:")
print("-" * 70)

try:
    layers = fiona.listlayers(gdb_path)
    for i, layer in enumerate(layers, 1):
        print(f"  {i}. {layer}")
    
    print()
    print(f"Total layers: {len(layers)}")
    print()
    
    # Try to identify the drill holes layer
    drillhole_layers = [l for l in layers if 'drill' in l.lower() or 'borehole' in l.lower() or 'hole' in l.lower()]
    
    if drillhole_layers:
        print(f"✓ Detected drill hole layer(s): {', '.join(drillhole_layers)}")
        target_layer = drillhole_layers[0]
    else:
        print(f"ℹ️  No obvious drill hole layer detected. First layer: {layers[0]}")
        target_layer = layers[0]
    
    print()
    print(f"🔍 Inspecting layer: {target_layer}")
    print("-" * 70)
    
    # Read the layer
    gdf = geopandas.read_file(gdb_path, layer=target_layer)
    
    print(f"✓ Loaded {len(gdf)} features")
    print()
    print("📊 Column Information:")
    print(f"  Total columns: {len(gdf.columns)}")
    print()
    print("  Columns:")
    for col in gdf.columns:
        dtype = str(gdf[col].dtype)
        non_null = gdf[col].notna().sum()
        print(f"    • {col:30} ({dtype:15}) - {non_null}/{len(gdf)} non-null")
    
    print()
    print("📈 Data Preview (first 3 rows):")
    print("-" * 70)
    
    # Select relevant columns for display
    display_cols = [c for c in gdf.columns if c != 'geometry'][:5]
    print(gdf[display_cols].head(3).to_string())
    
    print()
    print("=" * 70)
    print("💡 Data Quality Report:")
    print("-" * 70)
    print(f"  • Coordinate Reference System: {gdf.crs}")
    print(f"  • Has geometry: {'geometry' in gdf.columns}")
    if 'geometry' in gdf.columns:
        geom_types = gdf.geometry.type.unique()
        print(f"  • Geometry types: {', '.join(geom_types)}")
    
    # Check for required columns (coordinate-like names)
    coord_cols = [c for c in gdf.columns if any(x in c.lower() for x in ['lat', 'lon', 'x', 'y', 'east', 'north'])]
    print(f"  • Coordinate/geometry columns: {', '.join(coord_cols) if coord_cols else 'None found'}")
    
    print()
    print("✅ ESRI Geodatabase Successfully Analyzed!")
    print()
    print("📝 To convert to CSV for pipeline:")
    print("  1. Run: python extract_gdb_to_csv.py --layer='{}' --output=extracted.csv".format(target_layer))
    print("  2. Then: make run-ga-pipeline --file=extracted.csv")
    
except Exception as e:
    print(f"❌ Error reading geodatabase: {e}")
    print()
    print("Troubleshooting steps:")
    print("  1. Ensure GDAL is installed: pip install gdal")
    print("  2. Check file exists: ls -lah data/raw/ga_drill_holes/")
    print("  3. Try installing with conda: conda install -c conda-forge geopandas gdal")
    sys.exit(1)
