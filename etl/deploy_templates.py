#!/usr/bin/env python3
"""
Deploy Dataflow pipeline templates to Google Cloud
Usage: python deploy_templates.py --project=PROJECT_ID --region=REGION
"""

import argparse
import os
import subprocess
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def deploy_template(
    template_path: str,
    template_name: str,
    project: str,
    region: str,
    staging_location: str,
    temp_location: str,
):
    """Deploy a single Dataflow template"""
    
    logger.info(f"Deploying template: {template_name}")
    
    cmd = [
        'python',
        template_path,
        f'--project={project}',
        f'--region={region}',
        f'--staging-location={staging_location}',
        f'--temp-location={temp_location}',
        '--setup_file=./setup.py',  # For dependency installation
    ]
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        logger.info(f"✓ Template {template_name} deployed successfully")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"✗ Failed to deploy {template_name}")
        logger.error(e.stderr)
        return False


def main():
    parser = argparse.ArgumentParser(description='Deploy Dataflow templates')
    parser.add_argument('--project', required=True, help='GCP Project ID')
    parser.add_argument('--region', default='australia-southeast1', help='GCP Region')
    parser.add_argument('--gcs-bucket', required=True, help='GCS bucket for staging (gs://bucket-name)')
    parser.add_argument('--templates', nargs='+', help='Templates to deploy (default: all)')
    
    args = parser.parse_args()
    
    project = args.project
    region = args.region
    gcs_bucket = args.gcs_bucket
    
    staging_location = f"{gcs_bucket}/dataflow/staging"
    temp_location = f"{gcs_bucket}/dataflow/temp"
    
    logger.info(f"Deploying Dataflow templates")
    logger.info(f"  Project: {project}")
    logger.info(f"  Region: {region}")
    logger.info(f"  Staging: {staging_location}")
    logger.info(f"  Temp: {temp_location}")
    
    # Get pipeline directory
    pipeline_dir = Path(__file__).parent / 'pipelines'
    
    # Find all pipeline templates
    templates = []
    for py_file in sorted(pipeline_dir.glob('*.py')):
        if not py_file.name.startswith('__'):
            templates.append(py_file)
    
    logger.info(f"Found {len(templates)} templates to deploy")
    
    # Deploy templates
    deployed = 0
    failed = 0
    
    for template_path in templates:
        template_name = template_path.stem
        if args.templates and template_name not in args.templates:
            logger.info(f"Skipping {template_name}")
            continue
        
        if deploy_template(
            str(template_path),
            template_name,
            project,
            region,
            staging_location,
            temp_location,
        ):
            deployed += 1
        else:
            failed += 1
    
    logger.info(f"\nDeployment summary:")
    logger.info(f"  Deployed: {deployed}")
    logger.info(f"  Failed: {failed}")
    
    if failed > 0:
        exit(1)


if __name__ == '__main__':
    main()
