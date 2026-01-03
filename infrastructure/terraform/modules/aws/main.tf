# ============================================================================
# AWS MODULE - S3 Buckets, CloudWatch, IAM for RAG Poison Sentinel
# ============================================================================

terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

# ============================================================================
# LOCAL VARIABLES
# ============================================================================

locals {
  bucket_configs = {
    corpus = {
      name        = var.bucket_names.corpus
      description = "RAG corpus documents and embeddings"
      lifecycle_rules = {
        enabled                       = true
        transition_to_glacier_days    = var.lifecycle_glacier_days
        expiration_days               = var.lifecycle_expiration_days
      }
    }
    logs = {
      name        = var.bucket_names.logs
      description = "Access logs and audit trails"
      lifecycle_rules = {
        enabled                       = true
        transition_to_glacier_days    = 30
        expiration_days               = 365
      }
    }
    backups = {
      name        = var.bucket_names.backups
      description = "Vector store backups and snapshots"
      lifecycle_rules = {
        enabled                       = true
        transition_to_glacier_days    = 60
        expiration_days               = 730
      }
    }
    quarantine = {
      name        = var.bucket_names.quarantine
      description = "Quarantined poisoned documents"
      lifecycle_rules = {
        enabled                       = true
        transition_to_glacier_days    = 90
        expiration_days               = 1095
      }
    }
  }
}

# ============================================================================
# S3 BUCKETS
# ============================================================================

resource "aws_s3_bucket" "corpus" {
  bucket = local.bucket_configs.corpus.name
  
  tags = merge(var.tags, {
    Name        = local.bucket_configs.corpus.name
    Purpose     = local.bucket_configs.corpus.description
    DataClass   = "Sensitive"
    Compliance  = "Required"
  })
}

resource "aws_s3_bucket" "logs" {
  bucket = local.bucket_configs.logs.name
  
  tags = merge(var.tags, {
    Name        = local.bucket_configs.logs.name
    Purpose     = local.bucket_configs.logs.description
    DataClass   = "Audit"
  })
}

resource "aws_s3_bucket" "backups" {
  bucket = local.bucket_configs.backups.name
  
  tags = merge(var.tags, {
    Name        = local.bucket_configs.backups.name
    Purpose     = local.bucket_configs.backups.description
    DataClass   = "Critical"
  })
}

resource "aws_s3_bucket" "quarantine" {
  bucket = local.bucket_configs.quarantine.name
  
  tags = merge(var.tags, {
    Name        = local.bucket_configs.quarantine.name
    Purpose     = local.bucket_configs.quarantine.description
    DataClass   = "Restricted"
  })
}

# ============================================================================
# S3 BUCKET CONFIGURATIONS
# ============================================================================

# Versioning
resource "aws_s3_bucket_versioning" "corpus" {
  count  = var.enable_versioning ? 1 : 0
  bucket = aws_s3_bucket.corpus.id
  
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_versioning" "backups" {
  count  = var.enable_versioning ? 1 : 0
  bucket = aws_s3_bucket.backups.id
  
  versioning_configuration {
    status = "Enabled"
  }
}

# Encryption
resource "aws_s3_bucket_server_side_encryption_configuration" "corpus" {
  count  = var.enable_encryption ? 1 : 0
  bucket = aws_s3_bucket.corpus.id
  
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
    bucket_key_enabled = true
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "logs" {
  count  = var.enable_encryption ? 1 : 0
  bucket = aws_s3_bucket.logs.id
  
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "backups" {
  count  = var.enable_encryption ? 1 : 0
  bucket = aws_s3_bucket.backups.id
  
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "quarantine" {
  count  = var.enable_encryption ? 1 : 0
  bucket = aws_s3_bucket.quarantine.id
  
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

# Logging
resource "aws_s3_bucket_logging" "corpus" {
  count  = var.enable_logging ? 1 : 0
  bucket = aws_s3_bucket.corpus.id
  
  target_bucket = aws_s3_bucket.logs.id
  target_prefix = "corpus-access-logs/"
}

resource "aws_s3_bucket_logging" "backups" {
  count  = var.enable_logging ? 1 : 0
  bucket = aws_s3_bucket.backups.id
  
  target_bucket = aws_s3_bucket.logs.id
  target_prefix = "backups-access-logs/"
}

resource "aws_s3_bucket_logging" "quarantine" {
  count  = var.enable_logging ? 1 : 0
  bucket = aws_s3_bucket.quarantine.id
  
  target_bucket = aws_s3_bucket.logs.id
  target_prefix = "quarantine-access-logs/"
}

# Public Access Block
resource "aws_s3_bucket_public_access_block" "corpus" {
  bucket = aws_s3_bucket.corpus.id
  
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_public_access_block" "logs" {
  bucket = aws_s3_bucket.logs.id
  
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_public_access_block" "backups" {
  bucket = aws_s3_bucket.backups.id
  
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_public_access_block" "quarantine" {
  bucket = aws_s3_bucket.quarantine.id
  
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# Lifecycle Rules
resource "aws_s3_bucket_lifecycle_configuration" "corpus" {
  bucket = aws_s3_bucket.corpus.id
  
  rule {
    id     = "transition-to-glacier"
    status = "Enabled"
    
    transition {
      days          = local.bucket_configs.corpus.lifecycle_rules.transition_to_glacier_days
      storage_class = "GLACIER"
    }
    
    noncurrent_version_transition {
      noncurrent_days = 30
      storage_class   = "GLACIER"
    }
  }
}

# ============================================================================
# CLOUDWATCH LOG GROUPS
# ============================================================================

resource "aws_cloudwatch_log_group" "rag_sentinel" {
  name              = "/aws/llm-rag-poison-sentinel/${var.environment}"
  retention_in_days = var.log_retention_days
  
  tags = merge(var.tags, {
    Name    = "RAG Poison Sentinel Logs"
    Purpose = "Centralized logging for attack detection and forensics"
  })
}

resource "aws_cloudwatch_log_group" "attack_detection" {
  name              = "/aws/llm-rag-poison-sentinel/${var.environment}/attack-detection"
  retention_in_days = 90
  
  tags = merge(var.tags, {
    Name    = "Attack Detection Logs"
    Purpose = "Real-time attack detection events"
  })
}

resource "aws_cloudwatch_log_group" "remediation" {
  name              = "/aws/llm-rag-poison-sentinel/${var.environment}/remediation"
  retention_in_days = 90
  
  tags = merge(var.tags, {
    Name    = "Remediation Logs"
    Purpose = "Automated remediation action logs"
  })
}

# ============================================================================
# CLOUDWATCH METRICS & ALARMS
# ============================================================================

resource "aws_cloudwatch_metric_alarm" "high_poisoning_rate" {
  count               = var.enable_cloudwatch_alarms ? 1 : 0
  alarm_name          = "${var.name_prefix}-high-poisoning-detection-rate"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = 2
  metric_name         = "PoisoningDetectionRate"
  namespace           = "LLM-RAG-Poison-Sentinel"
  period              = 300
  statistic           = "Average"
  threshold           = 10
  alarm_description   = "Alert when poisoning detection rate exceeds threshold"
  
  alarm_actions = var.sns_topic_arn != "" ? [var.sns_topic_arn] : []
  
  tags = var.tags
}

resource "aws_cloudwatch_metric_alarm" "embedding_drift" {
  count               = var.enable_cloudwatch_alarms ? 1 : 0
  alarm_name          = "${var.name_prefix}-embedding-drift-detected"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = 1
  metric_name         = "EmbeddingDriftScore"
  namespace           = "LLM-RAG-Poison-Sentinel"
  period              = 300
  statistic           = "Maximum"
  threshold           = 0.3
  alarm_description   = "Alert when embedding drift score indicates potential attack"
  
  alarm_actions = var.sns_topic_arn != "" ? [var.sns_topic_arn] : []
  
  tags = var.tags
}

resource "aws_cloudwatch_metric_alarm" "quarantine_overflow" {
  count               = var.enable_cloudwatch_alarms ? 1 : 0
  alarm_name          = "${var.name_prefix}-quarantine-capacity-warning"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = 1
  metric_name         = "QuarantineObjectCount"
  namespace           = "LLM-RAG-Poison-Sentinel"
  period              = 3600
  statistic           = "Maximum"
  threshold           = 1000
  alarm_description   = "Alert when quarantine bucket has high object count"
  
  alarm_actions = var.sns_topic_arn != "" ? [var.sns_topic_arn] : []
  
  tags = var.tags
}

# ============================================================================
# IAM ROLE FOR GITHUB ACTIONS (OIDC)
# ============================================================================

data "aws_iam_policy_document" "github_actions_assume_role" {
  statement {
    effect = "Allow"
    
    principals {
      type        = "Federated"
      identifiers = [var.oidc_provider_arn != "" ? var.oidc_provider_arn : "arn:aws:iam::${data.aws_caller_identity.current.account_id}:oidc-provider/token.actions.githubusercontent.com"]
    }
    
    actions = ["sts:AssumeRoleWithWebIdentity"]
    
    condition {
      test     = "StringEquals"
      variable = "token.actions.githubusercontent.com:aud"
      values   = ["sts.amazonaws.com"]
    }
    
    condition {
      test     = "StringLike"
      variable = "token.actions.githubusercontent.com:sub"
      values   = ["repo:${var.github_org}/${var.github_repo}:*"]
    }
  }
}

resource "aws_iam_role" "github_actions" {
  name               = "${var.name_prefix}-github-actions-role"
  assume_role_policy = data.aws_iam_policy_document.github_actions_assume_role.json
  
  tags = merge(var.tags, {
    Name    = "GitHub Actions OIDC Role"
    Purpose = "Automated CI/CD access for RAG Poison Sentinel"
  })
}

data "aws_iam_policy_document" "github_actions_permissions" {
  # S3 Permissions
  statement {
    effect = "Allow"
    actions = [
      "s3:GetObject",
      "s3:PutObject",
      "s3:DeleteObject",
      "s3:ListBucket",
      "s3:GetBucketVersioning",
      "s3:GetBucketLocation",
    ]
    resources = [
      aws_s3_bucket.corpus.arn,
      "${aws_s3_bucket.corpus.arn}/*",
      aws_s3_bucket.logs.arn,
      "${aws_s3_bucket.logs.arn}/*",
      aws_s3_bucket.backups.arn,
      "${aws_s3_bucket.backups.arn}/*",
      aws_s3_bucket.quarantine.arn,
      "${aws_s3_bucket.quarantine.arn}/*",
    ]
  }
  
  # CloudWatch Logs Permissions
  statement {
    effect = "Allow"
    actions = [
      "logs:CreateLogGroup",
      "logs:CreateLogStream",
      "logs:PutLogEvents",
      "logs:DescribeLogStreams",
      "logs:GetLogEvents",
    ]
    resources = [
      "${aws_cloudwatch_log_group.rag_sentinel.arn}:*",
      "${aws_cloudwatch_log_group.attack_detection.arn}:*",
      "${aws_cloudwatch_log_group.remediation.arn}:*",
    ]
  }
  
  # CloudWatch Metrics Permissions
  statement {
    effect = "Allow"
    actions = [
      "cloudwatch:PutMetricData",
      "cloudwatch:GetMetricData",
      "cloudwatch:ListMetrics",
    ]
    resources = ["*"]
    
    condition {
      test     = "StringEquals"
      variable = "cloudwatch:namespace"
      values   = ["LLM-RAG-Poison-Sentinel"]
    }
  }
}

resource "aws_iam_role_policy" "github_actions" {
  name   = "${var.name_prefix}-github-actions-policy"
  role   = aws_iam_role.github_actions.id
  policy = data.aws_iam_policy_document.github_actions_permissions.json
}

# ============================================================================
# DATA SOURCES
# ============================================================================

data "aws_caller_identity" "current" {}

# ============================================================================
# OUTPUTS
# ============================================================================

output "corpus_bucket_name" {
  description = "Name of the corpus S3 bucket"
  value       = aws_s3_bucket.corpus.id
}

output "corpus_bucket_arn" {
  description = "ARN of the corpus S3 bucket"
  value       = aws_s3_bucket.corpus.arn
}

output "logs_bucket_name" {
  description = "Name of the logs S3 bucket"
  value       = aws_s3_bucket.logs.id
}

output "backups_bucket_name" {
  description = "Name of the backups S3 bucket"
  value       = aws_s3_bucket.backups.id
}

output "quarantine_bucket_name" {
  description = "Name of the quarantine S3 bucket"
  value       = aws_s3_bucket.quarantine.id
}

output "cloudwatch_log_group_name" {
  description = "CloudWatch Log Group name for centralized logging"
  value       = aws_cloudwatch_log_group.rag_sentinel.name
}

output "cloudwatch_log_group_arn" {
  description = "CloudWatch Log Group ARN"
  value       = aws_cloudwatch_log_group.rag_sentinel.arn
}

output "github_actions_role_arn" {
  description = "IAM Role ARN for GitHub Actions OIDC authentication"
  value       = aws_iam_role.github_actions.arn
}
