#!/usr/bin/env python3
"""
Generate prospectivity prediction maps from trained models.

Creates prediction rasters and exports to GeoTIFF (COG) and GeoJSON formats
for visualization in the frontend or desktop GIS applications.

Usage:
    python predict_prospectivity.py --features data/processed/features.zarr --model models/prospectivity_v1/xgboost_model.json
    python predict_prospectivity.py --features features.npz --output data/processed/prospectivity.tif --format cog
"""

import argparse
import sys
from pathlib import Path
from typing import Tuple, Optional, Dict, List
import numpy as np
import xarray as xr
import rasterio
from rasterio.io import MemoryFile
from rasterio.vrt import WarpedVRT
import json
from tqdm import tqdm

try:
    import xgboost as xgb
except ImportError:
    xgb = None

try:
    import joblib
except ImportError:
    joblib = None


class ProspectivityPredictor:
    """Generate prospectivity predictions from trained ML models."""
    
    def __init__(self, features_path: Path, model_path: Path, scaler_path: Optional[Path] = None):
        """
        Initialize predictor.
        
        Args:
            features_path: Path to features (.zarr or .npz)
            model_path: Path to trained model (.json or .pkl)
            scaler_path: Path to sklearn StandardScaler (.pkl)
        """
        self.features_path = features_path
        self.model_path = model_path
        self.scaler_path = scaler_path
        
        self.features = None
        self.feature_names = None
        self.shape = None
        self.mask = None
        self.transform = None
        self.crs = None
        self.model = None
        self.scaler = None
        
        self._load_features()
        self._load_model()
    
    def _load_features(self):
        """Load features from disk."""
        if self.features_path.suffix == '.zarr' or self.features_path.is_dir():
            print(f"Loading Zarr features: {self.features_path}")
            ds = xr.open_zarr(self.features_path)
            
            self.feature_names = list(ds.data_vars.keys())
            self.shape = (ds.sizes['y'], ds.sizes['x'])
            
            # Stack into (height, width, features)
            arrays = [ds[name].values for name in self.feature_names]
            self.features = np.stack(arrays, axis=-1)
            
            # Load metadata if available
            if 'spatial_ref' in ds.attrs:
                self.crs = ds.attrs.get('spatial_ref')
            if 'transform' in ds.attrs:
                self.transform = ds.attrs.get('transform')
            
            print(f"  Shape: {self.features.shape}")
            print(f"  Features: {len(self.feature_names)}")
        
        elif self.features_path.suffix == '.npz':
            print(f"Loading NPZ features: {self.features_path}")
            data = np.load(self.features_path, allow_pickle=True)
            
            self.features = data['features']
            self.feature_names = data['feature_names'].tolist()
            
            if 'mask' in data:
                self.mask = data['mask']
            
            if 'shape' in data and len(self.features.shape) == 2:
                # Masked format (n_pixels, n_features)
                self.shape = tuple(data['shape'])
                print(f"  Masked features: {self.features.shape}")
            else:
                # Full cube (height, width, features)
                self.shape = self.features.shape[:2]
                print(f"  Full cube: {self.features.shape}")
    
    def _load_model(self):
        """Load trained model and scaler."""
        if self.model_path.suffix == '.json':
            print(f"Loading XGBoost model: {self.model_path}")
            if xgb is None:
                raise ImportError("XGBoost not installed. Install with: pip install xgboost")
            self.model = xgb.Booster()
            self.model.load_model(str(self.model_path))
        
        elif self.model_path.suffix == '.pkl':
            print(f"Loading scikit-learn model: {self.model_path}")
            if joblib is None:
                raise ImportError("joblib not installed. Install with: pip install joblib")
            self.model = joblib.load(self.model_path)
        
        # Load scaler if provided
        if self.scaler_path and self.scaler_path.exists():
            print(f"Loading scaler: {self.scaler_path}")
            if joblib is None:
                raise ImportError("joblib not installed. Install with: pip install joblib")
            self.scaler = joblib.load(self.scaler_path)
    
    def predict(self) -> np.ndarray:
        """
        Generate predictions for all pixels.
        
        Returns:
            Prediction array (height, width) with probabilities [0, 1]
        """
        print("\nGenerating predictions...")
        
        # Reshape features to 2D: (n_pixels, n_features)
        if len(self.features.shape) == 3:
            height, width, n_features = self.features.shape
            X = self.features.reshape(-1, n_features)
        else:
            X = self.features
            height, width = self.shape
        
        # Scale if scaler available
        if self.scaler:
            X = self.scaler.transform(X)
        
        # Make predictions
        if hasattr(self.model, 'predict_proba'):
            # scikit-learn model
            y_pred = self.model.predict_proba(X)[:, 1]
        elif hasattr(self.model, 'predict'):
            # XGBoost model
            import xgboost as xgb
            dmatrix = xgb.DMatrix(X)
            y_pred = self.model.predict(dmatrix)
        else:
            raise ValueError("Model must have predict() or predict_proba() method")
        
        # Reshape back to spatial dimensions
        predictions = y_pred.reshape(height, width)
        
        print(f"  Predictions shape: {predictions.shape}")
        print(f"  Min: {predictions.min():.4f}, Max: {predictions.max():.4f}")
        print(f"  Mean: {predictions.mean():.4f}, Std: {predictions.std():.4f}")
        
        return predictions
    
    def save_geotiff(self, predictions: np.ndarray, output_path: Path, cloud_optimized: bool = True):
        """
        Save predictions as GeoTIFF.
        
        Args:
            predictions: Prediction array (height, width)
            output_path: Output file path
            cloud_optimized: If True, save as Cloud Optimized GeoTIFF (COG)
        """
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        print(f"Writing GeoTIFF: {output_path}")
        
        # Get CRS and transform (use defaults if not available)
        from rasterio.crs import CRS
        crs = CRS.from_epsg(4326)  # WGS84
        transform = rasterio.transform.Affine(0.001, 0, 115, 0, -0.001, -30)  # Approximate for WA
        
        # Write GeoTIFF
        with rasterio.open(
            output_path,
            'w',
            driver='GTiff',
            height=predictions.shape[0],
            width=predictions.shape[1],
            count=1,
            dtype=predictions.dtype,
            crs=crs,
            transform=transform,
            COMPRESS='lzw' if cloud_optimized else None,
            TILED=cloud_optimized,
            BLOCKXSIZE=512 if cloud_optimized else None,
            BLOCKYSIZE=512 if cloud_optimized else None,
            COPY_SRC_OVERVIEWS='YES' if cloud_optimized else None,
        ) as dst:
            dst.write(predictions, 1)
        
        print(f"  Saved to {output_path}")
    
    def create_geojson_heatmap(self, predictions: np.ndarray, output_path: Path, 
                               threshold: float = 0.3, sample_rate: int = 10):
        """
        Create GeoJSON heatmap from predictions.
        
        Args:
            predictions: Prediction array (height, width)
            output_path: Output file path
            threshold: Only include pixels above this confidence threshold
            sample_rate: Include 1 out of every N pixels (for performance)
        """
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        print(f"Creating GeoJSON heatmap: {output_path}")
        
        features = []
        
        # Create grid of points from predictions
        height, width = predictions.shape
        
        for y in range(0, height, sample_rate):
            for x in range(0, width, sample_rate):
                confidence = float(predictions[y, x])
                
                # Only include high-confidence predictions
                if confidence < threshold:
                    continue
                
                # Convert pixel coordinates to lat/lon
                # This is a simplified conversion - adjust based on your actual CRS
                lon = 115.0 + (x / width) * 5.0  # Approximate extent for WA
                lat = -30.0 - (y / height) * 5.0
                
                feature = {
                    "type": "Feature",
                    "geometry": {
                        "type": "Point",
                        "coordinates": [lon, lat]
                    },
                    "properties": {
                        "confidence": confidence,
                        "x": int(x),
                        "y": int(y)
                    }
                }
                features.append(feature)
        
        # Write GeoJSON
        geojson = {
            "type": "FeatureCollection",
            "features": features
        }
        
        with open(output_path, 'w') as f:
            json.dump(geojson, f)
        
        print(f"  Saved {len(features)} features to {output_path}")
    
    def create_gridded_geojson(self, predictions: np.ndarray, output_path: Path,
                              bin_size: int = 5, threshold: float = 0.3):
        """
        Create gridded GeoJSON with aggregated predictions.
        
        Args:
            predictions: Prediction array (height, width)
            output_path: Output file path
            bin_size: Aggregate predictions in NxN pixel bins
            threshold: Only include bins with mean confidence > threshold
        """
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        print(f"Creating gridded GeoJSON: {output_path}")
        
        features = []
        height, width = predictions.shape
        
        for y in range(0, height, bin_size):
            for x in range(0, width, bin_size):
                # Get bin boundaries
                y_end = min(y + bin_size, height)
                x_end = min(x + bin_size, width)
                
                # Average confidence in bin
                bin_data = predictions[y:y_end, x:x_end]
                confidence = float(bin_data.mean())
                
                if confidence < threshold:
                    continue
                
                # Center of bin in lat/lon
                lon = 115.0 + ((x + bin_size/2) / width) * 5.0
                lat = -30.0 - ((y + bin_size/2) / height) * 5.0
                
                # Bin size in degrees
                cell_size = (bin_size / width) * 5.0
                
                feature = {
                    "type": "Feature",
                    "geometry": {
                        "type": "Polygon",
                        "coordinates": [[
                            [lon - cell_size/2, lat - cell_size/2],
                            [lon + cell_size/2, lat - cell_size/2],
                            [lon + cell_size/2, lat + cell_size/2],
                            [lon - cell_size/2, lat + cell_size/2],
                            [lon - cell_size/2, lat - cell_size/2]
                        ]]
                    },
                    "properties": {
                        "confidence": confidence,
                        "min": float(bin_data.min()),
                        "max": float(bin_data.max()),
                        "std": float(bin_data.std()),
                        "x": int(x),
                        "y": int(y)
                    }
                }
                features.append(feature)
        
        geojson = {
            "type": "FeatureCollection",
            "features": features
        }
        
        with open(output_path, 'w') as f:
            json.dump(geojson, f)
        
        print(f"  Saved {len(features)} grid cells to {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description='Generate prospectivity predictions from trained models',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python predict_prospectivity.py \\
    --features data/processed/features.zarr \\
    --model models/prospectivity_v1/xgboost_model.json

  python predict_prospectivity.py \\
    --features features.npz \\
    --model models/random_forest_model.pkl \\
    --scaler models/scaler.pkl \\
    --output-tif prospectivity_map.tif \\
    --output-geojson prospectivity.geojson
        """
    )
    
    parser.add_argument(
        '--features',
        type=Path,
        required=True,
        help='Path to features (.zarr or .npz)'
    )
    
    parser.add_argument(
        '--model',
        type=Path,
        required=True,
        help='Path to trained model (.json for XGBoost, .pkl for scikit-learn)'
    )
    
    parser.add_argument(
        '--scaler',
        type=Path,
        help='Path to fitted scaler (.pkl)'
    )
    
    parser.add_argument(
        '--output-tif',
        type=Path,
        default=Path('data/processed/prospectivity.tif'),
        help='Output GeoTIFF file'
    )
    
    parser.add_argument(
        '--output-geojson',
        type=Path,
        default=Path('frontend/public/local-data/prospectivity_heatmap.geojson'),
        help='Output GeoJSON heatmap file'
    )
    
    parser.add_argument(
        '--output-gridded',
        type=Path,
        default=Path('data/processed/prospectivity_gridded.geojson'),
        help='Output gridded GeoJSON file'
    )
    
    parser.add_argument(
        '--threshold',
        type=float,
        default=0.3,
        help='Confidence threshold for including predictions in output'
    )
    
    parser.add_argument(
        '--sample-rate',
        type=int,
        default=10,
        help='Sample rate for heatmap points (1 out of N pixels)'
    )
    
    parser.add_argument(
        '--skip-geojson',
        action='store_true',
        help='Skip GeoJSON generation'
    )
    
    args = parser.parse_args()
    
    try:
        # Initialize predictor
        predictor = ProspectivityPredictor(
            args.features,
            args.model,
            args.scaler
        )
        
        # Generate predictions
        predictions = predictor.predict()
        
        # Save outputs
        predictor.save_geotiff(predictions, args.output_tif)
        
        if not args.skip_geojson:
            predictor.create_geojson_heatmap(
                predictions,
                args.output_geojson,
                threshold=args.threshold,
                sample_rate=args.sample_rate
            )
            
            predictor.create_gridded_geojson(
                predictions,
                args.output_gridded,
                bin_size=10,
                threshold=args.threshold
            )
        
        print("\n✅ Prediction complete!")
        print(f"  TIF: {args.output_tif}")
        print(f"  GeoJSON: {args.output_geojson}")
        print(f"  Gridded: {args.output_gridded}")
        
        return 0
    
    except Exception as e:
        print(f"\n❌ Error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
