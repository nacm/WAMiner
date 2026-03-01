"""
Base Dataflow pipeline template for Critical Minerals AI
Provides common utilities for all ETL pipelines
"""

import logging
from typing import Dict, Any
import apache_beam as beam
from apache_beam.options.pipeline_options import PipelineOptions


class LogDoFn(beam.DoFn):
    """Simple DoFn to log pipeline elements"""
    def __init__(self, prefix: str = ""):
        self.prefix = prefix

    def process(self, element):
        logging.info(f"{self.prefix}: {element}")
        yield element


class FilterEmptyFn(beam.DoFn):
    """Filter out None and empty elements"""
    def process(self, element):
        if element is not None:
            yield element


class DataValidationFn(beam.DoFn):
    """Validate data structure and required fields"""
    def __init__(self, required_fields: list):
        self.required_fields = required_fields

    def process(self, element: Dict[str, Any]):
        try:
            for field in self.required_fields:
                if field not in element or element[field] is None:
                    logging.warning(f"Missing required field '{field}' in record: {element}")
                    return  # Skip this element
            yield element
        except Exception as e:
            logging.error(f"Validation error: {e}")


class NormalizeCoordinatesFn(beam.DoFn):
    """Normalize coordinates to standard format (WGS84)"""
    def process(self, element: Dict[str, Any]):
        try:
            # Ensure coordinates are floats in valid ranges
            if 'latitude' in element and 'longitude' in element:
                lat = float(element['latitude'])
                lon = float(element['longitude'])
                
                if -90 <= lat <= 90 and -180 <= lon <= 180:
                    element['latitude'] = lat
                    element['longitude'] = lon
                    yield element
                else:
                    logging.warning(f"Invalid coordinates: {element}")
            else:
                yield element
        except Exception as e:
            logging.error(f"Coordinate normalization error: {e}")


class DedupFn(beam.DoFn):
    """Deduplicate records based on key field"""
    def __init__(self, key_field: str):
        self.key_field = key_field
        self.seen = set()

    def process(self, element: Dict[str, Any]):
        key = element.get(self.key_field)
        if key not in self.seen:
            self.seen.add(key)
            yield element


def create_pipeline_options(
    project: str,
    region: str,
    staging_location: str,
    temp_location: str,
    job_name: str,
    service_account_email: str = None,
    worker_machine_type: str = "n1-standard-4",
    num_workers: int = 10,
) -> PipelineOptions:
    """Create standard Dataflow pipeline options"""
    
    options = PipelineOptions(
        project=project,
        region=region,
        staging_location=staging_location,
        temp_location=temp_location,
        job_name=job_name,
        runner='DataflowRunner',
        autoscaling_algorithm='THROUGHPUT_BASED',
        max_num_workers=num_workers,
        machine_type=worker_machine_type,
        disk_size_gb=100,
        network='default',
        subnetwork='regions/{}/subnetworks/default'.format(region),
    )
    
    if service_account_email:
        options.view_as(PipelineOptions).service_account_email = service_account_email
    
    return options
