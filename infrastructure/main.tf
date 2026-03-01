terraform {
  required_version = ">= 1.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

# Enable required APIs
resource "google_project_service" "dataflow" {
  service = "dataflow.googleapis.com"
}

resource "google_project_service" "bigquery" {
  service = "bigquery.googleapis.com"
}

resource "google_project_service" "storage" {
  service = "storage-api.googleapis.com"
}

resource "google_project_service" "aiplatform" {
  service = "aiplatform.googleapis.com"
}

resource "google_project_service" "run" {
  service = "run.googleapis.com"
}

resource "google_project_service" "firestore" {
  service = "firestore.googleapis.com"
}

# Primary data storage bucket
resource "google_storage_bucket" "data_bucket" {
  name          = "${var.project_id}-minerals-ai-data"
  location      = var.region
  force_destroy = false

  uniform_bucket_level_access = true

  versioning {
    enabled = true
  }

  labels = {
    environment = var.environment
    project     = "critical-minerals-ai"
  }

  depends_on = [google_project_service.storage]
}

# Dataflow templates bucket
resource "google_storage_bucket" "dataflow_bucket" {
  name          = "${var.project_id}-dataflow-templates"
  location      = var.region
  force_destroy = false

  uniform_bucket_level_access = true

  labels = {
    environment = var.environment
    project     = "critical-minerals-ai"
  }

  depends_on = [google_project_service.storage]
}

# Create bucket directories (objects with trailing slash)
resource "google_storage_bucket_object" "raw_ga_drill_holes" {
  name       = "raw/ga_drill_holes/.keep"
  bucket     = google_storage_bucket.data_bucket.name
  content    = ""
}

resource "google_storage_bucket_object" "raw_gswa" {
  name       = "raw/gswa_faults/.keep"
  bucket     = google_storage_bucket.data_bucket.name
  content    = ""
}

resource "google_storage_bucket_object" "raw_geophysical" {
  name       = "raw/geophysical/.keep"
  bucket     = google_storage_bucket.data_bucket.name
  content    = ""
}

resource "google_storage_bucket_object" "raw_landgate" {
  name       = "raw/landgate_tenements/.keep"
  bucket     = google_storage_bucket.data_bucket.name
  content    = ""
}

resource "google_storage_bucket_object" "raw_sentinel2" {
  name       = "raw/sentinel2/.keep"
  bucket     = google_storage_bucket.data_bucket.name
  content    = ""
}

resource "google_storage_bucket_object" "processed_features" {
  name       = "processed/features/.keep"
  bucket     = google_storage_bucket.data_bucket.name
  content    = ""
}

resource "google_storage_bucket_object" "processed_models" {
  name       = "processed/models/.keep"
  bucket     = google_storage_bucket.data_bucket.name
  content    = ""
}

# BigQuery datasets
resource "google_bigquery_dataset" "raw_data" {
  dataset_id    = "raw_data"
  friendly_name = "Raw Data"
  description   = "Raw data from external sources"
  location      = var.region

  access {
    role          = "OWNER"
    user_by_email = google_service_account.dataflow.email
  }

  depends_on = [google_project_service.bigquery]
}

resource "google_bigquery_dataset" "feature_store" {
  dataset_id    = "feature_store"
  friendly_name = "Feature Store"
  description   = "Feature store with engineered features"
  location      = var.region

  access {
    role          = "OWNER"
    user_by_email = google_service_account.dataflow.email
  }

  depends_on = [google_project_service.bigquery]
}

resource "google_bigquery_dataset" "ml_models" {
  dataset_id    = "ml_models"
  friendly_name = "ML Models"
  description   = "ML models and predictions"
  location      = var.region

  access {
    role          = "OWNER"
    user_by_email = google_service_account.cloudrun.email
  }

  depends_on = [google_project_service.bigquery]
}

# Service accounts
resource "google_service_account" "dataflow" {
  account_id   = "dataflow-sa"
  display_name = "Dataflow Pipeline Service Account"
}

resource "google_service_account" "cloudrun" {
  account_id   = "cloudrun-sa"
  display_name = "Cloud Run API Service Account"
}

# IAM roles for Dataflow
resource "google_project_iam_member" "dataflow_worker" {
  project = var.project_id
  role    = "roles/dataflow.worker"
  member  = "serviceAccount:${google_service_account.dataflow.email}"
}

resource "google_project_iam_member" "dataflow_storage" {
  project = var.project_id
  role    = "roles/storage.objectAdmin"
  member  = "serviceAccount:${google_service_account.dataflow.email}"
}

resource "google_project_iam_member" "dataflow_bigquery" {
  project = var.project_id
  role    = "roles/bigquery.dataEditor"
  member  = "serviceAccount:${google_service_account.dataflow.email}"
}

# IAM roles for Cloud Run
resource "google_project_iam_member" "cloudrun_bigquery" {
  project = var.project_id
  role    = "roles/bigquery.dataViewer"
  member  = "serviceAccount:${google_service_account.cloudrun.email}"
}

resource "google_project_iam_member" "cloudrun_storage" {
  project = var.project_id
  role    = "roles/storage.objectViewer"
  member  = "serviceAccount:${google_service_account.cloudrun.email}"
}

# Artifact Registry for Docker images
resource "google_artifact_registry_repository" "docker" {
  location      = var.region
  repository_id = "minerals-ai"
  description   = "Docker images for Critical Minerals AI"
  format        = "DOCKER"

  depends_on = [google_project_service.storage]
}

# Firestore database
resource "google_firestore_database" "database" {
  project     = var.project_id
  name        = "(default)"
  location_id = var.firestore_region
  type        = "FIRESTORE_NATIVE"

  depends_on = [google_project_service.firestore]
}

# Outputs
output "project_id" {
  value = var.project_id
}

output "region" {
  value = var.region
}

output "data_bucket" {
  value = google_storage_bucket.data_bucket.name
}

output "dataflow_bucket" {
  value = google_storage_bucket.dataflow_bucket.name
}

output "dataflow_service_account" {
  value = google_service_account.dataflow.email
}

output "cloudrun_service_account" {
  value = google_service_account.cloudrun.email
}

output "artifact_registry" {
  value = google_artifact_registry_repository.docker.repository_format
}
