#!/usr/bin/env python3
"""
Build feature cubes and train ML models on tensor data.

This script loads extracted features, builds training datasets,
and trains ML models for mineral prospectivity mapping.

Usage:
    python train_model.py --features data/processed/features.zarr --labels data/processed/labels.npz
    python train_model.py --features features.npz --model xgboost --output models/prospectivity_v1
"""

import argparse
import sys
from pathlib import Path
from typing import Tuple, Dict, Optional
import numpy as np
import pandas as pd
import xarray as xr
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score, average_precision_score, classification_report
import joblib
import json


class FeatureCubeBuilder:
    """Build ML-ready feature cubes from extracted features."""
    
    def __init__(self, features_path: Path):
        """
        Initialize feature cube builder.
        
        Args:
            features_path: Path to .zarr or .npz features
        """
        self.features_path = features_path
        self.features = None
        self.feature_names = None
        self.shape = None
        self.mask = None
        
        self._load_features()
    
    def _load_features(self):
        """Load features from disk."""
        if self.features_path.suffix == '.zarr' or self.features_path.is_dir():
            print(f"Loading Zarr features: {self.features_path}")
            ds = xr.open_zarr(self.features_path)
            
            # Convert to numpy array (features, height, width)
            self.feature_names = list(ds.data_vars.keys())
            self.shape = (ds.sizes['y'], ds.sizes['x'])
            
            # Stack into (height, width, features)
            arrays = [ds[name].values for name in self.feature_names]
            self.features = np.stack(arrays, axis=-1)
            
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
            
            print(f"  Features: {len(self.feature_names)}")
        
        else:
            raise ValueError(f"Unsupported feature format: {self.features_path.suffix}")
    
    def create_training_dataset(
        self,
        labels: np.ndarray,
        sample_negative: Optional[float] = None,
        remove_nan: bool = True
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Create training dataset from features and labels.
        
        Args:
            labels: Binary labels (same shape as features, or flat if features are masked)
            sample_negative: If set, downsample negative class to this ratio of positives
            remove_nan: Remove samples with NaN values
            
        Returns:
            Tuple of (X, y, indices) where:
            - X: feature matrix (n_samples, n_features)
            - y: labels (n_samples,)
            - indices: original pixel indices (n_samples, 2) or (n_samples,) if masked
        """
        # Flatten features if needed
        if len(self.features.shape) == 3:
            # (height, width, features) -> (n_pixels, features)
            n_pixels = self.features.shape[0] * self.features.shape[1]
            X = self.features.reshape(-1, self.features.shape[2])
            y = labels.flatten()
            
            # Create indices
            y_coords, x_coords = np.meshgrid(
                np.arange(self.shape[0]),
                np.arange(self.shape[1]),
                indexing='ij'
            )
            indices = np.stack([y_coords.flatten(), x_coords.flatten()], axis=1)
        else:
            # Already flat (n_pixels, features)
            X = self.features
            y = labels.flatten() if len(labels.shape) > 1 else labels
            indices = np.arange(len(X))
        
        # Remove NaN
        if remove_nan:
            valid_mask = ~np.any(np.isnan(X), axis=1)
            X = X[valid_mask]
            y = y[valid_mask]
            indices = indices[valid_mask]
            print(f"  Removed {np.sum(~valid_mask):,} samples with NaN values")
        
        # Sample negative class
        if sample_negative is not None:
            pos_mask = y == 1
            neg_mask = y == 0
            
            n_pos = np.sum(pos_mask)
            n_neg_target = int(n_pos * sample_negative)
            
            neg_indices = np.where(neg_mask)[0]
            if len(neg_indices) > n_neg_target:
                neg_sample = np.random.choice(neg_indices, n_neg_target, replace=False)
                keep_mask = pos_mask.copy()
                keep_mask[neg_sample] = True
                
                X = X[keep_mask]
                y = y[keep_mask]
                indices = indices[keep_mask]
                
                print(f"  Downsampled negatives: {len(neg_indices):,} -> {n_neg_target:,}")
        
        print(f"  Final dataset: {len(X):,} samples, {X.shape[1]} features")
        print(f"  Positive: {np.sum(y==1):,} ({100*np.mean(y):.2f}%)")
        print(f"  Negative: {np.sum(y==0):,} ({100*np.mean(y==0):.2f}%)")
        
        return X, y, indices


def load_labels(label_path: Path, shape: Optional[Tuple[int, int]] = None) -> np.ndarray:
    """
    Load labels from raster or numpy file.
    
    Args:
        label_path: Path to labels (.tif, .npy, or .npz)
        shape: Expected shape for validation
        
    Returns:
        Binary label array
    """
    if label_path.suffix == '.tif':
        import rasterio
        with rasterio.open(label_path) as src:
            labels = src.read(1)
            labels = (labels > 0).astype(np.uint8)
    
    elif label_path.suffix == '.npy':
        labels = np.load(label_path)
    
    elif label_path.suffix == '.npz':
        data = np.load(label_path)
        labels = data['labels']
    
    else:
        raise ValueError(f"Unsupported label format: {label_path.suffix}")
    
    if shape is not None and labels.shape != shape:
        if labels.size == np.prod(shape):
            labels = labels.reshape(shape)
        else:
            raise ValueError(f"Label shape {labels.shape} doesn't match expected {shape}")
    
    print(f"Loaded labels: {labels.shape}")
    print(f"  Positives: {np.sum(labels):,} ({100*np.mean(labels):.2f}%)")
    
    return labels


def train_xgboost(
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_val: np.ndarray,
    y_val: np.ndarray,
    output_dir: Path
) -> Dict:
    """Train XGBoost model."""
    import xgboost as xgb
    
    print("\nTraining XGBoost model...")
    
    # Create DMatrix
    dtrain = xgb.DMatrix(X_train, label=y_train)
    dval = xgb.DMatrix(X_val, label=y_val)
    
    # Parameters
    params = {
        'objective': 'binary:logistic',
        'eval_metric': ['auc', 'aucpr'],
        'max_depth': 8,
        'learning_rate': 0.1,
        'subsample': 0.8,
        'colsample_bytree': 0.8,
        'min_child_weight': 5,
        'tree_method': 'hist',
        'device': 'cuda' if xgb.config.use_rmm() else 'cpu'
    }
    
    # Train
    evals = [(dtrain, 'train'), (dval, 'val')]
    bst = xgb.train(
        params,
        dtrain,
        num_boost_round=500,
        evals=evals,
        early_stopping_rounds=50,
        verbose_eval=50
    )
    
    # Save model
    model_path = output_dir / 'xgboost_model.json'
    bst.save_model(str(model_path))
    print(f"Saved model: {model_path}")
    
    # Evaluate
    y_pred_proba = bst.predict(dval)
    auroc = roc_auc_score(y_val, y_pred_proba)
    auprc = average_precision_score(y_val, y_pred_proba)
    
    metrics = {
        'model': 'xgboost',
        'auroc': float(auroc),
        'auprc': float(auprc),
        'n_features': X_train.shape[1],
        'n_train': len(X_train),
        'n_val': len(X_val)
    }
    
    print(f"\nValidation Metrics:")
    print(f"  AUROC: {auroc:.4f}")
    print(f"  AUPRC: {auprc:.4f}")
    
    return metrics


def train_random_forest(
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_val: np.ndarray,
    y_val: np.ndarray,
    output_dir: Path
) -> Dict:
    """Train Random Forest model."""
    from sklearn.ensemble import RandomForestClassifier
    
    print("\nTraining Random Forest model...")
    
    clf = RandomForestClassifier(
        n_estimators=200,
        max_depth=15,
        min_samples_split=10,
        min_samples_leaf=5,
        max_features='sqrt',
        class_weight='balanced',
        n_jobs=-1,
        random_state=42,
        verbose=1
    )
    
    clf.fit(X_train, y_train)
    
    # Save model
    model_path = output_dir / 'random_forest_model.pkl'
    joblib.dump(clf, model_path)
    print(f"Saved model: {model_path}")
    
    # Evaluate
    y_pred_proba = clf.predict_proba(X_val)[:, 1]
    auroc = roc_auc_score(y_val, y_pred_proba)
    auprc = average_precision_score(y_val, y_pred_proba)
    
    metrics = {
        'model': 'random_forest',
        'auroc': float(auroc),
        'auprc': float(auprc),
        'n_features': X_train.shape[1],
        'n_train': len(X_train),
        'n_val': len(X_val)
    }
    
    print(f"\nValidation Metrics:")
    print(f"  AUROC: {auroc:.4f}")
    print(f"  AUPRC: {auprc:.4f}")
    
    return metrics


def main():
    parser = argparse.ArgumentParser(
        description='Train ML models on feature cubes',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        '--features',
        type=Path,
        required=True,
        help='Path to features (.zarr or .npz)'
    )
    
    parser.add_argument(
        '--labels',
        type=Path,
        required=True,
        help='Path to labels (.tif, .npy, or .npz)'
    )
    
    parser.add_argument(
        '--model',
        choices=['xgboost', 'random_forest', 'both'],
        default='xgboost',
        help='Model type to train'
    )
    
    parser.add_argument(
        '--output',
        type=Path,
        default=Path('models/prospectivity'),
        help='Output directory for trained models'
    )
    
    parser.add_argument(
        '--test-size',
        type=float,
        default=0.2,
        help='Fraction of data for validation'
    )
    
    parser.add_argument(
        '--sample-negative',
        type=float,
        help='Downsample negative class (ratio to positives, e.g., 10.0)'
    )
    
    args = parser.parse_args()
    
    args.output.mkdir(parents=True, exist_ok=True)
    
    # Load features
    builder = FeatureCubeBuilder(args.features)
    
    # Load labels
    labels = load_labels(args.labels, builder.shape)
    
    # Create training dataset
    print("\nCreating training dataset...")
    X, y, indices = builder.create_training_dataset(
        labels,
        sample_negative=args.sample_negative,
        remove_nan=True
    )
    
    # Train/val split
    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=args.test_size, stratify=y, random_state=42
    )
    
    print(f"\nTrain: {len(X_train):,} samples")
    print(f"Val:   {len(X_val):,} samples")
    
    # Standardize features
    print("\nStandardizing features...")
    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_val = scaler.transform(X_val)
    
    # Save scaler
    scaler_path = args.output / 'scaler.pkl'
    joblib.dump(scaler, scaler_path)
    print(f"Saved scaler: {scaler_path}")
    
    # Train models
    all_metrics = {}
    
    if args.model in ['xgboost', 'both']:
        metrics = train_xgboost(X_train, y_train, X_val, y_val, args.output)
        all_metrics['xgboost'] = metrics
    
    if args.model in ['random_forest', 'both']:
        metrics = train_random_forest(X_train, y_train, X_val, y_val, args.output)
        all_metrics['random_forest'] = metrics
    
    # Save metadata
    metadata = {
        'feature_names': builder.feature_names,
        'n_features': len(builder.feature_names),
        'raster_shape': builder.shape,
        'models': all_metrics
    }
    
    metadata_path = args.output / 'metadata.json'
    with open(metadata_path, 'w') as f:
        json.dump(metadata, f, indent=2)
    
    print(f"\nSaved metadata: {metadata_path}")
    
    print(f"\n{'='*80}")
    print(f"MODEL TRAINING COMPLETE")
    print(f"Output directory: {args.output}")
    print(f"{'='*80}\n")


if __name__ == '__main__':
    main()
