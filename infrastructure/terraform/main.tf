terraform {
  required_version = ">= 1.5.0"
  
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.0"
    }
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }

  backend "s3" {
    # Dynamically configured via backend.hcl
  }
}

# ============================================================================
# PROVIDERS - Multi-Cloud Configuration
# ============================================================================

provider "aws" {
  region = var.aws_region
  
  default_tags {
    tags = {
      Project     = "LLM-RAG-Poison-Sentinel"
      Environment = var.environment
      ManagedBy   = "Terraform"
      SecurityLevel = "High"
    }
  }
}

provider "azurerm" {
  features {
    resource_group {
      prevent_deletion_if_contains_resources = true
    }
    key_vault {
      purge_soft_delete_on_destroy = false
    }
  }
  subscription_id = var.azure_subscription_id
}

provider "google" {
  project = var.gcp_project_id
  region  = var.gcp_region
}

# ============================================================================
# LOCAL VARIABLES
# ============================================================================

locals {
  common_tags = {
    project     = "llm-rag-poison-sentinel"
    environment = var.environment
    managed_by  = "terraform"
  }

  # Naming convention: llm-rag-ps-{cloud}-{env}-{resource}-{random}
  name_prefix = "llm-rag-ps-${var.environment}"
  
  # Unique bucket names across all clouds
  bucket_names = {
    aws_corpus       = "${local.name_prefix}-aws-corpus-${random_id.bucket_suffix.hex}"
    aws_logs         = "${local.name_prefix}-aws-logs-${random_id.bucket_suffix.hex}"
    aws_backups      = "${local.name_prefix}-aws-backups-${random_id.bucket_suffix.hex}"
    aws_quarantine   = "${local.name_prefix}-aws-quarantine-${random_id.bucket_suffix.hex}"
    
    azure_corpus     = "${replace(local.name_prefix, "-", "")}azurecorpus${random_id.bucket_suffix.hex}"
    azure_logs       = "${replace(local.name_prefix, "-", "")}azurelogs${random_id.bucket_suffix.hex}"
    azure_backups    = "${replace(local.name_prefix, "-", "")}azurebackups${random_id.bucket_suffix.hex}"
    azure_quarantine = "${replace(local.name_prefix, "-", "")}azurequarantine${random_id.bucket_suffix.hex}"
    
    gcp_corpus       = "${local.name_prefix}-gcp-corpus-${random_id.bucket_suffix.hex}"
    gcp_logs         = "${local.name_prefix}-gcp-logs-${random_id.bucket_suffix.hex}"
    gcp_backups      = "${local.name_prefix}-gcp-backups-${random_id.bucket_suffix.hex}"
    gcp_quarantine   = "${local.name_prefix}-gcp-quarantine-${random_id.bucket_suffix.hex}"
  }
}

# Generate unique suffix for bucket names
resource "random_id" "bucket_suffix" {
  byte_length = 4
}

# ============================================================================
# AWS MODULE
# ============================================================================

module "aws_infrastructure" {
  source = "./modules/aws"
  
  environment  = var.environment
  name_prefix  = local.name_prefix
  bucket_names = {
    corpus     = local.bucket_names.aws_corpus
    logs       = local.bucket_names.aws_logs
    backups    = local.bucket_names.aws_backups
    quarantine = local.bucket_names.aws_quarantine
  }
  
  enable_versioning         = var.enable_versioning
  enable_encryption         = var.enable_encryption
  enable_logging            = var.enable_logging
  enable_cloudwatch_alarms  = var.enable_monitoring
  
  # OIDC configuration for GitHub Actions
  github_org         = var.github_org
  github_repo        = var.github_repo
  oidc_provider_arn  = var.aws_oidc_provider_arn
  
  tags = local.common_tags
}

# ============================================================================
# AZURE MODULE
# ============================================================================

module "azure_infrastructure" {
  source = "./modules/azure"
  
  environment         = var.environment
  name_prefix         = local.name_prefix
  resource_group_name = "${local.name_prefix}-rg"
  location            = var.azure_location
  
  storage_account_name = "${replace(local.name_prefix, "-", "")}sa${random_id.bucket_suffix.hex}"
  
  container_names = {
    corpus     = local.bucket_names.azure_corpus
    logs       = local.bucket_names.azure_logs
    backups    = local.bucket_names.azure_backups
    quarantine = local.bucket_names.azure_quarantine
  }
  
  enable_versioning         = var.enable_versioning
  enable_encryption         = var.enable_encryption
  enable_logging            = var.enable_logging
  enable_azure_monitor      = var.enable_monitoring
  
  # Managed Identity for GitHub Actions
  github_org  = var.github_org
  github_repo = var.github_repo
  
  tags = local.common_tags
}

# ============================================================================
# GCP MODULE
# ============================================================================

module "gcp_infrastructure" {
  source = "./modules/gcp"
  
  project_id  = var.gcp_project_id
  environment = var.environment
  name_prefix = local.name_prefix
  region      = var.gcp_region
  
  bucket_names = {
    corpus     = local.bucket_names.gcp_corpus
    logs       = local.bucket_names.gcp_logs
    backups    = local.bucket_names.gcp_backups
    quarantine = local.bucket_names.gcp_quarantine
  }
  
  enable_versioning     = var.enable_versioning
  enable_encryption     = var.enable_encryption
  enable_logging        = var.enable_logging
  enable_cloud_logging  = var.enable_monitoring
  
  # Workload Identity for GitHub Actions
  github_org  = var.github_org
  github_repo = var.github_repo
  
  labels = local.common_tags
}

# ============================================================================
# MONITORING MODULE
# ============================================================================

module "monitoring" {
  source = "./modules/monitoring"
  
  environment = var.environment
  name_prefix = local.name_prefix
  
  # Cloud endpoints for metrics collection
  aws_cloudwatch_endpoint = module.aws_infrastructure.cloudwatch_log_group_arn
  azure_monitor_workspace = module.azure_infrastructure.log_analytics_workspace_id
  gcp_logging_project     = var.gcp_project_id
  
  # Prometheus configuration
  enable_prometheus = var.enable_monitoring
  prometheus_config = {
    retention_days  = var.metrics_retention_days
    scrape_interval = "30s"
  }
  
  # Grafana configuration
  enable_grafana = var.enable_monitoring
  grafana_config = {
    admin_password = var.grafana_admin_password
    enable_alerting = true
  }
  
  tags = local.common_tags
}

# ============================================================================
# OUTPUTS
# ============================================================================

output "aws_bucket_names" {
  description = "AWS S3 bucket names for corpus, logs, backups, and quarantine"
  value = {
    corpus     = module.aws_infrastructure.corpus_bucket_name
    logs       = module.aws_infrastructure.logs_bucket_name
    backups    = module.aws_infrastructure.backups_bucket_name
    quarantine = module.aws_infrastructure.quarantine_bucket_name
  }
}

output "azure_container_names" {
  description = "Azure Blob Storage container names"
  value = {
    corpus     = module.azure_infrastructure.corpus_container_name
    logs       = module.azure_infrastructure.logs_container_name
    backups    = module.azure_infrastructure.backups_container_name
    quarantine = module.azure_infrastructure.quarantine_container_name
  }
}

output "gcp_bucket_names" {
  description = "GCP Cloud Storage bucket names"
  value = {
    corpus     = module.gcp_infrastructure.corpus_bucket_name
    logs       = module.gcp_infrastructure.logs_bucket_name
    backups    = module.gcp_infrastructure.backups_bucket_name
    quarantine = module.gcp_infrastructure.quarantine_bucket_name
  }
}

output "monitoring_endpoints" {
  description = "Monitoring and observability endpoints"
  value = {
    prometheus_url = module.monitoring.prometheus_endpoint
    grafana_url    = module.monitoring.grafana_endpoint
    alertmanager_url = module.monitoring.alertmanager_endpoint
  }
  sensitive = true
}

output "iam_roles" {
  description = "IAM roles for GitHub Actions OIDC authentication"
  value = {
    aws_role_arn              = module.aws_infrastructure.github_actions_role_arn
    azure_identity_client_id  = module.azure_infrastructure.github_actions_identity_client_id
    gcp_service_account_email = module.gcp_infrastructure.github_actions_sa_email
  }
}

output "cloudwatch_log_group" {
  description = "AWS CloudWatch Log Group for centralized logging"
  value       = module.aws_infrastructure.cloudwatch_log_group_name
}

output "azure_log_analytics_workspace" {
  description = "Azure Log Analytics Workspace ID"
  value       = module.azure_infrastructure.log_analytics_workspace_id
}

output "gcp_logging_bucket" {
  description = "GCP Cloud Logging bucket for log storage"
  value       = module.gcp_infrastructure.logging_bucket_name
}
