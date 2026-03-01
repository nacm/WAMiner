#!/usr/bin/env python3
"""
Extract drill hole data from ESRI Geodatabase to CSV
Compatible with pipeline ingestion
"""

import os
import sys
import argparse

def main():
    parser = argparse.ArgumentParser(
        description='Extract drill hole data from ESRI geodatabase to CSV'
    )
    parser.add_argument(
        '--layer', 
        default='MINERAL_Expl_Drillholes_Openfile',
        help='Layer name in geodatabase (default: MINERAL_Expl_Drillholes_Openfile)'
    )
    parser.add_argument(
        '--output',
        default='data/raw/ga_drill_holes/extracted_drillholes.csv',
        help='Output CSV path (default: data/raw/ga_drill_holes/extracted_drillholes.csv)'
    )
    parser.add_argument(
        '--limit',
        type=int,
        help='Limit to N records for testing (optional)'
    )
    
    args = parser.parse_args()
    
    # Import geospatial libraries
    try:
        import geopandas as gpd
        import pandas as pd
    except ImportError as e:
        print("❌ Missing required packages")
        print(f"   Error: {e}")
        print()
        print("   Install with:")
        print("   pip3 install geopandas fiona shapely")
        sys.exit(1)
    
    # Define paths
    gdb_path = "data/raw/ga_drill_holes/MINERAL_Expl_Drillholes_Openfile_GDA2020_GDB/ESRI/GEODATABASE/MINERAL_Expl_Drillholes_Openfile.gdb"
    
    if not os.path.exists(gdb_path):
        print(f"❌ Geodatabase not found: {gdb_path}")
        sys.exit(1)
    
    print("🔄 ESRI Geodatabase to CSV Extraction")
    print("=" * 70)
    print(f"📍 Source: {gdb_path}")
    print(f"📍 Layer:  {args.layer}")
    print(f"📊 Output: {args.output}")
    print()
    
    try:
        print("📖 Reading geodatabase...")
        gdf = gpd.read_file(gdb_path, layer=args.layer)
        
        print(f"✓ Loaded {len(gdf)} records")
        print(f"✓ Columns: {len(gdf.columns)}")
        print()
        
        # Limit records if requested
        if args.limit:
            gdf = gdf.head(args.limit)
            print(f"ℹ️  Limited to {args.limit} records for testing")
        
        # Extract coordinates from geometry
        if 'geometry' in gdf.columns and not gdf.geometry.empty:
            print("🗺️  Extracting coordinates from geometry...")
            gdf['latitude'] = gdf.geometry.y
            gdf['longitude'] = gdf.geometry.x
            print(f"✓ Extracted {gdf['latitude'].notna().sum()} valid coordinates")
        
        # Create output directory if needed
        output_dir = os.path.dirname(args.output)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir, exist_ok=True)
        
        # Save to CSV
        print()
        print("💾 Saving to CSV...")
        gdf.to_csv(args.output, index=False)
        
        # Get file info
        file_size = os.path.getsize(args.output)
        file_size_mb = file_size / (1024 * 1024)
        
        print(f"✓ Exported to {args.output}")
        print(f"✓ File size: {file_size_mb:.2f} MB ({file_size:,} bytes)")
        print()
        
        # Show summary
        print("=" * 70)
        print("📋 Data Summary:")
        print("-" * 70)
        print(f"  Records:     {len(gdf)}")
        print(f"  Columns:     {len(gdf.columns)}")
        if 'latitude' in gdf.columns and 'longitude' in gdf.columns:
            valid_coords = (gdf['latitude'].notna() & gdf['longitude'].notna()).sum()
            print(f"  Coordinates: {valid_coords} valid pairs")
        
        print()
        print("🚀 Next Steps:")
        print("-" * 70)
        print("1. Run the pipeline with your extracted data:")
        print(f"   make run-ga-pipeline --file={os.path.basename(args.output)}")
        print()
        print("2. Or manually upload and process:")
        print(f"   gsutil cp {args.output} gs://YOUR_BUCKET/raw/ga_drill_holes/")
        print()
        print("3. Verify in BigQuery:")
        print("   bq query --use_legacy_sql=false 'SELECT COUNT(*) FROM raw_data.ga_drill_holes'")
        print()
        
        return 0
        
    except Exception as e:
        print(f"❌ Error during extraction: {e}")
        print()
        print("Debugging tips:")
        print("  1. Check geodatabase exists: ls -la data/raw/ga_drill_holes/")
        print("  2. Verify layer name: use inspect_gdb.py")
        print("  3. Check Python environment: python3 -c 'import geopandas; print(geopandas.__version__)'")
        print()
        
        # More detailed error info
        import traceback
        print("Full error traceback:")
        print("-" * 70)
        traceback.print_exc()
        
        return 1

if __name__ == '__main__':
    sys.exit(main())
