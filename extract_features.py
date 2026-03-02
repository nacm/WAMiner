#!/usr/bin/env python3
"""
Extract pixel-based features from raster stacks.

This script reads aligned raster layers and extracts multi-dimensional
feature vectors for each pixel, suitable for ML training.

Usage:
    python extract_features.py --raster-dir data/processed/rasters --output data/processed/features.zarr
    python extract_features.py --raster-dir data/processed/rasters --output features.npz --mask drill_holes.tif
"""

import argparse
import sys
from pathlib import Path
from typing import List, Dict, Tuple, Optional
import numpy as np
import rasterio
import xarray as xr
import zarr
from tqdm import tqdm


class FeatureExtractor:
    """Extract pixel-based features from raster stacks."""
    
    def __init__(self, raster_dir: Path):
        """
        Initialize feature extractor.
        
        Args:
            raster_dir: Directory containing aligned raster .tif files
        """
        self.raster_dir = raster_dir
        self.rasters = {}
        self.metadata = {}
        self.shape = None
        self.transform = None
        self.crs = None
        
        self._load_rasters()
    
    def _load_rasters(self):
        """Load all raster files and verify alignment."""
        tif_files = sorted(self.raster_dir.glob("*.tif"))
        
        if not tif_files:
            raise ValueError(f"No .tif files found in {self.raster_dir}")
        
        print(f"Loading {len(tif_files)} raster layers...")
        
        for tif_path in tif_files:
            layer_name = tif_path.stem
            
            with rasterio.open(tif_path) as src:
                # Check alignment with first raster
                if self.shape is None:
                    self.shape = (src.height, src.width)
                    self.transform = src.transform
                    self.crs = src.crs
                else:
                    if (src.height, src.width) != self.shape:
                        print(f"WARNING: {layer_name} has different shape, skipping")
                        continue
                    if src.transform != self.transform:
                        print(f"WARNING: {layer_name} has different transform, skipping")
                        continue
                
                # Load raster data
                data = src.read(1)
                nodata = src.nodata if src.nodata is not None else -9999
                
                # Mask nodata values
                data = np.where(data == nodata, np.nan, data)
                
                self.rasters[layer_name] = data.astype(np.float32)
                self.metadata[layer_name] = {
                    'dtype': src.dtypes[0],
                    'nodata': nodata,
                    'description': src.descriptions[0] or layer_name
                }
                
                print(f"  Loaded: {layer_name} - shape {data.shape}, "
                      f"range [{np.nanmin(data):.2f}, {np.nanmax(data):.2f}]")
        
        print(f"\nTotal features loaded: {len(self.rasters)}")
        print(f"Raster dimensions: {self.shape[0]} x {self.shape[1]} pixels")
        print(f"Total pixels: {self.shape[0] * self.shape[1]:,}")
    
    def extract_feature_cube(self, mask: Optional[np.ndarray] = None) -> Tuple[np.ndarray, List[str]]:
        """
        Extract feature cube (height x width x features).
        
        Args:
            mask: Optional boolean mask (True = valid pixels to extract)
            
        Returns:
            Tuple of (feature_array, feature_names)
            - feature_array: shape (height, width, n_features) or (n_valid_pixels, n_features) if masked
            - feature_names: list of feature names
        """
        feature_names = list(self.rasters.keys())
        n_features = len(feature_names)
        
        if mask is None:
            # Full cube
            feature_cube = np.zeros((*self.shape, n_features), dtype=np.float32)
            
            for i, name in enumerate(feature_names):
                feature_cube[:, :, i] = self.rasters[name]
            
            return feature_cube, feature_names
        else:
            # Masked extraction (only valid pixels)
            if mask.shape != self.shape:
                raise ValueError(f"Mask shape {mask.shape} doesn't match raster shape {self.shape}")
            
            n_valid = np.sum(mask)
            feature_array = np.zeros((n_valid, n_features), dtype=np.float32)
            
            for i, name in enumerate(feature_names):
                feature_array[:, i] = self.rasters[name][mask]
            
            return feature_array, feature_names
    
    def create_spatial_features(self):
        """Generate spatial coordinate features (x, y, lat, lon)."""
        height, width = self.shape
        
        # Pixel coordinates
        y_coords, x_coords = np.meshgrid(np.arange(height), np.arange(width), indexing='ij')
        
        # Normalize to [0, 1]
        x_norm = x_coords / width
        y_norm = y_coords / height
        
        # Geographic coordinates
        from rasterio.transform import xy
        lons = np.zeros(self.shape, dtype=np.float32)
        lats = np.zeros(self.shape, dtype=np.float32)
        
        for i in range(height):
            for j in range(width):
                lon, lat = xy(self.transform, i, j)
                lons[i, j] = lon
                lats[i, j] = lat
        
        self.rasters['x_normalized'] = x_norm.astype(np.float32)
        self.rasters['y_normalized'] = y_norm.astype(np.float32)
        self.rasters['longitude'] = lons
        self.rasters['latitude'] = lats
        
        print(f"Added spatial features: x_normalized, y_normalized, longitude, latitude")
    
    def create_window_features(self, window_sizes: List[int] = [3, 5, 7]):
        """
        Create local window statistics for each feature.
        
        Args:
            window_sizes: List of window sizes (must be odd)
        """
        from scipy.ndimage import uniform_filter
        
        base_features = [k for k in self.rasters.keys() if not any(x in k for x in ['_mean_', '_std_'])]
        
        print(f"Creating window features for {len(base_features)} base features...")
        
        for feature_name in base_features:
            data = self.rasters[feature_name]
            
            for window_size in window_sizes:
                # Local mean
                mean_data = uniform_filter(data, size=window_size, mode='reflect')
                self.rasters[f"{feature_name}_mean_{window_size}"] = mean_data.astype(np.float32)
                
                # Local std
                mean_sq = uniform_filter(data**2, size=window_size, mode='reflect')
                std_data = np.sqrt(np.maximum(mean_sq - mean_data**2, 0))
                self.rasters[f"{feature_name}_std_{window_size}"] = std_data.astype(np.float32)
        
        print(f"Total features after windowing: {len(self.rasters)}")
    
    def save_to_zarr(self, output_path: Path):
        """
        Save feature cube to Zarr format (efficient for large arrays).
        
        Args:
            output_path: Output .zarr directory
        """
        print(f"\nSaving to Zarr: {output_path}")
        
        feature_names = list(self.rasters.keys())
        n_features = len(feature_names)
        
        # Create xarray dataset
        data_vars = {}
        for name in feature_names:
            data_vars[name] = (['y', 'x'], self.rasters[name])
        
        ds = xr.Dataset(
            data_vars,
            coords={
                'y': np.arange(self.shape[0]),
                'x': np.arange(self.shape[1])
            },
            attrs={
                'crs': str(self.crs),
                'transform': str(self.transform),
                'n_features': n_features,
                'feature_names': ','.join(feature_names)
            }
        )
        
        # Save with compression
        ds.to_zarr(output_path, mode='w', consolidated=True)
        
        print(f"  Saved {n_features} features")
        print(f"  Shape: {self.shape[0]} x {self.shape[1]}")
        print(f"  Size: {output_path}")
    
    def save_to_npz(self, output_path: Path, mask: Optional[np.ndarray] = None):
        """
        Save features to compressed NumPy format.
        
        Args:
            output_path: Output .npz file
            mask: Optional mask for sparse extraction
        """
        print(f"\nSaving to NPZ: {output_path}")
        
        feature_array, feature_names = self.extract_feature_cube(mask)
        
        save_dict = {
            'features': feature_array,
            'feature_names': np.array(feature_names),
            'shape': np.array(self.shape),
            'crs': str(self.crs),
            'transform': np.array([self.transform.a, self.transform.b, self.transform.c,
                                   self.transform.d, self.transform.e, self.transform.f])
        }
        
        if mask is not None:
            save_dict['mask'] = mask
            save_dict['mask_indices'] = np.argwhere(mask)
        
        np.savez_compressed(output_path, **save_dict)
        
        file_size_mb = output_path.stat().st_size / (1024 * 1024)
        print(f"  Saved {len(feature_names)} features")
        print(f"  Shape: {feature_array.shape}")
        print(f"  Size: {file_size_mb:.2f} MB")


def load_mask(mask_path: Path, target_shape: Tuple[int, int]) -> np.ndarray:
    """Load a mask raster (e.g., drill hole locations)."""
    with rasterio.open(mask_path) as src:
        mask = src.read(1)
        
        if mask.shape != target_shape:
            raise ValueError(f"Mask shape {mask.shape} doesn't match target {target_shape}")
        
        # Convert to boolean
        mask = mask > 0
        
        print(f"Loaded mask: {np.sum(mask):,} valid pixels ({100*np.sum(mask)/mask.size:.2f}%)")
        
        return mask


def main():
    parser = argparse.ArgumentParser(
        description='Extract pixel-based features from raster stacks',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        '--raster-dir',
        type=Path,
        required=True,
        help='Directory containing aligned .tif raster files'
    )
    
    parser.add_argument(
        '--output',
        type=Path,
        required=True,
        help='Output file (.zarr directory or .npz file)'
    )
    
    parser.add_argument(
        '--mask',
        type=Path,
        help='Optional mask raster (.tif) to extract only specific pixels'
    )
    
    parser.add_argument(
        '--add-spatial',
        action='store_true',
        help='Add spatial coordinate features (x, y, lat, lon)'
    )
    
    parser.add_argument(
        '--add-windows',
        action='store_true',
        help='Add local window statistics (mean, std) for multiple window sizes'
    )
    
    parser.add_argument(
        '--window-sizes',
        type=int,
        nargs='+',
        default=[3, 5, 7],
        help='Window sizes for local statistics (default: 3 5 7)'
    )
    
    args = parser.parse_args()
    
    # Initialize extractor
    extractor = FeatureExtractor(args.raster_dir)
    
    # Add derived features
    if args.add_spatial:
        extractor.create_spatial_features()
    
    if args.add_windows:
        extractor.create_window_features(args.window_sizes)
    
    # Load mask if provided
    mask = None
    if args.mask:
        mask = load_mask(args.mask, extractor.shape)
    
    # Save features
    if args.output.suffix == '.zarr' or args.output.suffix == '':
        extractor.save_to_zarr(args.output)
    elif args.output.suffix == '.npz':
        extractor.save_to_npz(args.output, mask)
    else:
        raise ValueError(f"Unsupported output format: {args.output.suffix}")
    
    print(f"\n{'='*80}")
    print(f"FEATURE EXTRACTION COMPLETE")
    print(f"{'='*80}\n")


if __name__ == '__main__':
    main()
