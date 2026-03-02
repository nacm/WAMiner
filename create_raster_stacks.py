#!/usr/bin/env python3
"""
Convert GeoParquet vector data to raster stacks for ML training.

This script rasterizes vector geospatial data into aligned raster grids,
creating multi-band raster stacks suitable for pixel-based ML feature extraction.

Usage:
    python create_raster_stacks.py --input-dir data/raw/wa_dmirs --output-dir data/processed/rasters
    python create_raster_stacks.py --config raster_config.yaml
"""

import argparse
import sys
from pathlib import Path
from typing import Tuple, Optional, List
import numpy as np
import geopandas as gpd
import rasterio
from rasterio import features
from rasterio.transform import from_bounds
import yaml


class RasterStackBuilder:
    """Build aligned raster stacks from vector data."""
    
    def __init__(
        self,
        bounds: Tuple[float, float, float, float],  # (minx, miny, maxx, maxy)
        resolution: float = 0.001,  # degrees (~100m at equator)
        crs: str = "EPSG:4326"
    ):
        """
        Initialize raster grid parameters.
        
        Args:
            bounds: Geographic bounds (minx, miny, maxx, maxy) in WGS84
            resolution: Pixel resolution in degrees
            crs: Coordinate reference system
        """
        self.bounds = bounds
        self.resolution = resolution
        self.crs = crs
        
        # Calculate grid dimensions
        width = int((bounds[2] - bounds[0]) / resolution)
        height = int((bounds[3] - bounds[1]) / resolution)
        
        self.width = width
        self.height = height
        self.transform = from_bounds(*bounds, width, height)
        
        print(f"Raster grid initialized:")
        print(f"  Bounds: {bounds}")
        print(f"  Resolution: {resolution}° (~{resolution * 111:.1f} km)")
        print(f"  Dimensions: {width} x {height} pixels")
        print(f"  Total pixels: {width * height:,}")
    
    def rasterize_points(
        self,
        gdf: gpd.GeoDataFrame,
        attribute: Optional[str] = None,
        aggregation: str = 'count'
    ) -> np.ndarray:
        """
        Rasterize point data.
        
        Args:
            gdf: GeoDataFrame with point geometries
            attribute: Attribute to rasterize (None for presence/count)
            aggregation: 'count', 'mean', 'max', 'min', 'sum'
            
        Returns:
            2D numpy array
        """
        if attribute and attribute in gdf.columns:
            # Use attribute values
            shapes = ((geom, value) for geom, value in zip(gdf.geometry, gdf[attribute]))
            merge_alg = getattr(rasterio.enums.MergeAlg, aggregation, rasterio.enums.MergeAlg.add)
        else:
            # Count points per pixel
            shapes = ((geom, 1) for geom in gdf.geometry)
            merge_alg = rasterio.enums.MergeAlg.add
        
        raster = features.rasterize(
            shapes,
            out_shape=(self.height, self.width),
            transform=self.transform,
            fill=0,
            all_touched=True,
            dtype=rasterio.float32,
            merge_alg=merge_alg
        )
        
        return raster.astype(np.float32)
    
    def rasterize_lines(
        self,
        gdf: gpd.GeoDataFrame,
        attribute: Optional[str] = None,
        buffer_dist: float = 0.0001  # ~10m buffer
    ) -> np.ndarray:
        """
        Rasterize line data (e.g., faults, structures).
        
        Args:
            gdf: GeoDataFrame with line geometries
            attribute: Attribute to rasterize (None for proximity)
            buffer_dist: Buffer distance in degrees
            
        Returns:
            2D numpy array
        """
        # Buffer lines to make them visible at pixel resolution
        if buffer_dist > 0:
            gdf = gdf.copy()
            gdf['geometry'] = gdf.geometry.buffer(buffer_dist)
        
        if attribute and attribute in gdf.columns:
            shapes = ((geom, value) for geom, value in zip(gdf.geometry, gdf[attribute]))
        else:
            # Binary presence
            shapes = ((geom, 1) for geom in gdf.geometry)
        
        raster = features.rasterize(
            shapes,
            out_shape=(self.height, self.width),
            transform=self.transform,
            fill=0,
            all_touched=True,
            dtype=rasterio.float32
        )
        
        return raster.astype(np.float32)
    
    def rasterize_polygons(
        self,
        gdf: gpd.GeoDataFrame,
        attribute: Optional[str] = None,
        categorical: bool = False
    ) -> np.ndarray:
        """
        Rasterize polygon data (e.g., lithology, geology).
        
        Args:
            gdf: GeoDataFrame with polygon geometries
            attribute: Attribute to rasterize
            categorical: If True, encode as integer categories
            
        Returns:
            2D numpy array
        """
        if attribute and attribute in gdf.columns:
            if categorical:
                # Encode categories as integers
                gdf = gdf.copy()
                categories = gdf[attribute].astype('category')
                gdf['_cat_code'] = categories.cat.codes
                shapes = ((geom, code) for geom, code in zip(gdf.geometry, gdf['_cat_code']))
            else:
                shapes = ((geom, value) for geom, value in zip(gdf.geometry, gdf[attribute]))
        else:
            shapes = ((geom, 1) for geom in gdf.geometry)
        
        raster = features.rasterize(
            shapes,
            out_shape=(self.height, self.width),
            transform=self.transform,
            fill=0,
            all_touched=True,
            dtype=rasterio.float32
        )
        
        return raster.astype(np.float32)
    
    def calculate_distance_raster(self, gdf: gpd.GeoDataFrame) -> np.ndarray:
        """
        Calculate distance to nearest feature (e.g., distance to faults).
        
        Args:
            gdf: GeoDataFrame with any geometry type
            
        Returns:
            2D numpy array of distances in degrees
        """
        # First rasterize to binary
        shapes = ((geom, 1) for geom in gdf.geometry)
        binary_raster = features.rasterize(
            shapes,
            out_shape=(self.height, self.width),
            transform=self.transform,
            fill=0,
            all_touched=True,
            dtype=rasterio.uint8
        )
        
        # Calculate distance transform (in pixels)
        from scipy.ndimage import distance_transform_edt
        distance_pixels = distance_transform_edt(binary_raster == 0)
        
        # Convert to geographic distance (degrees)
        distance_degrees = distance_pixels * self.resolution
        
        return distance_degrees.astype(np.float32)
    
    def save_raster(
        self,
        array: np.ndarray,
        output_path: Path,
        band_name: str = "band_1",
        nodata: float = -9999.0
    ):
        """
        Save raster array to GeoTIFF.
        
        Args:
            array: 2D numpy array
            output_path: Output .tif file path
            band_name: Band name for metadata
            nodata: NoData value
        """
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with rasterio.open(
            output_path,
            'w',
            driver='GTiff',
            height=self.height,
            width=self.width,
            count=1,
            dtype=array.dtype,
            crs=self.crs,
            transform=self.transform,
            compress='lzw',
            nodata=nodata
        ) as dst:
            dst.write(array, 1)
            dst.set_band_description(1, band_name)
        
        file_size_mb = output_path.stat().st_size / (1024 * 1024)
        print(f"  Saved: {output_path.name} ({file_size_mb:.2f} MB)")


def process_parquet_to_raster(
    parquet_path: Path,
    builder: RasterStackBuilder,
    output_dir: Path,
    layer_config: dict
):
    """
    Process a single GeoParquet file to raster.
    
    Args:
        parquet_path: Input .parquet file
        builder: RasterStackBuilder instance
        output_dir: Output directory
        layer_config: Configuration dict with rasterization parameters
    """
    print(f"\nProcessing: {parquet_path.name}")
    
    try:
        gdf = gpd.read_parquet(parquet_path)
        
        # Filter to bounds
        gdf = gdf.cx[builder.bounds[0]:builder.bounds[2], builder.bounds[1]:builder.bounds[3]]
        
        if len(gdf) == 0:
            print(f"  No features within bounds, skipping")
            return
        
        print(f"  Features in bounds: {len(gdf):,}")
        
        geom_type = gdf.geom_type.iloc[0]
        layer_name = parquet_path.stem
        
        # Determine rasterization method
        if 'Point' in geom_type:
            if 'attribute' in layer_config:
                raster = builder.rasterize_points(gdf, layer_config['attribute'], layer_config.get('aggregation', 'count'))
                output_name = f"{layer_name}_{layer_config['attribute']}.tif"
            else:
                raster = builder.rasterize_points(gdf)
                output_name = f"{layer_name}_density.tif"
        
        elif 'Line' in geom_type or 'String' in geom_type:
            raster = builder.rasterize_lines(gdf, layer_config.get('attribute'), layer_config.get('buffer', 0.0001))
            output_name = f"{layer_name}_proximity.tif"
            
            # Also create distance raster
            if layer_config.get('distance', True):
                dist_raster = builder.calculate_distance_raster(gdf)
                dist_output = output_dir / f"{layer_name}_distance.tif"
                builder.save_raster(dist_raster, dist_output, f"{layer_name}_distance")
        
        elif 'Polygon' in geom_type:
            if 'attribute' in layer_config:
                raster = builder.rasterize_polygons(gdf, layer_config['attribute'], layer_config.get('categorical', False))
                output_name = f"{layer_name}_{layer_config['attribute']}.tif"
            else:
                raster = builder.rasterize_polygons(gdf)
                output_name = f"{layer_name}_coverage.tif"
        
        else:
            print(f"  Unknown geometry type: {geom_type}, skipping")
            return
        
        output_path = output_dir / output_name
        builder.save_raster(raster, output_path, layer_name)
        
    except Exception as e:
        print(f"  ERROR: {e}")


def main():
    parser = argparse.ArgumentParser(
        description='Create raster stacks from GeoParquet vector data',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        '--input-dir',
        type=Path,
        required=True,
        help='Directory containing .parquet files'
    )
    
    parser.add_argument(
        '--output-dir',
        type=Path,
        required=True,
        help='Output directory for raster .tif files'
    )
    
    parser.add_argument(
        '--bounds',
        type=float,
        nargs=4,
        default=[115.0, -35.0, 129.0, -13.5],  # WA bounds
        metavar=('MINX', 'MINY', 'MAXX', 'MAXY'),
        help='Geographic bounds (minx miny maxx maxy) in EPSG:4326'
    )
    
    parser.add_argument(
        '--resolution',
        type=float,
        default=0.001,
        help='Pixel resolution in degrees (default: 0.001 = ~100m)'
    )
    
    parser.add_argument(
        '--config',
        type=Path,
        help='YAML config file with layer-specific parameters'
    )
    
    args = parser.parse_args()
    
    # Initialize raster grid
    builder = RasterStackBuilder(
        bounds=tuple(args.bounds),
        resolution=args.resolution
    )
    
    # Load layer configs
    layer_configs = {}
    if args.config and args.config.exists():
        with open(args.config) as f:
            layer_configs = yaml.safe_load(f)
    
    # Process all parquet files
    parquet_files = sorted(args.input_dir.glob("*.parquet"))
    
    print(f"\nFound {len(parquet_files)} GeoParquet files to process\n")
    
    for parquet_path in parquet_files:
        layer_name = parquet_path.stem
        config = layer_configs.get(layer_name, {})
        process_parquet_to_raster(parquet_path, builder, args.output_dir, config)
    
    print(f"\n{'='*80}")
    print(f"RASTER STACK GENERATION COMPLETE")
    print(f"Output directory: {args.output_dir}")
    print(f"{'='*80}\n")


if __name__ == '__main__':
    main()
