"""
Dataflow pipeline to ingest and process GA Drill Hole CSV data
Phase 1 MVP - Week 2
"""

import argparse
import logging
import json
from typing import Dict, Any
import apache_beam as beam
from apache_beam.options.pipeline_options import PipelineOptions
from apache_beam.io import ReadFromText, WriteToText, WriteToBigQuery
from base import (
    create_pipeline_options,
    FilterEmptyFn,
    DataValidationFn,
    NormalizeCoordinatesFn,
    LogDoFn,
)


class ParseCSVFn(beam.DoFn):
    """Parse CSV line into dictionary"""
    def __init__(self, headers: list):
        self.headers = headers

    def process(self, line: str):
        try:
            values = line.strip().split(',')
            if len(values) == len(self.headers):
                record = dict(zip(self.headers, values))
                yield record
        except Exception as e:
            logging.error(f"CSV parsing error: {e}")


class FilterLithiumAssaysFn(beam.DoFn):
    """Filter drill holes for lithium assays > 0"""
    def process(self, element: Dict[str, Any]):
        try:
            if 'Li_ppm' in element or 'Li2O_percent' in element:
                li_value = element.get('Li_ppm') or element.get('Li2O_percent')
                if li_value and float(li_value) > 0:
                    yield element
        except (ValueError, TypeError) as e:
            logging.debug(f"Skipping record: {e}")


class ComputeIntervalLengthFn(beam.DoFn):
    """Compute sample interval length from depth measurements"""
    def process(self, element: Dict[str, Any]):
        try:
            depth_from = float(element.get('depth_from', 0))
            depth_to = float(element.get('depth_to', 0))
            
            if depth_to > depth_from:
                element['interval_length'] = depth_to - depth_from
            else:
                element['interval_length'] = 0
                
            yield element
        except (ValueError, TypeError) as e:
            logging.error(f"Interval computation error: {e}")


class NormalizeAssaysFn(beam.DoFn):
    """Normalize assay values to consistent units (ppm)"""
    def process(self, element: Dict[str, Any]):
        try:
            # Convert Li2O % to Li ppm (Li2O = 1.8129 * Li)
            if 'Li2O_percent' in element and element['Li2O_percent']:
                li_ppm = float(element['Li2O_percent']) * 10000 / 1.8129
                element['Li_ppm'] = li_ppm
            
            if 'Li_ppm' in element:
                element['Li_ppm'] = float(element['Li_ppm'])
            
            yield element
        except (ValueError, TypeError) as e:
            logging.error(f"Assay normalization error: {e}")


def run_pipeline(
    input_csv: str,
    output_bigquery_table: str,
    project: str,
    region: str,
    staging_location: str,
    temp_location: str,
    service_account: str = None,
):
    """Run the GA Drill Holes Dataflow pipeline"""
    
    # Define table schema for BigQuery
    table_schema = {
        'fields': [
            {'name': 'hole_id', 'type': 'STRING', 'mode': 'REQUIRED'},
            {'name': 'latitude', 'type': 'FLOAT64', 'mode': 'REQUIRED'},
            {'name': 'longitude', 'type': 'FLOAT64', 'mode': 'REQUIRED'},
            {'name': 'depth_from', 'type': 'FLOAT64', 'mode': 'NULLABLE'},
            {'name': 'depth_to', 'type': 'FLOAT64', 'mode': 'NULLABLE'},
            {'name': 'interval_length', 'type': 'FLOAT64', 'mode': 'NULLABLE'},
            {'name': 'Li_ppm', 'type': 'FLOAT64', 'mode': 'NULLABLE'},
            {'name': 'Li2O_percent', 'type': 'FLOAT64', 'mode': 'NULLABLE'},
            {'name': 'lithology', 'type': 'STRING', 'mode': 'NULLABLE'},
            {'name': 'alteration', 'type': 'STRING', 'mode': 'NULLABLE'},
            {'name': 'company', 'type': 'STRING', 'mode': 'NULLABLE'},
            {'name': 'state', 'type': 'STRING', 'mode': 'NULLABLE'},
            {'name': 'ingestion_timestamp', 'type': 'TIMESTAMP', 'mode': 'REQUIRED'},
        ]
    }
    
    # Create pipeline options
    options = create_pipeline_options(
        project=project,
        region=region,
        staging_location=staging_location,
        temp_location=temp_location,
        job_name='ga-drill-holes-ingest',
        service_account_email=service_account,
    )
    
    # Build pipeline
    with beam.Pipeline(options=options) as p:
        (
            p
            | 'ReadCSV' >> ReadFromText(input_csv, skip_header_lines=1)
            | 'ParseCSV' >> beam.ParDo(
                ParseCSVFn(headers=[
                    'hole_id', 'latitude', 'longitude', 'depth_from', 'depth_to',
                    'Li_ppm', 'Li2O_percent', 'lithology', 'alteration',
                    'company', 'state'
                ])
            )
            | 'FilterEmpty' >> beam.ParDo(FilterEmptyFn())
            | 'ValidateData' >> beam.ParDo(
                DataValidationFn(required_fields=['hole_id', 'latitude', 'longitude'])
            )
            | 'NormalizeCoordinates' >> beam.ParDo(NormalizeCoordinatesFn())
            | 'FilterLithiumAssays' >> beam.ParDo(FilterLithiumAssaysFn())
            | 'ComputeIntervalLength' >> beam.ParDo(ComputeIntervalLengthFn())
            | 'NormalizeAssays' >> beam.ParDo(NormalizeAssaysFn())
            | 'AddTimestamp' >> beam.Map(
                lambda x: {**x, 'ingestion_timestamp': beam.utils.timestamp.get_timestamp()}
            )
            | 'LogRecords' >> beam.ParDo(LogDoFn('Processed records'))
            | 'WriteToBigQuery' >> WriteToBigQuery(
                table=output_bigquery_table,
                schema=table_schema,
                create_disposition=beam.io.BigQueryDisposition.CREATE_IF_NEEDED,
                write_disposition=beam.io.BigQueryDisposition.WRITE_APPEND,
            )
        )


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', required=True, help='Input CSV file (GCS path)')
    parser.add_argument('--output', required=True, help='Output BigQuery table (project:dataset.table)')
    parser.add_argument('--project', required=True, help='GCP Project ID')
    parser.add_argument('--region', default='australia-southeast1', help='GCP Region')
    parser.add_argument('--staging-location', required=True, help='Staging location (GCS path)')
    parser.add_argument('--temp-location', required=True, help='Temp location (GCS path)')
    parser.add_argument('--service-account', help='Service account email')

    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO)

    run_pipeline(
        input_csv=args.input,
        output_bigquery_table=args.output,
        project=args.project,
        region=args.region,
        staging_location=args.staging_location,
        temp_location=args.temp_location,
        service_account=args.service_account,
    )
