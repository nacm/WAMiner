#!/usr/bin/env python3
"""
Convert ESRI Geodatabase (.gdb) files to GeoParquet format.

GeoParquet is a columnar storage format optimized for geospatial data,
providing better compression and query performance than CSV/GeoJSON.

Usage:
    python convert_gdb_to_geoparquet.py --base-dir data/raw/wa_dmirs
    python convert_gdb_to_geoparquet.py --gdb-path data/raw/wa_dmirs/geology/bedrock_geology_100k_gdb.gdb
"""

import argparse
import sys
from pathlib import Path
import geopandas as gpd
import fiona


def convert_gdb_to_geoparquet(gdb_path: Path, output_dir: Path = None) -> list:
    """
    Convert all layers in a GDB to GeoParquet files.
    
    Args:
        gdb_path: Path to .gdb directory
        output_dir: Output directory for .parquet files (default: same as GDB)
        
    Returns:
        List of created parquet file paths
    """
    if not gdb_path.exists():
        print(f"ERROR: GDB not found: {gdb_path}")
        return []
    
    if output_dir is None:
        output_dir = gdb_path.parent
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    output_files = []
    
    try:
        layers = fiona.listlayers(str(gdb_path))
        print(f"\n{'='*80}")
        print(f"Processing: {gdb_path.name}")
        print(f"Found {len(layers)} layers")
        print(f"{'='*80}\n")
        
        for layer_name in layers:
            try:
                print(f"Converting layer: {layer_name}")
                gdf = gpd.read_file(str(gdb_path), layer=layer_name)
                
                # Ensure CRS is set
                if gdf.crs is None:
                    print(f"  WARNING: No CRS found, assuming EPSG:4326")
                    gdf.set_crs("EPSG:4326", inplace=True)
                
                # Convert to WGS84 for consistency
                if gdf.crs.to_epsg() != 4326:
                    print(f"  Reprojecting from {gdf.crs.to_epsg()} to EPSG:4326")
                    gdf = gdf.to_crs("EPSG:4326")
                
                # Generate output filename
                output_file = output_dir / f"{layer_name}.parquet"
                
                # Write to GeoParquet
                gdf.to_parquet(
                    output_file,
                    compression='snappy',  # Fast compression
                    index=False
                )
                
                file_size_mb = output_file.stat().st_size / (1024 * 1024)
                print(f"  ✓ Created: {output_file.name}")
                print(f"    Features: {len(gdf):,}")
                print(f"    Columns: {len(gdf.columns)}")
                print(f"    Size: {file_size_mb:.2f} MB")
                print(f"    CRS: EPSG:{gdf.crs.to_epsg()}")
                print(f"    Geometry type: {gdf.geom_type.unique().tolist()}")
                print()
                
                output_files.append(output_file)
                
            except Exception as e:
                print(f"  ✗ ERROR processing layer {layer_name}: {e}")
                continue
                
    except Exception as e:
        print(f"ERROR reading GDB: {e}")
        return []
    
    return output_files


def find_all_gdbs(base_dir: Path) -> list:
    """Find all .gdb directories recursively."""
    return sorted([p for p in base_dir.rglob("*.gdb") if p.is_dir()])


def convert_all(base_dir: Path):
    """Convert all GDB files found in base directory."""
    gdbs = find_all_gdbs(base_dir)
    
    if not gdbs:
        print(f"No .gdb directories found in {base_dir}")
        return
    
    print(f"\nFound {len(gdbs)} GDB files to convert\n")
    
    total_files = 0
    total_size = 0
    
    for gdb_path in gdbs:
        output_files = convert_gdb_to_geoparquet(gdb_path)
        total_files += len(output_files)
        
        for f in output_files:
            total_size += f.stat().st_size
    
    print(f"\n{'='*80}")
    print(f"CONVERSION COMPLETE")
    print(f"{'='*80}")
    print(f"Total GeoParquet files created: {total_files}")
    print(f"Total size: {total_size / (1024*1024):.2f} MB")
    print(f"{'='*80}\n")


def main():
    parser = argparse.ArgumentParser(
        description='Convert ESRI Geodatabase files to GeoParquet format',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Convert all GDBs in directory
  python convert_gdb_to_geoparquet.py --base-dir data/raw/wa_dmirs
  
  # Convert specific GDB
  python convert_gdb_to_geoparquet.py --gdb-path data/raw/wa_dmirs/geology/bedrock.gdb
  
  # Convert with custom output directory
  python convert_gdb_to_geoparquet.py --gdb-path input.gdb --output-dir data/processed/parquet
        """
    )
    
    parser.add_argument(
        '--base-dir',
        type=Path,
        help='Base directory to search for .gdb files recursively'
    )
    
    parser.add_argument(
        '--gdb-path',
        type=Path,
        help='Path to specific .gdb file to convert'
    )
    
    parser.add_argument(
        '--output-dir',
        type=Path,
        help='Output directory for .parquet files (default: same as GDB)'
    )
    
    args = parser.parse_args()
    
    if not args.base_dir and not args.gdb_path:
        parser.error("Either --base-dir or --gdb-path must be specified")
    
    if args.base_dir:
        convert_all(args.base_dir)
    elif args.gdb_path:
        convert_gdb_to_geoparquet(args.gdb_path, args.output_dir)


if __name__ == '__main__':
    main()
