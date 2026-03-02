#!/usr/bin/env python3
"""
Download WA DMIRS datasets from the Data and Software Centre.
Supports curl/wget with progress tracking and verification.
"""

import os
import sys
import json
import subprocess
import zipfile
from pathlib import Path
from urllib.parse import urljoin

# DMIRS Dataset Registry
DMIRS_DATASETS = {
    # PHASE 1 (Already have)
    "mineral_expl_drillholes_gdb": {
        "name": "Mineral exploration drillholes (GDB)",
        "file_id": 1969,
        "group": "Drillholes",
        "format": "ESRI File Geodatabase",
        "output_dir": "wa_dmirs/drillholes",
        "phase": 1,
    },
    
    # PHASE 2 (Feature Engineering)
    "gswa_geochemistry_gdb": {
        "name": "GSWA Geochemistry (GDB)",
        "file_id": 1925,
        "group": "Geochemistry & Mineralogy",
        "format": "ESRI File Geodatabase",
        "output_dir": "wa_dmirs/geochemistry",
        "phase": 2,
        "priority": "HIGH",
    },
    
    "warox_lithology_gdb": {
        "name": "WAROX Lithology (GDB)",
        "file_id": 4686,
        "group": "Geology",
        "format": "ESRI File Geodatabase",
        "output_dir": "wa_dmirs/warox",
        "phase": 2,
        "priority": "HIGH",
    },
    
    "warox_samples_gdb": {
        "name": "WAROX Samples (GDB)",
        "file_id": 4680,
        "group": "Geology",
        "format": "ESRI File Geodatabase",
        "output_dir": "wa_dmirs/warox",
        "phase": 2,
        "priority": "HIGH",
    },
    
    "warox_structures_gdb": {
        "name": "WAROX Structures (GDB)",
        "file_id": 4677,
        "group": "Geology",
        "format": "ESRI File Geodatabase",
        "output_dir": "wa_dmirs/warox",
        "phase": 2,
        "priority": "HIGH",
    },
    
    "magix_survey_points_gdb": {
        "name": "MAGIX Geophysics - Survey points (GDB)",
        "file_id": 3780,
        "group": "Geophysical surveys",
        "format": "ESRI File Geodatabase",
        "output_dir": "wa_dmirs/geophysics",
        "phase": 2,
        "priority": "HIGH",
    },
    
    "bedrock_geology_100k_gdb": {
        "name": "1:100,000 Bedrock Geology (GDB)",
        "file_id": 1932,
        "group": "Geology",
        "format": "ESRI File Geodatabase",
        "output_dir": "wa_dmirs/geology",
        "phase": 2,
        "priority": "MEDIUM",
    },
    
    "tectonic_units_500k_gdb": {
        "name": "1:500,000 Tectonic Units (GDB)",
        "file_id": 3485,
        "group": "Geology",
        "format": "ESRI File Geodatabase",
        "output_dir": "wa_dmirs/geology",
        "phase": 2,
        "priority": "MEDIUM",
    },
    
    # PHASE 3 (Prospectivity)
    "minedex_lithium_gdb": {
        "name": "MINEDEX Lithium Resource Estimates (GDB)",
        "file_id": 4721,
        "group": "Minerals",
        "format": "ESRI File Geodatabase",
        "output_dir": "wa_dmirs/minedex",
        "phase": 3,
        "priority": "CRITICAL",
    },
    
    "minedex_lithium_csv": {
        "name": "MINEDEX Lithium Resource Estimates (CSV)",
        "file_id": 4720,
        "group": "Minerals",
        "format": "CSV",
        "output_dir": "wa_dmirs/minedex",
        "phase": 3,
        "priority": "CRITICAL",
    },
    
    "rare_element_pegmatite_gdb": {
        "name": "Rare element pegmatite system (GDB)",
        "file_id": 3657,
        "group": "Mineral Systems Atlas",
        "format": "ESRI File Geodatabase",
        "output_dir": "wa_dmirs/mineral_systems",
        "phase": 3,
        "priority": "HIGH",
    },
    
    "major_projects_gdb": {
        "name": "MINEDEX Major Resource Projects (GDB)",
        "file_id": 3985,
        "group": "Minerals",
        "format": "ESRI File Geodatabase",
        "output_dir": "wa_dmirs/minedex",
        "phase": 3,
        "priority": "HIGH",
    },
    
    "operating_mines_gdb": {
        "name": "MINEDEX Operating Mines (GDB)",
        "file_id": 3991,
        "group": "Minerals",
        "format": "ESRI File Geodatabase",
        "output_dir": "wa_dmirs/minedex",
        "phase": 3,
        "priority": "MEDIUM",
    },
    
    "tenements_current_gdb": {
        "name": "Tenements - Current Live & Pending (GDB)",
        "file_id": 2054,
        "group": "Tenements",
        "format": "ESRI File Geodatabase",
        "output_dir": "wa_dmirs/tenements",
        "phase": 3,
        "priority": "HIGH",
    },
    
    "tenements_current_csv": {
        "name": "Tenements - Current Live & Pending (CSV)",
        "file_id": 2053,
        "group": "Tenements",
        "format": "CSV",
        "output_dir": "wa_dmirs/tenements",
        "phase": 3,
        "priority": "HIGH",
    },
    
    # PHASE 4+ (Advanced)
    "gswa_geochronology_gdb": {
        "name": "GSWA Geochronology (GDB)",
        "file_id": 1928,
        "group": "Geochronology & Isotope Geology",
        "format": "ESRI File Geodatabase",
        "output_dir": "wa_dmirs/geochronology",
        "phase": 4,
        "priority": "LOW",
    },
}

BASE_URL = "https://dasc.dmirs.wa.gov.au/download/file"


def validate_downloaded_zip(filepath):
    """Validate downloaded file is a real ZIP, not a DMIRS JSON error payload."""
    if not os.path.exists(filepath):
        return False, "file not found"

    file_size = os.path.getsize(filepath)
    if file_size == 0:
        return False, "empty file"

    try:
        with open(filepath, "rb") as handle:
            header = handle.read(2048)
    except OSError as e:
        return False, f"unable to read file: {e}"

    try:
        header_text = header.decode("utf-8").strip()
        if header_text.startswith("{"):
            payload = json.loads(header_text)
            if payload.get("ErrorMessage"):
                return False, f"DMIRS error response: {payload['ErrorMessage']}"
    except (UnicodeDecodeError, json.JSONDecodeError):
        pass

    if not zipfile.is_zipfile(filepath):
        return False, "not a valid ZIP archive"

    return True, None


def download_file(url, filepath):
    """Download a URL to filepath using curl."""
    cmd = [
        "curl",
        "-L",
        "--progress-bar",
        "-o", filepath,
        url
    ]
    subprocess.run(cmd, check=True)


def get_download_url(file_id):
    """Generate DMIRS download URL for a file ID"""
    return f"{BASE_URL}/{file_id}"


def list_datasets(phase=None, priority=None):
    """List available datasets with optional filtering"""
    print("\n🗂️  WA DMIRS Available Datasets")
    print("=" * 80)
    
    for key, dataset in sorted(DMIRS_DATASETS.items()):
        if phase and dataset.get("phase") != phase:
            continue
        if priority and dataset.get("priority") != priority:
            continue
        
        icon = {
            1: "✅",
            2: "🔄",
            3: "🎯",
            4: "🔮",
        }.get(dataset.get("phase"), "📍")
        
        print(f"\n{icon} {dataset['name']}")
        print(f"   File ID: {dataset['file_id']}")
        print(f"   Group:   {dataset['group']}")
        print(f"   Format:  {dataset['format']}")
        print(f"   Phase:   {dataset['phase']}")
        if dataset.get("priority"):
            print(f"   Priority: {dataset['priority']}")


def download_dataset(dataset_key, output_base="data/raw"):
    """Download a specific dataset"""
    if dataset_key not in DMIRS_DATASETS:
        print(f"❌ Unknown dataset: {dataset_key}")
        print("Available datasets:")
        list_datasets()
        return False
    
    dataset = DMIRS_DATASETS[dataset_key]
    file_id = dataset["file_id"]
    fallback_file_ids = dataset.get("fallback_file_ids", [])
    output_dir = os.path.join(output_base, dataset["output_dir"])
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Generate URL(s)
    candidate_file_ids = [file_id] + fallback_file_ids
    
    # Estimate filename (will be ZIP from DMIRS)
    filename = f"{dataset_key}.zip"
    filepath = os.path.join(output_dir, filename)
    
    print(f"\n📥 Downloading: {dataset['name']}")
    print(f"   File ID:  {file_id}")
    if fallback_file_ids:
        print(f"   Fallback IDs: {', '.join(str(i) for i in fallback_file_ids)}")
    print(f"   Output:   {filepath}")
    print()
    
    # Check if already downloaded
    if os.path.exists(filepath):
        is_valid, reason = validate_downloaded_zip(filepath)
        if is_valid:
            size_mb = os.path.getsize(filepath) / (1024 * 1024)
            print(f"   ✓ Already exists and verified ({size_mb:.1f} MB)")
            return True

        print(f"   ⚠️ Existing file is invalid ({reason}), re-downloading...")
        os.remove(filepath)
    
    # Download using curl
    try:
        for index, candidate_file_id in enumerate(candidate_file_ids):
            url = get_download_url(candidate_file_id)
            label = "primary" if index == 0 else f"fallback #{index}"
            print(f"   Trying {label} File ID {candidate_file_id}: {url}")

            download_file(url, filepath)

            if not os.path.exists(filepath):
                print("   ❌ Download completed but file not found")
                continue

            is_valid, reason = validate_downloaded_zip(filepath)
            if is_valid:
                size_mb = os.path.getsize(filepath) / (1024 * 1024)
                print(f"\n✅ Downloaded successfully ({size_mb:.1f} MB)")
                print(f"   Download source File ID: {candidate_file_id}")
                print(f"   Extracted to: {output_dir}/")
                return True

            print(f"   ⚠️ Download invalid for File ID {candidate_file_id} ({reason})")
            os.remove(filepath)

        print("\n❌ All candidate file IDs failed for this dataset")
        return False
            
    except subprocess.CalledProcessError as e:
        print(f"❌ Download failed: {e}")
        return False
    except FileNotFoundError:
        print("❌ curl not found. Please install curl or download manually from:")
        print(f"   {get_download_url(file_id)}")
        return False


def download_by_phase(phase, output_base="data/raw"):
    """Download all datasets for a specific phase"""
    datasets_to_download = [
        key for key, dataset in DMIRS_DATASETS.items()
        if dataset.get("phase") == phase
    ]
    
    if not datasets_to_download:
        print(f"No datasets found for phase {phase}")
        return
    
    print(f"\n📥 Downloading {len(datasets_to_download)} datasets for Phase {phase}")
    print("=" * 80)
    
    successful = 0
    failed = 0
    
    for dataset_key in sorted(datasets_to_download, 
                              key=lambda k: DMIRS_DATASETS[k].get("priority", "LOW"),
                              reverse=True):
        if download_dataset(dataset_key, output_base):
            successful += 1
        else:
            failed += 1
    
    print("\n" + "=" * 80)
    print(f"Results: {successful} successful, {failed} failed")


def show_recommended():
    """Show recommended Phase 2 datasets"""
    print("\n⭐ RECOMMENDED PHASE 2 DATASETS (Feature Engineering)")
    print("=" * 80)
    
    phase2_high = {
        k: v for k, v in DMIRS_DATASETS.items()
        if v.get("phase") == 2 and v.get("priority") == "HIGH"
    }
    
    for i, (key, dataset) in enumerate(phase2_high.items(), 1):
        print(f"\n{i}. {dataset['name']}")
        print(f"   ID: {dataset['file_id']}")
        print(f"   Use: Spatial features, geochemistry, lithology")
    
    print(f"\n\n✅ Download all with:")
    print("   python3 download_dmirs_datasets.py --phase=2")


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Download WA DMIRS datasets")
    parser.add_argument("--list", action="store_true", help="List all datasets")
    parser.add_argument("--list-phase", type=int, help="List datasets for phase N")
    parser.add_argument("--dataset", help="Download specific dataset by key")
    parser.add_argument("--phase", type=int, help="Download all datasets for phase N")
    parser.add_argument("--output", default="data/raw", help="Output base directory")
    parser.add_argument("--recommended", action="store_true", help="Show Phase 2 recommendations")
    
    args = parser.parse_args()
    
    if args.recommended:
        show_recommended()
    elif args.list or not any(vars(args).values()):
        list_datasets()
    elif args.list_phase:
        list_datasets(phase=args.list_phase)
    elif args.dataset:
        download_dataset(args.dataset, args.output)
    elif args.phase:
        download_by_phase(args.phase, args.output)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
