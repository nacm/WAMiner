#!/usr/bin/env python3
"""Analyze ESRI geodatabase structure"""

import os
import sys

gdb_path = "data/raw/ga_drill_holes/MINERAL_Expl_Drillholes_Openfile_GDA2020_GDB/ESRI/GEODATABASE/MINERAL_Expl_Drillholes_Openfile.gdb"

print("📦 ESRI Geodatabase Analysis")
print("=" * 70)
print(f"Path: {gdb_path}")
print(f"Exists: {os.path.exists(gdb_path)}")
print(f"Is directory: {os.path.isdir(gdb_path)}")
print()

if os.path.isdir(gdb_path):
    print("📂 Directory Structure:")
    print("-" * 70)
    
    total_files = 0
    total_size = 0
    
    for root, dirs, files in os.walk(gdb_path):
        level = root.replace(gdb_path, '').count(os.sep)
        indent = '  ' * level
        rel_path = os.path.relpath(root, gdb_path)
        if rel_path == '.':
            print(f"MINERAL_Expl_Drillholes_Openfile.gdb/")
        else:
            print(f"{indent}{os.path.basename(root)}/")
        
        subindent = '  ' * (level + 1)
        
        # Show files
        for file in sorted(files)[:5]:
            path = os.path.join(root, file)
            size = os.path.getsize(path)
            total_size += size
            total_files += 1
            size_str = f"{size:,} bytes" if size < 1024*1024 else f"{size/(1024*1024):.1f} MB"
            print(f"{subindent}├─ {file} ({size_str})")
        
        if len(files) > 5:
            print(f"{subindent}├─ ... and {len(files) - 5} more files")
            total_files += len(files) - 5
            for file in files[5:]:
                path = os.path.join(root, file)
                total_size += os.path.getsize(path)

print()
print("=" * 70)
print("📊 File Type Summary:")
print("-" * 70)

file_types = {}
total_all_files = 0

for root, dirs, files in os.walk(gdb_path):
    for file in files:
        total_all_files += 1
        ext = os.path.splitext(file)[1] or '(no extension)'
        file_types[ext] = file_types.get(ext, 0) + 1

for ext, count in sorted(file_types.items(), key=lambda x: -x[1]):
    print(f"  {ext:20} : {count:3} files")

print()
print(f"Total files in geodatabase: {total_all_files}")

# Try to detect what type of data this is
print()
print("=" * 70)
print("📋 Data Content Analysis:")
print("-" * 70)

if os.path.exists(os.path.join(gdb_path, "gdb")):
    print("✓ Valid ESRI Geodatabase (contains 'gdb' metadata file)")

# Look for specific tables
gdbtable_files = []
for root, dirs, files in os.walk(gdb_path):
    for file in files:
        if file.endswith('.gdbtable'):
            gdbtable_files.append(file)

if gdbtable_files:
    print(f"✓ Contains {len(gdbtable_files)} data tables (.gdbtable files)")

# Look for spatial data
spx_files = []
for root, dirs, files in os.walk(gdb_path):
    for file in files:
        if file.endswith('.spx'):
            spx_files.append(file)

if spx_files:
    print(f"✓ Contains spatial indexes (.spx files) - indicates spatial data")

print()
print("=" * 70)
print("⚠️  Next Steps:")
print("-" * 70)
print("1. Install geopandas to read the geodatabase:")
print("   pip install geopandas fiona")
print()
print("2. Extract data to CSV for pipeline processing:")
print("   python extract_gdb_to_csv.py")
print()
print("3. Upload extracted CSV to GCS and run pipeline:")
print("   make run-ga-pipeline --file=extracted_drillholes.csv")
