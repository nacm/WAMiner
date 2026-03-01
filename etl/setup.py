"""
Setup file for Dataflow worker dependencies
"""

from setuptools import setup, find_packages

setup(
    name='minerals-ai-dataflow',
    version='0.1.0',
    packages=find_packages(),
    install_requires=[
        'apache-beam[gcp]==2.54.0',
        'pandas==2.1.4',
        'geopandas==0.14.1',
        'shapely==2.0.2',
        'rasterio==1.3.9',
        'google-cloud-storage==2.10.0',
        'google-cloud-bigquery==3.13.0',
        'google-cloud-firestore==2.11.1',
        'pydantic==2.5.0',
    ],
)
