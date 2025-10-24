# BuildSafe Copilot Infrastructure
# Terraform configuration for Google Cloud Platform resources

terraform {
  required_version = ">= 1.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
}

# Variables
variable "project_id" {
  description = "GCP Project ID"
  type        = string
}

variable "region" {
  description = "GCP Region"
  type        = string
  default     = "us-central1"
}

variable "environment" {
  description = "Environment name"
  type        = string
  default     = "dev"
}

# Provider configuration
provider "google" {
  project = var.project_id
  region  = var.region
}

# Enable required APIs
resource "google_project_service" "required_apis" {
  for_each = toset([
    "run.googleapis.com",
    "aiplatform.googleapis.com",
    "storage.googleapis.com",
    "secretmanager.googleapis.com",
    "cloudbuild.googleapis.com"
  ])
  
  service = each.value
  disable_on_destroy = false
}

# Service Account for BuildSafe Copilot
resource "google_service_account" "buildsafe_copilot" {
  account_id   = "buildsafe-copilot-sa"
  display_name = "BuildSafe Copilot Service Account"
  description  = "Service account for BuildSafe Copilot application"
}

# IAM roles for the service account
resource "google_project_iam_member" "buildsafe_copilot_roles" {
  for_each = toset([
    "roles/aiplatform.user",
    "roles/storage.objectAdmin",
    "roles/secretmanager.secretAccessor",
    "roles/run.invoker"
  ])
  
  project = var.project_id
  role    = each.value
  member  = "serviceAccount:${google_service_account.buildsafe_copilot.email}"
}

# Cloud Storage bucket for artifacts
resource "google_storage_bucket" "buildsafe_artifacts" {
  name          = "${var.project_id}-buildsafe-artifacts"
  location      = var.region
  force_destroy = true
  
  uniform_bucket_level_access = true
  
  lifecycle_rule {
    condition {
      age = 30
    }
    action {
      type = "Delete"
    }
  }
  
  cors {
    origin          = ["*"]
    method          = ["GET", "HEAD", "PUT", "POST", "DELETE"]
    response_header = ["*"]
    max_age_seconds = 3600
  }
}

# Secret Manager secrets
resource "google_secret_manager_secret" "elastic_endpoint" {
  secret_id = "elastic-endpoint"
  
  replication {
    auto {}
  }
}

resource "google_secret_manager_secret" "elastic_api_key" {
  secret_id = "elastic-api-key"
  
  replication {
    auto {}
  }
}

resource "google_secret_manager_secret" "elastic_cloud_id" {
  secret_id = "elastic-cloud-id"
  
  replication {
    auto {}
  }
}

# Cloud Run service for backend
resource "google_cloud_run_v2_service" "buildsafe_backend" {
  name     = "buildsafe-backend"
  location = var.region
  
  template {
    service_account = google_service_account.buildsafe_copilot.email
    
    containers {
      image = "gcr.io/${var.project_id}/buildsafe-backend:latest"
      
      ports {
        container_port = 8080
      }
      
      env {
        name  = "GCP_PROJECT_ID"
        value = var.project_id
      }
      
      env {
        name  = "GCP_LOCATION"
        value = var.region
      }
      
      env {
        name  = "VERTEX_LOCATION"
        value = var.region
      }
      
      env {
        name  = "GCS_BUCKET"
        value = google_storage_bucket.buildsafe_artifacts.name
      }
      
      env {
        name = "ELASTIC_ENDPOINT"
        value_source {
          secret_key_ref {
            secret  = google_secret_manager_secret.elastic_endpoint.secret_id
            version = "latest"
          }
        }
      }
      
      env {
        name = "ELASTIC_API_KEY"
        value_source {
          secret_key_ref {
            secret  = google_secret_manager_secret.elastic_api_key.secret_id
            version = "latest"
          }
        }
      }
      
      env {
        name = "ELASTIC_CLOUD_ID"
        value_source {
          secret_key_ref {
            secret  = google_secret_manager_secret.elastic_cloud_id.secret_id
            version = "latest"
          }
        }
      }
      
      resources {
        limits = {
          cpu    = "2"
          memory = "4Gi"
        }
      }
    }
    
    scaling {
      min_instance_count = 0
      max_instance_count = 10
    }
  }
  
  depends_on = [google_project_service.required_apis]
}

# Cloud Run service for frontend
resource "google_cloud_run_v2_service" "buildsafe_frontend" {
  name     = "buildsafe-frontend"
  location = var.region
  
  template {
    containers {
      image = "gcr.io/${var.project_id}/buildsafe-frontend:latest"
      
      ports {
        container_port = 3000
      }
      
      env {
        name  = "NEXT_PUBLIC_BACKEND_URL"
        value = google_cloud_run_v2_service.buildsafe_backend.uri
      }
      
      resources {
        limits = {
          cpu    = "1"
          memory = "2Gi"
        }
      }
    }
    
    scaling {
      min_instance_count = 0
      max_instance_count = 5
    }
  }
  
  depends_on = [google_project_service.required_apis]
}

# IAM policy for Cloud Run services
resource "google_cloud_run_service_iam_policy" "buildsafe_backend_policy" {
  location = google_cloud_run_v2_service.buildsafe_backend.location
  service  = google_cloud_run_v2_service.buildsafe_backend.name
  
  policy_data = data.google_iam_policy.buildsafe_backend_policy.policy_data
}

data "google_iam_policy" "buildsafe_backend_policy" {
  binding {
    role = "roles/run.invoker"
    members = [
      "allUsers",
    ]
  }
}

resource "google_cloud_run_service_iam_policy" "buildsafe_frontend_policy" {
  location = google_cloud_run_v2_service.buildsafe_frontend.location
  service  = google_cloud_run_v2_service.buildsafe_frontend.name
  
  policy_data = data.google_iam_policy.buildsafe_frontend_policy.policy_data
}

data "google_iam_policy" "buildsafe_frontend_policy" {
  binding {
    role = "roles/run.invoker"
    members = [
      "allUsers",
    ]
  }
}

# Outputs
output "backend_url" {
  description = "Backend service URL"
  value       = google_cloud_run_v2_service.buildsafe_backend.uri
}

output "frontend_url" {
  description = "Frontend service URL"
  value       = google_cloud_run_v2_service.buildsafe_frontend.uri
}

output "storage_bucket" {
  description = "Storage bucket name"
  value       = google_storage_bucket.buildsafe_artifacts.name
}

output "service_account_email" {
  description = "Service account email"
  value       = google_service_account.buildsafe_copilot.email
}

# Generate .env file for local development
resource "local_file" "env_file" {
  content = templatefile("${path.module}/templates/env.tpl", {
    project_id                = var.project_id
    region                   = var.region
    backend_url              = google_cloud_run_v2_service.buildsafe_backend.uri
    frontend_url             = google_cloud_run_v2_service.buildsafe_frontend.uri
    storage_bucket           = google_storage_bucket.buildsafe_artifacts.name
    service_account_email    = google_service_account.buildsafe_copilot.email
  })
  
  filename = "${path.module}/../.env.terraform"
}









