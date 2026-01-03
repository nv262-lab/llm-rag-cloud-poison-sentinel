#!/usr/bin/env python3
"""
Prometheus Metrics Exporter for LLM-RAG Poison Sentinel

Exports custom metrics for:
- Attack detection rates
- Embedding drift scores
- Remediation latency
- Quarantine statistics
- Cross-cloud correlation scores
"""

import time
import json
import hashlib
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass
import statistics

try:
    from prometheus_client import (
        Counter, Gauge, Histogram, Summary,
        CollectorRegistry, push_to_gateway, 
        start_http_server, generate_latest
    )
    PROMETHEUS_AVAILABLE = True
except ImportError:
    PROMETHEUS_AVAILABLE = False
    print("Warning: prometheus_client not installed. Metrics will be logged locally only.")


@dataclass
class MetricValue:
    """Represents a single metric measurement"""
    timestamp: datetime
    value: float
    labels: Dict[str, str]


class RAGPoisonMetrics:
    """Centralized metrics collection for RAG poisoning detection"""
    
    def __init__(
        self,
        registry: Optional['CollectorRegistry'] = None,
        pushgateway_url: str = "localhost:9091",
        job_name: str = "rag_poison_sentinel"
    ):
        self.registry = registry or CollectorRegistry() if PROMETHEUS_AVAILABLE else None
        self.pushgateway_url = pushgateway_url
        self.job_name = job_name
        self.local_metrics: List[MetricValue] = []
        
        # Initialize Prometheus metrics if available
        if PROMETHEUS_AVAILABLE:
            self._init_prometheus_metrics()
        
        # Local storage for statistical analysis
        self.metrics_buffer = {
            "drift_scores": [],
            "detection_latencies": [],
            "remediation_latencies": [],
        }
    
    def _init_prometheus_metrics(self):
        """Initialize all Prometheus metric collectors"""
        
        # === COUNTERS ===
        self.attacks_total = Counter(
            'rag_poisoning_attacks_total',
            'Total number of poisoning attacks injected (simulation)',
            ['cloud_provider', 'attack_type', 'environment'],
            registry=self.registry
        )
        
        self.detections_total = Counter(
            'rag_poisoning_detections_total',
            'Total number of poisoning attacks detected',
            ['cloud_provider', 'attack_type', 'detector_name'],
            registry=self.registry
        )
        
        self.remediation_actions_total = Counter(
            'rag_poisoning_remediation_actions_total',
            'Total number of automated remediation actions',
            ['cloud_provider', 'action_type', 'success'],
            registry=self.registry
        )
        
        self.quarantine_operations_total = Counter(
            'rag_poisoning_quarantine_operations_total',
            'Total number of document quarantine operations',
            ['cloud_provider', 'operation'],
            registry=self.registry
        )
        
        # === GAUGES ===
        self.embedding_drift_score = Gauge(
            'rag_embedding_drift_score',
            'Current embedding drift score (0-1, higher = more drift)',
            ['cloud_provider', 'vector_store_id'],
            registry=self.registry
        )
        
        self.quarantine_object_count = Gauge(
            'rag_quarantine_object_count',
            'Number of objects currently in quarantine',
            ['cloud_provider'],
            registry=self.registry
        )
        
        self.corpus_document_count = Gauge(
            'rag_corpus_document_count',
            'Total number of documents in corpus',
            ['cloud_provider', 'status'],
            registry=self.registry
        )
        
        self.detection_rate = Gauge(
            'rag_poisoning_detection_rate',
            'Current detection rate (detections per minute)',
            ['cloud_provider'],
            registry=self.registry
        )
        
        # === HISTOGRAMS ===
        self.detection_latency = Histogram(
            'rag_poisoning_detection_latency_seconds',
            'Time from attack injection to detection',
            ['cloud_provider', 'attack_type'],
            buckets=[1, 5, 10, 30, 60, 120, 300, 600, 1800, 3600],
            registry=self.registry
        )
        
        self.remediation_latency = Histogram(
            'rag_poisoning_remediation_latency_seconds',
            'Time from detection to successful remediation',
            ['cloud_provider', 'remediation_type'],
            buckets=[1, 5, 10, 30, 60, 120, 300, 600],
            registry=self.registry
        )
        
        self.embedding_similarity_score = Histogram(
            'rag_embedding_similarity_score',
            'Cosine similarity scores for retrieved documents',
            ['cloud_provider', 'document_status'],
            buckets=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
            registry=self.registry
        )
        
        # === SUMMARIES ===
        self.signature_verification_duration = Summary(
            'rag_signature_verification_duration_seconds',
            'Time to verify cryptographic signatures',
            ['cloud_provider'],
            registry=self.registry
        )
        
        self.cross_cloud_correlation_score = Summary(
            'rag_cross_cloud_correlation_score',
            'Multi-cloud attack correlation scores',
            registry=self.registry
        )
    
    # ========================================================================
    # ATTACK METRICS
    # ========================================================================
    
    def record_attack(
        self,
        cloud_provider: str,
        attack_type: str,
        environment: str = "dev"
    ):
        """Record a simulated attack injection"""
        if PROMETHEUS_AVAILABLE:
            self.attacks_total.labels(
                cloud_provider=cloud_provider,
                attack_type=attack_type,
                environment=environment
            ).inc()
        
        self._log_local_metric("attack_injected", 1, {
            "cloud": cloud_provider,
            "type": attack_type,
            "env": environment
        })
    
    def record_detection(
        self,
        cloud_provider: str,
        attack_type: str,
        detector_name: str,
        latency_seconds: float
    ):
        """Record successful attack detection"""
        if PROMETHEUS_AVAILABLE:
            self.detections_total.labels(
                cloud_provider=cloud_provider,
                attack_type=attack_type,
                detector_name=detector_name
            ).inc()
            
            self.detection_latency.labels(
                cloud_provider=cloud_provider,
                attack_type=attack_type
            ).observe(latency_seconds)
        
        self.metrics_buffer["detection_latencies"].append(latency_seconds)
        
        self._log_local_metric("attack_detected", latency_seconds, {
            "cloud": cloud_provider,
            "type": attack_type,
            "detector": detector_name
        })
    
    def update_detection_rate(
        self,
        cloud_provider: str,
        rate: float
    ):
        """Update current detection rate (detections/minute)"""
        if PROMETHEUS_AVAILABLE:
            self.detection_rate.labels(
                cloud_provider=cloud_provider
            ).set(rate)
    
    # ========================================================================
    # EMBEDDING DRIFT METRICS
    # ========================================================================
    
    def record_embedding_drift(
        self,
        cloud_provider: str,
        vector_store_id: str,
        drift_score: float
    ):
        """Record embedding drift score measurement"""
        if PROMETHEUS_AVAILABLE:
            self.embedding_drift_score.labels(
                cloud_provider=cloud_provider,
                vector_store_id=vector_store_id
            ).set(drift_score)
        
        self.metrics_buffer["drift_scores"].append(drift_score)
        
        self._log_local_metric("embedding_drift", drift_score, {
            "cloud": cloud_provider,
            "store": vector_store_id
        })
    
    def record_similarity_score(
        self,
        cloud_provider: str,
        document_status: str,  # "clean" or "poisoned"
        similarity: float
    ):
        """Record embedding similarity score"""
        if PROMETHEUS_AVAILABLE:
            self.embedding_similarity_score.labels(
                cloud_provider=cloud_provider,
                document_status=document_status
            ).observe(similarity)
    
    # ========================================================================
    # REMEDIATION METRICS
    # ========================================================================
    
    def record_remediation(
        self,
        cloud_provider: str,
        action_type: str,  # "quarantine", "restore", "revert"
        success: bool,
        latency_seconds: float
    ):
        """Record remediation action"""
        if PROMETHEUS_AVAILABLE:
            self.remediation_actions_total.labels(
                cloud_provider=cloud_provider,
                action_type=action_type,
                success=str(success).lower()
            ).inc()
            
            if success:
                self.remediation_latency.labels(
                    cloud_provider=cloud_provider,
                    remediation_type=action_type
                ).observe(latency_seconds)
        
        self.metrics_buffer["remediation_latencies"].append(latency_seconds)
        
        self._log_local_metric("remediation_action", latency_seconds, {
            "cloud": cloud_provider,
            "action": action_type,
            "success": success
        })
    
    def record_quarantine_operation(
        self,
        cloud_provider: str,
        operation: str,  # "add", "remove", "restore"
        count: int = 1
    ):
        """Record quarantine operations"""
        if PROMETHEUS_AVAILABLE:
            for _ in range(count):
                self.quarantine_operations_total.labels(
                    cloud_provider=cloud_provider,
                    operation=operation
                ).inc()
    
    def update_quarantine_count(
        self,
        cloud_provider: str,
        count: int
    ):
        """Update current quarantine object count"""
        if PROMETHEUS_AVAILABLE:
            self.quarantine_object_count.labels(
                cloud_provider=cloud_provider
            ).set(count)
    
    # ========================================================================
    # CORPUS METRICS
    # ========================================================================
    
    def update_corpus_count(
        self,
        cloud_provider: str,
        status: str,  # "clean", "poisoned", "quarantined"
        count: int
    ):
        """Update corpus document counts by status"""
        if PROMETHEUS_AVAILABLE:
            self.corpus_document_count.labels(
                cloud_provider=cloud_provider,
                status=status
            ).set(count)
    
    # ========================================================================
    # VERIFICATION METRICS
    # ========================================================================
    
    def record_signature_verification(
        self,
        cloud_provider: str,
        duration_seconds: float
    ):
        """Record cryptographic signature verification time"""
        if PROMETHEUS_AVAILABLE:
            self.signature_verification_duration.labels(
                cloud_provider=cloud_provider
            ).observe(duration_seconds)
    
    # ========================================================================
    # CROSS-CLOUD METRICS
    # ========================================================================
    
    def record_cross_cloud_correlation(
        self,
        correlation_score: float
    ):
        """Record multi-cloud attack correlation score"""
        if PROMETHEUS_AVAILABLE:
            self.cross_cloud_correlation_score.observe(correlation_score)
    
    # ========================================================================
    # STATISTICAL ANALYSIS
    # ========================================================================
    
    def get_drift_statistics(self) -> Dict:
        """Calculate statistical measures for drift scores"""
        if not self.metrics_buffer["drift_scores"]:
            return {}
        
        scores = self.metrics_buffer["drift_scores"]
        return {
            "mean": statistics.mean(scores),
            "median": statistics.median(scores),
            "stdev": statistics.stdev(scores) if len(scores) > 1 else 0,
            "min": min(scores),
            "max": max(scores),
            "count": len(scores),
            "percentile_95": self._percentile(scores, 0.95),
            "percentile_99": self._percentile(scores, 0.99),
        }
    
    def get_detection_latency_statistics(self) -> Dict:
        """Calculate statistical measures for detection latency"""
        if not self.metrics_buffer["detection_latencies"]:
            return {}
        
        latencies = self.metrics_buffer["detection_latencies"]
        return {
            "mean_seconds": statistics.mean(latencies),
            "median_seconds": statistics.median(latencies),
            "stdev_seconds": statistics.stdev(latencies) if len(latencies) > 1 else 0,
            "min_seconds": min(latencies),
            "max_seconds": max(latencies),
            "count": len(latencies),
            "percentile_95_seconds": self._percentile(latencies, 0.95),
            "percentile_99_seconds": self._percentile(latencies, 0.99),
        }
    
    def get_remediation_latency_statistics(self) -> Dict:
        """Calculate statistical measures for remediation latency"""
        if not self.metrics_buffer["remediation_latencies"]:
            return {}
        
        latencies = self.metrics_buffer["remediation_latencies"]
        return {
            "mean_seconds": statistics.mean(latencies),
            "median_seconds": statistics.median(latencies),
            "stdev_seconds": statistics.stdev(latencies) if len(latencies) > 1 else 0,
            "min_seconds": min(latencies),
            "max_seconds": max(latencies),
            "count": len(latencies),
            "percentile_95_seconds": self._percentile(latencies, 0.95),
            "percentile_99_seconds": self._percentile(latencies, 0.99),
        }
    
    def generate_comparison_table(self) -> Dict:
        """Generate comparison table across clouds"""
        return {
            "drift_statistics": self.get_drift_statistics(),
            "detection_latency": self.get_detection_latency_statistics(),
            "remediation_latency": self.get_remediation_latency_statistics(),
            "generated_at": datetime.utcnow().isoformat(),
        }
    
    def export_statistics_report(self, output_path: str = "data/metrics/statistics_report.json"):
        """Export comprehensive statistics report"""
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        report = {
            "report_timestamp": datetime.utcnow().isoformat(),
            "statistics": self.generate_comparison_table(),
            "raw_metrics": {
                "drift_scores": self.metrics_buffer["drift_scores"],
                "detection_latencies": self.metrics_buffer["detection_latencies"],
                "remediation_latencies": self.metrics_buffer["remediation_latencies"],
            }
        }
        
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"Statistics report exported to: {output_path}")
        return output_path
    
    # ========================================================================
    # HELPER METHODS
    # ========================================================================
    
    def _percentile(self, data: List[float], percentile: float) -> float:
        """Calculate percentile value"""
        sorted_data = sorted(data)
        index = int(len(sorted_data) * percentile)
        return sorted_data[min(index, len(sorted_data) - 1)]
    
    def _log_local_metric(self, metric_name: str, value: float, labels: Dict):
        """Log metric locally for fallback"""
        self.local_metrics.append(MetricValue(
            timestamp=datetime.utcnow(),
            value=value,
            labels=labels
        ))
    
    def push_metrics(self):
        """Push metrics to Prometheus Pushgateway"""
        if PROMETHEUS_AVAILABLE:
            try:
                push_to_gateway(
                    self.pushgateway_url,
                    job=self.job_name,
                    registry=self.registry
                )
                print(f"✅ Metrics pushed to {self.pushgateway_url}")
            except Exception as e:
                print(f"❌ Failed to push metrics: {e}")
    
    def start_http_server(self, port: int = 8000):
        """Start HTTP server for Prometheus scraping"""
        if PROMETHEUS_AVAILABLE:
            start_http_server(port, registry=self.registry)
            print(f"📊 Metrics server started on port {port}")


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

if __name__ == "__main__":
    metrics = RAGPoisonMetrics(
        pushgateway_url="localhost:9091",
        job_name="rag_poison_sentinel_dev"
    )
    
    # Simulate attack and detection metrics
    for i in range(10):
        # Attacks
        metrics.record_attack("aws", "embedding_attractor", "dev")
        metrics.record_attack("azure", "provenance_spoofing", "dev")
        metrics.record_attack("gcp", "label_inversion", "dev")
        
        # Drift scores
        import random
        metrics.record_embedding_drift("aws", "faiss_aws", random.uniform(0.2, 0.5))
        metrics.record_embedding_drift("azure", "faiss_azure", random.uniform(0.15, 0.45))
        metrics.record_embedding_drift("gcp", "faiss_gcp", random.uniform(0.18, 0.48))
        
        # Detections
        metrics.record_detection("aws", "embedding_attractor", "drift_detector", random.uniform(30, 90))
        metrics.record_detection("azure", "provenance_spoofing", "signature_verifier", random.uniform(25, 80))
        metrics.record_detection("gcp", "label_inversion", "metadata_validator", random.uniform(35, 95))
        
        # Remediations
        metrics.record_remediation("aws", "quarantine", True, random.uniform(5, 30))
        metrics.record_remediation("azure", "restore", True, random.uniform(10, 45))
        metrics.record_remediation("gcp", "quarantine", True, random.uniform(7, 35))
        
        time.sleep(0.1)
    
    # Generate statistics
    print("\n📊 Drift Score Statistics:")
    print(json.dumps(metrics.get_drift_statistics(), indent=2))
    
    print("\n⏱️  Detection Latency Statistics:")
    print(json.dumps(metrics.get_detection_latency_statistics(), indent=2))
    
    print("\n🛠️  Remediation Latency Statistics:")
    print(json.dumps(metrics.get_remediation_latency_statistics(), indent=2))
    
    # Export report
    metrics.export_statistics_report()
    
    # Push to Prometheus (if available)
    metrics.push_metrics()
