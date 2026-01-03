variable "environment" {
  description = "Environment name (dev, staging, prod)"
  type        = string
  default     = "dev"
  
  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "Environment must be one of: dev, staging, prod"
  }
}

# ============================================================================
# AWS VARIABLES
# ============================================================================

variable "aws_region" {
  description = "AWS region for resource deployment"
  type        = string
  default     = "us-east-1"
}

variable "aws_oidc_provider_arn" {
  description = "ARN of the AWS OIDC provider for GitHub Actions"
  type        = string
  default     = ""
}

# ============================================================================
# AZURE VARIABLES
# ============================================================================

variable "azure_subscription_id" {
  description = "Azure subscription ID"
  type        = string
}

variable "azure_location" {
  description = "Azure region for resource deployment"
  type        = string
  default     = "eastus"
}

# ============================================================================
# GCP VARIABLES
# ============================================================================

variable "gcp_project_id" {
  description = "GCP project ID"
  type        = string
}

variable "gcp_region" {
  description = "GCP region for resource deployment"
  type        = string
  default     = "us-central1"
}

# ============================================================================
# GITHUB ACTIONS OIDC
# ============================================================================

variable "github_org" {
  description = "GitHub organization name"
  type        = string
}

variable "github_repo" {
  description = "GitHub repository name"
  type        = string
  default     = "llm-rag-cloud-poison-sentinel"
}

# ============================================================================
# FEATURE FLAGS
# ============================================================================

variable "enable_versioning" {
  description = "Enable versioning on storage buckets"
  type        = bool
  default     = true
}

variable "enable_encryption" {
  description = "Enable encryption at rest"
  type        = bool
  default     = true
}

variable "enable_logging" {
  description = "Enable access logging for storage"
  type        = bool
  default     = true
}

variable "enable_monitoring" {
  description = "Enable Prometheus and Grafana monitoring"
  type        = bool
  default     = true
}

# ============================================================================
# MONITORING CONFIGURATION
# ============================================================================

variable "metrics_retention_days" {
  description = "Number of days to retain metrics in Prometheus"
  type        = number
  default     = 30
}

variable "grafana_admin_password" {
  description = "Grafana admin password"
  type        = string
  sensitive   = true
  default     = ""
}

# ============================================================================
# SECURITY CONFIGURATION
# ============================================================================

variable "allowed_ip_ranges" {
  description = "IP ranges allowed to access resources (CIDR notation)"
  type        = list(string)
  default     = []
}

variable "enable_guardduty" {
  description = "Enable AWS GuardDuty for threat detection"
  type        = bool
  default     = true
}

variable "enable_security_center" {
  description = "Enable Azure Security Center"
  type        = bool
  default     = true
}

variable "enable_security_command_center" {
  description = "Enable GCP Security Command Center"
  type        = bool
  default     = true
}

# ============================================================================
# COST OPTIMIZATION
# ============================================================================

variable "s3_lifecycle_transition_days" {
  description = "Days after which to transition S3 objects to Glacier"
  type        = number
  default     = 90
}

variable "blob_lifecycle_tier_cool_days" {
  description = "Days after which to tier Azure blobs to Cool storage"
  type        = number
  default     = 90
}

variable "gcs_lifecycle_nearline_days" {
  description = "Days after which to transition GCS objects to Nearline"
  type        = number
  default     = 90
}
