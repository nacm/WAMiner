.PHONY: help setup gcp-setup deploy-templates run-pipeline gcp-verify clean

# Default target
.DEFAULT_GOAL := help

help:
	@echo "🚀 Critical Minerals Targeting AI - Development Commands"
	@echo ""
	@echo "Setup & Infrastructure:"
	@echo "  make quickstart          - Quick setup with all defaults"
	@echo "  make gcp-setup          - Setup GCP infrastructure"
	@echo "  make gcp-teardown       - Remove all GCP resources (⚠️  destructive)"
	@echo ""
	@echo "Data Management:"
	@echo "  make upload-data        - Upload all local data files to GCS"
	@echo "  make list-local-data    - List local data files"
	@echo "  make list-gcs-data      - List uploaded GCS data files"
	@echo ""
	@echo "Dataflow Pipelines:"
	@echo "  make deploy-templates   - Deploy all Dataflow templates"
	@echo "  make run-ga-pipeline    - Run GA drill holes pipeline (requires --file)"
	@echo "  make view-jobs          - List active Dataflow jobs"
	@echo ""
	@echo "ML Workflow (Tensor-based):"
	@echo "  make ml-convert-gdb     - Convert .gdb files to GeoParquet"
	@echo "  make ml-create-rasters  - Generate raster stacks from GeoParquet"
	@echo "  make ml-extract-features - Extract pixel-based features"
	@echo "  make ml-train           - Train ML model on feature cube"
	@echo "  make ml-predict         - Generate prospectivity prediction maps"
	@echo "  make ml-pipeline        - Run complete ML workflow (all stages)"
	@echo ""
	@echo "Frontend Development:"
	@echo "  make frontend           - Start frontend development server"
	@echo "  make frontend-install   - Install frontend dependencies"
	@echo "  make frontend-build     - Build frontend for production"
	@echo "  make frontend-preview   - Preview production build"
	@echo ""
	@echo "Development:"
	@echo "  make install-deps       - Install all dependencies"
	@echo "  make lint               - Run code linters"
	@echo "  make format             - Format code with black/prettier"
	@echo "  make test               - Run unit tests"
	@echo ""
	@echo "Verification & Monitoring:"
	@echo "  make gcp-verify         - Verify GCP setup"
	@echo "  make bq-query          - Run sample BigQuery query"
	@echo "  make cleanup            - Clean temporary files"
	@echo ""
	@echo "Examples:"
	@echo "  make run-ga-pipeline --file=wa_drill_data.csv"
	@echo "  make upload-data"
	@echo ""

# Variables
PROJECT_ID ?= $(shell gcloud config get-value project 2>/dev/null)
REGION ?= australia-southeast1
BUCKET ?= $(PROJECT_ID)-minerals-ai-data
DATAFLOW_BUCKET ?= $(PROJECT_ID)-dataflow-templates

# Setup targets
quickstart:
	@chmod +x quickstart.sh
	@bash quickstart.sh

gcp-setup:
	@if [ -z "$(PROJECT_ID)" ]; then \
		echo "❌ GCP project not set. Run: gcloud config set project YOUR_PROJECT_ID"; \
		exit 1; \
	fi
	@echo "Setting up GCP infrastructure for project: $(PROJECT_ID)"
	@cd infrastructure && bash setup_gcp.sh

gcp-verify:
	@echo "Verifying GCP setup..."
	@echo ""
	@echo "Project: $(PROJECT_ID)"
	@gcloud config get-value project
	@echo ""
	@echo "Cloud Storage buckets:"
	@gsutil ls -p $(PROJECT_ID) 2>/dev/null || echo "No buckets found"
	@echo ""
	@echo "BigQuery datasets:"
	@bq ls --project_id=$(PROJECT_ID) 2>/dev/null || echo "No datasets found"
	@echo ""
	@echo "Service accounts:"
	@gcloud iam service-accounts list --filter="email ~ sa@" 2>/dev/null | head -5 || echo "No service accounts found"
	@echo ""

# Data Management
upload-data:
	@if [ -z "$(BUCKET)" ]; then \
		echo "❌ GCS bucket not found"; \
		exit 1; \
	fi
	@echo "Uploading local data files to GCS..."
	@if [ -d "data/raw/ga_drill_holes" ] && [ "$$(ls -A data/raw/ga_drill_holes 2>/dev/null)" ]; then \
		echo "  → Uploading GA drill holes data..."; \
		gsutil -m cp data/raw/ga_drill_holes/*.csv gs://$(BUCKET)/raw/ga_drill_holes/ 2>/dev/null || echo "  ⚠  No CSV files found in data/raw/ga_drill_holes"; \
	fi
	@echo "✓ Upload complete"

list-local-data:
	@echo "Local data files:"
	@echo ""
	@echo "GA Drill Holes:"
	@ls -lh data/raw/ga_drill_holes/*.csv 2>/dev/null || echo "  (no files)"
	@echo ""
	@echo "GSWA Faults:"
	@ls -lh data/raw/gswa_faults/* 2>/dev/null || echo "  (no files)"
	@echo ""
	@echo "Landgate Tenements:"
	@ls -lh data/raw/landgate_tenements/* 2>/dev/null || echo "  (no files)"

list-gcs-data:
	@echo "GCS data files:"
	@gsutil ls gs://$(BUCKET)/raw/** 2>/dev/null || echo "No files uploaded yet"

# Dataflow targets
install-deps:
	@echo "Installing Python dependencies..."
	@pip install -q -r etl/requirements.txt
	@echo "✓ Dependencies installed"

deploy-templates:
	@if [ -z "$(BUCKET)" ]; then \
		echo "❌ GCS bucket not found"; \
		exit 1; \
	fi
	@echo "Deploying Dataflow templates to $(BUCKET)..."
	@cd etl && python deploy_templates.py \
		--project=$(PROJECT_ID) \
		--region=$(REGION) \
		--gcs-bucket=gs://$(BUCKET)

run-ga-pipeline:
	@if [ -z "$(file)" ]; then \
		echo "❌ --file parameter required"; \
		echo "Usage: make run-ga-pipeline --file=your_data.csv"; \
		echo "Note: File should be in data/raw/ga_drill_holes/"; \
		exit 1; \
	fi
	@if [ ! -f "data/raw/ga_drill_holes/$(file)" ]; then \
		echo "❌ File not found: data/raw/ga_drill_holes/$(file)"; \
		exit 1; \
	fi
	@echo "Uploading $(file) to GCS..."
	@gsutil cp data/raw/ga_drill_holes/$(file) gs://$(BUCKET)/raw/ga_drill_holes/
	@echo "Running GA Drill Holes pipeline..."
	@cd etl && python -m pipelines.01_ga_drill_holes \
		--input=gs://$(BUCKET)/raw/ga_drill_holes/$(file) \
		--output=$(PROJECT_ID):raw_data.ga_drill_holes \
		--project=$(PROJECT_ID) \
		--region=$(REGION) \
		--staging-location=gs://$(DATAFLOW_BUCKET)/staging \
		--temp-location=gs://$(DATAFLOW_BUCKET)/temp

view-jobs:
	@echo "Active Dataflow jobs:"
	@gcloud dataflow jobs list --region=$(REGION) --limit=10

# Frontend targets
frontend:
	@cd frontend && bash start.sh

frontend-install:
	@echo "Installing frontend dependencies..."
	@cd frontend && npm install
	@echo "✓ Frontend dependencies installed"

frontend-build:
	@echo "Building frontend for production..."
	@cd frontend && npm run build
	@echo "✓ Frontend built successfully (see frontend/dist/)"

frontend-preview:
	@echo "Starting production preview server..."
	@cd frontend && npm run preview

# Development targets
lint:
	@echo "Linting Python code..."
	@python -m pylint etl/pipelines/*.py etl/base.py 2>/dev/null || echo "Install pylint: pip install pylint"
	@echo "✓ Linting complete"

format:
	@echo "Formatting Python code..."
	@python -m black etl/ --line-length=100 2>/dev/null || echo "Install black: pip install black"
	@echo "✓ Formatting complete"

test:
	@echo "Running tests..."
	@python -m pytest tests/ -v 2>/dev/null || echo "Install pytest: pip install pytest"

# BigQuery targets
bq-query:
	@echo "Sample BigQuery query:"
	@bq query --use_legacy_sql=false \
		"SELECT COUNT(*) as record_count FROM raw_data.ga_drill_holes;" \
		--project_id=$(PROJECT_ID)

bq-schema:
	@echo "GA Drill Holes table schema:"
	@bq show --schema raw_data.ga_drill_holes --project_id=$(PROJECT_ID) | jq .

# Cleanup
cleanup:
	@echo "Cleaning temporary files..."
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name ".terraform" -exec rm -rf {} + 2>/dev/null || true
	@rm -f .env.gcp 2>/dev/null || true
	@echo "✓ Cleanup complete"

# Destructive target
gcp-teardown:
	@echo "⚠️  WARNING: This will delete all GCP resources for $(PROJECT_ID)"
	@read -p "Type 'DELETE' to confirm: " confirm && \
	if [ "$$confirm" = "DELETE" ]; then \
		echo "Deleting resources..."; \
		gsutil -m rm -r gs://$(BUCKET) 2>/dev/null || true; \
		gsutil -m rm -r gs://$(DATAFLOW_BUCKET) 2>/dev/null || true; \
		bq rm -r -d $(PROJECT_ID):raw_data 2>/dev/null || true; \
		bq rm -r -d $(PROJECT_ID):feature_store 2>/dev/null || true; \
		bq rm -r -d $(PROJECT_ID):ml_models 2>/dev/null || true; \
		echo "✓ Resources deleted"; \
	else \
		echo "Cancelled."; \
	fi

# Info
info:
	@echo "PROJECT_ID: $(PROJECT_ID)"
	@echo "REGION: $(REGION)"
	@echo "BUCKET: $(BUCKET)"
	@echo "DATAFLOW_BUCKET: $(DATAFLOW_BUCKET)"

# ML Workflow targets
RAW_DATA_DIR ?= data/raw/wa_dmirs
PARQUET_DIR ?= data/processed/parquet
RASTER_DIR ?= data/processed/rasters
FEATURES_PATH ?= data/processed/features.zarr
MODEL_DIR ?= models/prospectivity_v1

ml-convert-gdb:
	@echo "Converting GDB files to GeoParquet..."
	@python convert_gdb_to_geoparquet.py --base-dir $(RAW_DATA_DIR)
	@echo "✓ GeoParquet files created in $(RAW_DATA_DIR)"

ml-create-rasters:
	@echo "Creating raster stacks from GeoParquet..."
	@mkdir -p $(RASTER_DIR)
	@python create_raster_stacks.py \
		--input-dir $(PARQUET_DIR) \
		--output-dir $(RASTER_DIR) \
		--bounds 115.0 -35.0 129.0 -13.5 \
		--resolution 0.001
	@echo "✓ Raster stacks created in $(RASTER_DIR)"

ml-extract-features:
	@echo "Extracting pixel-based features..."
	@python extract_features.py \
		--raster-dir $(RASTER_DIR) \
		--output $(FEATURES_PATH) \
		--add-spatial \
		--add-windows
	@echo "✓ Features extracted to $(FEATURES_PATH)"

ml-train:
	@if [ ! -f "data/processed/labels.npz" ]; then \
		echo "❌ Labels file not found: data/processed/labels.npz"; \
		echo "Create labels from drill hole data first"; \
		exit 1; \
	fi
	@echo "Training ML model..."
	@mkdir -p $(MODEL_DIR)
	@python train_model.py \
		--features $(FEATURES_PATH) \
		--labels data/processed/labels.npz \
		--model xgboost \
		--output $(MODEL_DIR) \
		--sample-negative 10.0
	@echo "✓ Model trained and saved to $(MODEL_DIR)"

ml-predict:
	@if [ ! -f "$(MODEL_DIR)/xgboost_model.json" ] && [ ! -f "$(MODEL_DIR)/random_forest_model.pkl" ]; then \
		echo "❌ Trained model not found in $(MODEL_DIR)"; \
		echo "Train model first with: make ml-train"; \
		exit 1; \
	fi
	@echo "Generating prospectivity predictions..."
	@python predict_prospectivity.py \
		--features $(FEATURES_PATH) \
		--model $(MODEL_DIR)/xgboost_model.json \
		--scaler $(MODEL_DIR)/scaler.pkl \
		--output-tif data/processed/prospectivity.tif \
		--output-geojson frontend/public/local-data/prospectivity_heatmap.geojson \
		--output-gridded data/processed/prospectivity_gridded.geojson \
		--threshold 0.3 \
		--sample-rate 10
	@mkdir -p frontend/public/local-data
	@cp data/processed/prospectivity_gridded.geojson frontend/public/local-data/prospectivity_gridded.geojson
	@echo "✓ Predictions generated and saved to frontend/public/local-data/"

ml-pipeline: ml-convert-gdb ml-create-rasters ml-extract-features ml-train ml-predict
	@echo "✓ Complete ML pipeline finished with predictions"

ml-clean:
	@echo "Cleaning ML intermediate files..."
	@rm -rf $(PARQUET_DIR) $(RASTER_DIR) $(FEATURES_PATH)
	@echo "✓ ML intermediate files cleaned"
