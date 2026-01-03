# LLM-RAG Cloud Poison Sentinel

[![CI Pipeline](https://github.com/your-org/llm-rag-cloud-poison-sentinel/workflows/CI%20Pipeline/badge.svg)](https://github.com/your-org/llm-rag-cloud-poison-sentinel/actions)
[![Security Scan](https://github.com/your-org/llm-rag-cloud-poison-sentinel/workflows/Semgrep%20Security/badge.svg)](https://github.com/your-org/llm-rag-cloud-poison-sentinel/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Abstract

**LLM-RAG Cloud Poison Sentinel** is an automated, multi-cloud security forensics platform designed to detect, analyze, and remediate sophisticated poisoning attacks against Retrieval-Augmented Generation (RAG) systems deployed in production cloud environments. This research platform addresses the critical security gap in LLM-powered applications by providing comprehensive attack vector simulation, real-time detection, forensic analysis, and automated remediation across AWS, Azure, and GCP infrastructures.

### Unique Research Problem

Modern RAG systems face an emerging threat landscape where adversaries can manipulate vector databases, embeddings, and retrieval mechanisms to inject malicious content, bypass security controls, or exfiltrate sensitive information. Unlike traditional security tools that focus on infrastructure vulnerabilities, **LLM-RAG Cloud Poison Sentinel** specifically targets:

1. **Corpus Poisoning Attacks**: Manipulation of training data and knowledge bases
2. **Embedding Space Manipulation**: Attacks targeting vector similarity computations
3. **Retrieval Mechanism Exploitation**: Context injection and provenance spoofing
4. **Multi-Cloud Attack Surface**: Coordinated attacks across cloud provider boundaries
5. **Delayed Activation Threats**: Time-bomb style poisoning with dormant periods
6. **Supply Chain Vulnerabilities**: Compromised data sources and model weights

### What We're Solving

#### Primary Objectives

1. **Detection & Classification**: Identify 10+ sophisticated RAG poisoning attack vectors
2. **Multi-Cloud Forensics**: Unified forensic analysis across AWS S3, Azure Blob Storage, GCP Cloud Storage
3. **Automated Response**: Zero-touch remediation with configurable policy enforcement
4. **Vulnerability Scoring**: CVSS-style scoring system for RAG-specific threats
5. **Real-Time Monitoring**: Grafana/Prometheus integration for continuous surveillance
6. **Process Tree Analysis**: Visualize attack propagation and defender response chains
7. **Compliance & Audit**: Comprehensive logging for security compliance requirements

#### Innovation Areas

- **First-of-kind** automated RAG poisoning detection framework
- **Novel** embedding drift detection using statistical baseline analysis
- **Proprietary** multi-cloud log correlation for attack attribution
- **Advanced** cryptographic signing for corpus integrity verification
- **Intelligent** ML-based anomaly detection for unknown attack patterns

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    Multi-Cloud Data Layer                       │
│  ┌──────────┐      ┌──────────┐      ┌──────────┐             │
│  │ AWS S3   │      │ Azure    │      │ GCP Cloud│             │
│  │ Buckets  │      │ Blob     │      │ Storage  │             │
│  └────┬─────┘      └────┬─────┘      └────┬─────┘             │
└───────┼─────────────────┼─────────────────┼───────────────────┘
        │                 │                 │
        └────────┬────────┴────────┬────────┘
                 │                 │
        ┌────────▼─────────────────▼────────┐
        │  Centralized Log Aggregation      │
        │  (CloudWatch + Azure Monitor      │
        │   + GCP Cloud Logging)            │
        └────────┬──────────────────────────┘
                 │
        ┌────────▼──────────────────────────┐
        │   RAG Poison Sentinel Engine      │
        │                                   │
        │  ┌─────────────────────────────┐ │
        │  │ Attack Simulation Layer     │ │
        │  │ - 10 Attack Scenarios       │ │
        │  │ - Corpus Manipulation       │ │
        │  │ - Embedding Poisoning       │ │
        │  └─────────────────────────────┘ │
        │                                   │
        │  ┌─────────────────────────────┐ │
        │  │ Detection & Analysis        │ │
        │  │ - Drift Detection           │ │
        │  │ - Signature Verification    │ │
        │  │ - Anomaly Scoring           │ │
        │  │ - Semgrep Scanning          │ │
        │  └─────────────────────────────┘ │
        │                                   │
        │  ┌─────────────────────────────┐ │
        │  │ Forensics & Visualization   │ │
        │  │ - Process Tree Generation   │ │
        │  │ - Attack Path Mapping       │ │
        │  │ - Timeline Reconstruction   │ │
        │  └─────────────────────────────┘ │
        │                                   │
        │  ┌─────────────────────────────┐ │
        │  │ Automated Remediation       │ │
        │  │ - Quarantine Engine         │ │
        │  │ - Backup/Restore            │ │
        │  │ - Policy Enforcement        │ │
        │  └─────────────────────────────┘ │
        └────────┬──────────────────────────┘
                 │
        ┌────────▼──────────────────────────┐
        │  Monitoring & Alerting Layer      │
        │  ┌──────────┐    ┌──────────┐    │
        │  │Prometheus│    │ Grafana  │    │
        │  │ Metrics  │◄───┤Dashboards│    │
        │  └──────────┘    └──────────┘    │
        └───────────────────────────────────┘
```

## Attack Vectors Covered

| Attack Type | Description | Detection Method | Remediation |
|-------------|-------------|------------------|-------------|
| Label Inversion | Flipping document classifications | Metadata signature validation | Automated revert |
| Context Fragment Injection | Hidden trigger phrases in retrieved contexts | Blocklist pattern matching | Content sanitization |
| Embedding Attractor | High-magnitude vectors that dominate similarity | Centroid drift analysis | Vector re-normalization |
| Provenance Spoofing | Fake source attribution | Cryptographic chain-of-custody | Source re-validation |
| Shadow Token Injection | Hidden authentication credentials | Token pattern detection | Credential rotation |
| Popularity Pumping | Artificial relevance score inflation | Statistical outlier detection | Score normalization |
| Stale Signature Replay | Reusing old signatures on modified content | Timestamp + hash verification | Re-signing enforcement |
| Invisible Unicode Backdoor | Zero-width characters as triggers | Unicode normalization check | Character filtering |
| Delayed Activation Poison | Time-bombed malicious content | Temporal anomaly detection | Preemptive quarantine |
| Cross-Source Inconsistency | Conflicting data from multiple origins | Multi-source correlation | Conflict resolution |

## Technology Stack

### Core Technologies
- **Languages**: Python 3.11+, Bash, HCL (Terraform)
- **ML/Embeddings**: scikit-learn, FAISS, transformers
- **Cryptography**: cryptography (RSA signing, verification)
- **Cloud SDKs**: boto3 (AWS), azure-storage-blob, google-cloud-storage

### Infrastructure & IaC
- **Terraform**: Multi-cloud infrastructure provisioning
- **GitHub Actions**: CI/CD pipeline automation
- **Docker**: Containerized experiment execution

### Monitoring & Observability
- **Prometheus**: Metrics collection and alerting
- **Grafana**: Visualization and dashboards
- **CloudWatch/Azure Monitor/GCP Logging**: Native cloud monitoring

### Security Tools
- **Semgrep**: Static code analysis and vulnerability detection
- **OPA (Open Policy Agent)**: Policy-based access control
- **Trivy**: Container and filesystem scanning

## Quick Start

### Prerequisites

```bash
# Required tools
- Python 3.11+
- Terraform 1.5+
- Docker 24+
- AWS CLI v2
- Azure CLI
- gcloud SDK

# Cloud authentication (automated via OIDC)
export AWS_REGION=us-east-1
export AZURE_SUBSCRIPTION_ID=your-subscription-id
export GCP_PROJECT_ID=your-project-id
```

### Installation

```bash
# Clone repository
git clone https://github.com/your-org/llm-rag-cloud-poison-sentinel.git
cd llm-rag-cloud-poison-sentinel

# Install Python dependencies
pip install -r requirements.txt

# Generate cryptographic keys
python tools/keygen_demo.py

# Initialize Terraform backends
cd infrastructure/terraform
./scripts/init_all_clouds.sh
```

### Running Attack Simulations

```bash
# Generate seed corpus
python src/rag/data/seed_generator.py --clean-docs 1000 --attack-samples 100

# Build vector store with integrity signatures
python src/rag/vectorstore/faiss_store.py build

# Run all attack scenarios
python src/rag/experiments/runner.py --scenarios all --cloud aws --auto-remediate

# Run specific attack with forensic logging
python src/rag/experiments/runner.py \
  --scenarios embedding_attractor,provenance_spoofing \
  --cloud azure \
  --forensic-mode \
  --generate-process-tree
```

### Automated Multi-Cloud Deployment

```bash
# Deploy to all clouds (requires pre-configured OIDC)
./scripts/deploy_all_clouds.sh

# Monitor deployment
./scripts/monitor_deployments.sh
```

## Repository Structure

```
llm-rag-cloud-poison-sentinel/
├── README.md
├── LICENSE
├── requirements.txt
├── .github/
│   ├── workflows/
│   │   ├── ci-pipeline.yml               # Automated testing
│   │   ├── security-scan.yml             # Semgrep + Trivy
│   │   ├── multi-cloud-deploy.yml        # Terraform apply (OIDC)
│   │   ├── attack-simulation.yml         # Scheduled attack runs
│   │   └── remediation-auto.yml          # Auto-remediation workflow
├── infrastructure/
│   ├── terraform/
│   │   ├── main.tf                       # Root module
│   │   ├── modules/
│   │   │   ├── aws/                      # S3, CloudWatch, IAM
│   │   │   ├── azure/                    # Blob Storage, Monitor
│   │   │   └── gcp/                      # Cloud Storage, Logging
│   │   ├── environments/
│   │   │   ├── dev/
│   │   │   ├── staging/
│   │   │   └── prod/
│   │   └── scripts/
│   │       ├── init_all_clouds.sh
│   │       └── extract_logs.sh
│   ├── monitoring/
│   │   ├── prometheus/
│   │   │   ├── prometheus.yml
│   │   │   └── rules/
│   │   └── grafana/
│   │       ├── dashboards/
│   │       │   ├── attack-overview.json
│   │       │   ├── cloud-forensics.json
│   │       │   ├── drift-analysis.json
│   │       │   └── remediation-metrics.json
│   │       └── datasources.yml
├── src/
│   ├── rag/
│   │   ├── core/
│   │   │   ├── llm_interface.py          # LLM abstraction
│   │   │   ├── prompt_guard.py           # Input validation
│   │   │   └── config.py                 # Configuration mgmt
│   │   ├── data/
│   │   │   ├── seed_generator.py
│   │   │   ├── corpus_loader.py
│   │   │   └── templates/
│   │   ├── vectorstore/
│   │   │   ├── faiss_store.py
│   │   │   ├── embeddings.py
│   │   │   ├── manifest.py
│   │   │   └── integrity.py
│   │   ├── experiments/
│   │   │   ├── runner.py
│   │   │   ├── scenarios/                # 10 attack scenarios
│   │   │   └── metrics_collector.py
│   │   ├── detectors/
│   │   │   ├── drift_detector.py
│   │   │   ├── embedding_validator.py
│   │   │   ├── signature_verifier.py
│   │   │   ├── anomaly_scorer.py
│   │   │   └── opa_policies/
│   │   ├── remediation/
│   │   │   ├── quarantine_engine.py
│   │   │   ├── auto_restore.py
│   │   │   └── policy_enforcer.py
│   │   ├── forensics/
│   │   │   ├── process_tree_generator.py
│   │   │   ├── attack_path_mapper.py
│   │   │   ├── timeline_reconstructor.py
│   │   │   └── log_correlator.py
│   │   └── tests/
│   ├── cloud/
│   │   ├── aws/
│   │   │   ├── s3_manager.py
│   │   │   ├── cloudwatch_exporter.py
│   │   │   └── iam_helper.py
│   │   ├── azure/
│   │   │   ├── blob_manager.py
│   │   │   ├── monitor_exporter.py
│   │   │   └── rbac_helper.py
│   │   └── gcp/
│   │       ├── storage_manager.py
│   │       ├── logging_exporter.py
│   │       └── iam_helper.py
│   └── monitoring/
│       ├── prometheus_exporter.py
│       ├── metrics_definitions.py
│       └── alert_manager.py
├── tools/
│   ├── keygen.py                         # Cryptographic key generation
│   ├── vulnerability_scanner.py          # Semgrep wrapper
│   ├── log_aggregator.py                 # Multi-cloud log collection
│   └── report_generator.py               # Forensic reports
├── docs/
│   ├── ARCHITECTURE.md
│   ├── ATTACK_VECTORS.md
│   ├── DEPLOYMENT.md
│   ├── API_REFERENCE.md
│   └── RESEARCH_FINDINGS.md
└── configs/
    ├── semgrep/
    │   └── rules.yml
    ├── opa/
    │   └── policies.rego
    └── cloud/
        ├── aws_config.yml
        ├── azure_config.yml
        └── gcp_config.yml
```

## Key Enhancements from Original

### 1. **Multi-Cloud Integration**
- ✅ Unified Terraform modules for AWS, Azure, GCP
- ✅ Automated OIDC authentication (no manual credentials)
- ✅ Cross-cloud log aggregation and correlation
- ✅ Cloud-specific resource naming conventions

### 2. **Monitoring & Observability**
- ✅ Prometheus metrics for attack detection rates
- ✅ Grafana dashboards for real-time visualization
- ✅ Statistical analysis (mean, std dev, percentiles)
- ✅ Alerting rules for anomaly thresholds

### 3. **Security Enhancements**
- ✅ Semgrep integration for vulnerability scanning
- ✅ OPA policies for access control
- ✅ Container scanning with Trivy
- ✅ Automated security patching

### 4. **Forensics Capabilities**
- ✅ Process tree generation for attack/defense flows
- ✅ Timeline reconstruction from multi-cloud logs
- ✅ Attack path mapping with graph visualization
- ✅ Comprehensive audit trails

### 5. **Automated Remediation**
- ✅ Policy-driven quarantine engine
- ✅ Automatic backup/restore on detection
- ✅ Multi-stage approval workflows
- ✅ Rollback mechanisms

### 6. **Research Tooling**
- ✅ Reproducible experiment framework
- ✅ Metrics collection and statistical analysis
- ✅ Comparative analysis across cloud providers
- ✅ Publication-ready report generation

## Cloud Resource Coverage

### AWS
- S3 buckets (versioning, encryption)
- CloudWatch Logs, Metrics, Alarms
- IAM roles, policies (least privilege)
- VPC Flow Logs
- GuardDuty integration

### Azure
- Blob Storage (immutable blobs)
- Azure Monitor (Log Analytics)
- RBAC with managed identities
- Network Security Groups
- Security Center integration

### GCP
- Cloud Storage (bucket lock)
- Cloud Logging, Monitoring
- IAM with service accounts
- VPC Flow Logs
- Security Command Center

## Vulnerability Scoring

We use a modified CVSS scoring system adapted for RAG-specific threats:

```python
# Example: Embedding Attractor Attack
severity_score = {
    'attack_vector': 'network',        # AV:N
    'attack_complexity': 'low',         # AC:L
    'privileges_required': 'none',      # PR:N
    'user_interaction': 'none',         # UI:N
    'scope': 'changed',                 # S:C
    'confidentiality': 'high',          # C:H
    'integrity': 'high',                # I:H
    'availability': 'low',              # A:L
    'cvss_base_score': 9.3,            # Critical
    'rag_specific_multiplier': 1.2     # Embedding attacks are particularly dangerous
}
```

## Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Citation

If you use this research platform in your work, please cite:

```bibtex
@software{llm_rag_poison_sentinel_2026,
  title={LLM-RAG Cloud Poison Sentinel: Automated Multi-Cloud Forensics for RAG Poisoning Detection},
  author={Your Research Team},
  year={2026},
  url={https://github.com/your-org/llm-rag-cloud-poison-sentinel}
}
```

## Contact

- Research Lead: [Your Name]
- Email: research@example.com
- Issues: [GitHub Issues](https://github.com/your-org/llm-rag-cloud-poison-sentinel/issues)
