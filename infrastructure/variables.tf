variable "project_id" {
  description = "GCP Project ID"
  type        = string
}

variable "region" {
  description = "GCP region"
  type        = string
  default     = "australia-southeast1"
}

variable "firestore_region" {
  description = "Firestore region"
  type        = string
  default     = "australia-southeast1"
}

variable "environment" {
  description = "Environment name"
  type        = string
  default     = "dev"
}
