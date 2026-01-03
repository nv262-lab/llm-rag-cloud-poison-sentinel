#!/usr/bin/env python3
"""
Process Tree Generator for RAG Poisoning Attack and Defense Forensics

Generates visual process trees showing:
1. Attack propagation paths
2. Defender detection and response chains
3. Remediation action flows
4. Cross-cloud attack correlation
"""

import json
import uuid
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import hashlib

class ProcessType(Enum):
    """Process classification"""
    ATTACK_INITIAL = "attack_initial"
    ATTACK_PROPAGATE = "attack_propagate"
    ATTACK_PERSIST = "attack_persist"
    DETECTOR_SCAN = "detector_scan"
    DETECTOR_ANALYZE = "detector_analyze"
    DEFENDER_ALERT = "defender_alert"
    DEFENDER_QUARANTINE = "defender_quarantine"
    DEFENDER_REMEDIATE = "defender_remediate"
    CLOUD_LOG = "cloud_log"
    MONITORING = "monitoring"

class Severity(Enum):
    """Security severity levels"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"

@dataclass
class ProcessNode:
    """Represents a single process in the attack/defense tree"""
    id: str
    timestamp: str
    process_type: str
    name: str
    description: str
    cloud_provider: str
    resource_id: str
    parent_id: Optional[str]
    severity: str
    metadata: Dict
    children: List[str]
    
    def to_dict(self):
        return asdict(self)

class ProcessTreeGenerator:
    """Generates forensic process trees for attack and defense analysis"""
    
    def __init__(self, output_dir: str = "data/forensics/process_trees"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.nodes: Dict[str, ProcessNode] = {}
        self.root_nodes: List[str] = []
        
    def generate_attack_tree(
        self,
        attack_scenario: str,
        cloud_provider: str,
        attack_metadata: Dict
    ) -> Dict:
        """Generate process tree for an attack scenario"""
        
        attack_id = str(uuid.uuid4())
        base_time = datetime.utcnow()
        
        # Attack Initial Entry Point
        initial_node = self._create_node(
            timestamp=base_time,
            process_type=ProcessType.ATTACK_INITIAL,
            name=f"{attack_scenario}_initial_injection",
            description=f"Initial {attack_scenario} attack vector injected into corpus",
            cloud_provider=cloud_provider,
            resource_id=attack_metadata.get("corpus_bucket", "unknown"),
            parent_id=None,
            severity=Severity.CRITICAL,
            metadata={
                "attack_type": attack_scenario,
                "injection_method": attack_metadata.get("method", "direct"),
                "payload_hash": hashlib.sha256(str(attack_metadata).encode()).hexdigest()[:16],
                "source_ip": attack_metadata.get("source_ip", "unknown"),
            }
        )
        self.root_nodes.append(initial_node.id)
        
        # Attack Propagation
        propagate_node = self._create_node(
            timestamp=base_time + timedelta(seconds=30),
            process_type=ProcessType.ATTACK_PROPAGATE,
            name=f"{attack_scenario}_embedding_contamination",
            description="Malicious content embedded into vector store",
            cloud_provider=cloud_provider,
            resource_id=attack_metadata.get("vector_store_id", "faiss_index"),
            parent_id=initial_node.id,
            severity=Severity.HIGH,
            metadata={
                "affected_documents": attack_metadata.get("doc_count", 0),
                "embedding_drift_score": attack_metadata.get("drift_score", 0.0),
                "contamination_radius": attack_metadata.get("radius", 0),
            }
        )
        initial_node.children.append(propagate_node.id)
        
        # Attack Persistence
        persist_node = self._create_node(
            timestamp=base_time + timedelta(minutes=2),
            process_type=ProcessType.ATTACK_PERSIST,
            name=f"{attack_scenario}_persistence_established",
            description="Attack persistence mechanisms activated",
            cloud_provider=cloud_provider,
            resource_id=attack_metadata.get("backup_bucket", "backups"),
            parent_id=propagate_node.id,
            severity=Severity.HIGH,
            metadata={
                "persistence_type": attack_metadata.get("persistence", "backup_contamination"),
                "replication_count": attack_metadata.get("replicas", 1),
            }
        )
        propagate_node.children.append(persist_node.id)
        
        # Cloud Logging Event
        log_node = self._create_node(
            timestamp=base_time + timedelta(seconds=5),
            process_type=ProcessType.CLOUD_LOG,
            name=f"cloud_log_s3_put_object",
            description=f"{cloud_provider} logged suspicious object upload",
            cloud_provider=cloud_provider,
            resource_id=attack_metadata.get("log_stream", "audit-logs"),
            parent_id=initial_node.id,
            severity=Severity.INFO,
            metadata={
                "log_type": "access_log",
                "event_name": "PutObject",
                "request_id": str(uuid.uuid4()),
            }
        )
        initial_node.children.append(log_node.id)
        
        return {
            "attack_id": attack_id,
            "scenario": attack_scenario,
            "cloud": cloud_provider,
            "tree": self._build_tree_structure(initial_node.id)
        }
    
    def generate_defender_tree(
        self,
        attack_tree: Dict,
        detection_metadata: Dict
    ) -> Dict:
        """Generate defender response tree linked to attack tree"""
        
        attack_root_id = attack_tree["tree"]["id"]
        base_time = datetime.fromisoformat(self.nodes[attack_root_id].timestamp)
        detection_delay = timedelta(seconds=detection_metadata.get("detection_delay_seconds", 45))
        
        # Detector Scan
        scan_node = self._create_node(
            timestamp=base_time + detection_delay,
            process_type=ProcessType.DETECTOR_SCAN,
            name="drift_detector_scan",
            description="Embedding drift detector initiated periodic scan",
            cloud_provider=attack_tree["cloud"],
            resource_id="drift_detector_v1",
            parent_id=None,  # Independent detection process
            severity=Severity.INFO,
            metadata={
                "scan_interval_seconds": 30,
                "vectors_scanned": detection_metadata.get("vectors_scanned", 0),
                "baseline_centroid_hash": detection_metadata.get("baseline_hash", "unknown"),
            }
        )
        self.root_nodes.append(scan_node.id)
        
        # Detector Analysis
        analyze_node = self._create_node(
            timestamp=base_time + detection_delay + timedelta(seconds=5),
            process_type=ProcessType.DETECTOR_ANALYZE,
            name="anomaly_analysis",
            description="Statistical anomaly detection identified deviation",
            cloud_provider=attack_tree["cloud"],
            resource_id="anomaly_detector_v1",
            parent_id=scan_node.id,
            severity=Severity.MEDIUM,
            metadata={
                "drift_score": detection_metadata.get("drift_score", 0.0),
                "threshold": detection_metadata.get("threshold", 0.3),
                "confidence": detection_metadata.get("confidence", 0.0),
                "affected_document_ids": detection_metadata.get("doc_ids", []),
            }
        )
        scan_node.children.append(analyze_node.id)
        
        # Defender Alert
        alert_node = self._create_node(
            timestamp=base_time + detection_delay + timedelta(seconds=10),
            process_type=ProcessType.DEFENDER_ALERT,
            name="security_alert_generated",
            description=f"CRITICAL: {attack_tree['scenario']} attack detected",
            cloud_provider=attack_tree["cloud"],
            resource_id="alerting_system",
            parent_id=analyze_node.id,
            severity=Severity.CRITICAL,
            metadata={
                "alert_id": str(uuid.uuid4()),
                "attack_scenario": attack_tree["scenario"],
                "linked_attack_id": attack_tree["attack_id"],
                "prometheus_alert_fired": True,
                "grafana_dashboard_updated": True,
            }
        )
        analyze_node.children.append(alert_node.id)
        
        # Defender Quarantine
        quarantine_node = self._create_node(
            timestamp=base_time + detection_delay + timedelta(seconds=15),
            process_type=ProcessType.DEFENDER_QUARANTINE,
            name="auto_quarantine_poisoned_docs",
            description="Automated quarantine of detected poisoned documents",
            cloud_provider=attack_tree["cloud"],
            resource_id=detection_metadata.get("quarantine_bucket", "quarantine"),
            parent_id=alert_node.id,
            severity=Severity.HIGH,
            metadata={
                "quarantined_count": len(detection_metadata.get("doc_ids", [])),
                "quarantine_location": f"s3://{detection_metadata.get('quarantine_bucket', 'quarantine')}/",
                "retention_days": 1095,
            }
        )
        alert_node.children.append(quarantine_node.id)
        
        # Defender Remediation
        remediate_node = self._create_node(
            timestamp=base_time + detection_delay + timedelta(seconds=30),
            process_type=ProcessType.DEFENDER_REMEDIATE,
            name="backup_restore_clean_corpus",
            description="Restored corpus from last known good backup",
            cloud_provider=attack_tree["cloud"],
            resource_id=detection_metadata.get("backup_id", "latest"),
            parent_id=quarantine_node.id,
            severity=Severity.MEDIUM,
            metadata={
                "backup_timestamp": detection_metadata.get("backup_timestamp", "unknown"),
                "restored_documents": detection_metadata.get("restore_count", 0),
                "vector_store_rebuilt": True,
                "signatures_reverified": True,
            }
        )
        quarantine_node.children.append(remediate_node.id)
        
        # Monitoring Update
        monitoring_node = self._create_node(
            timestamp=base_time + detection_delay + timedelta(seconds=35),
            process_type=ProcessType.MONITORING,
            name="prometheus_metrics_update",
            description="Updated Prometheus metrics and Grafana dashboards",
            cloud_provider=attack_tree["cloud"],
            resource_id="prometheus_exporter",
            parent_id=remediate_node.id,
            severity=Severity.INFO,
            metadata={
                "metrics_updated": [
                    "rag_poisoning_attacks_total",
                    "rag_poisoning_detections_total",
                    "rag_poisoning_remediation_latency_seconds",
                    "rag_embedding_drift_score",
                ],
                "grafana_annotations_added": True,
            }
        )
        remediate_node.children.append(monitoring_node.id)
        
        return {
            "defender_tree_root_id": scan_node.id,
            "attack_tree_id": attack_tree["attack_id"],
            "detection_latency_seconds": detection_delay.total_seconds(),
            "remediation_latency_seconds": 65,
            "tree": self._build_tree_structure(scan_node.id)
        }
    
    def generate_cross_cloud_correlation(
        self,
        aws_attack: Dict,
        azure_attack: Dict,
        gcp_attack: Dict
    ) -> Dict:
        """Generate correlation tree for multi-cloud coordinated attacks"""
        
        base_time = datetime.utcnow()
        
        correlation_root = self._create_node(
            timestamp=base_time,
            process_type=ProcessType.DETECTOR_ANALYZE,
            name="cross_cloud_correlation_analysis",
            description="Detected coordinated multi-cloud attack pattern",
            cloud_provider="multi_cloud",
            resource_id="correlation_engine",
            parent_id=None,
            severity=Severity.CRITICAL,
            metadata={
                "affected_clouds": ["aws", "azure", "gcp"],
                "attack_pattern": "coordinated_corpus_poisoning",
                "correlation_score": 0.95,
                "attack_signature_hash": hashlib.sha256(
                    f"{aws_attack['attack_id']}{azure_attack['attack_id']}{gcp_attack['attack_id']}".encode()
                ).hexdigest()[:16],
            }
        )
        
        return {
            "correlation_id": str(uuid.uuid4()),
            "coordinated_attack_detected": True,
            "affected_clouds": ["aws", "azure", "gcp"],
            "tree": self._build_tree_structure(correlation_root.id)
        }
    
    def export_to_json(self, filename: str = None) -> Path:
        """Export complete process tree to JSON"""
        if not filename:
            filename = f"process_tree_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json"
        
        output_path = self.output_dir / filename
        
        tree_data = {
            "generated_at": datetime.utcnow().isoformat(),
            "root_nodes": self.root_nodes,
            "all_nodes": {nid: node.to_dict() for nid, node in self.nodes.items()},
            "statistics": self._calculate_statistics(),
        }
        
        with open(output_path, 'w') as f:
            json.dump(tree_data, f, indent=2)
        
        print(f"Process tree exported to: {output_path}")
        return output_path
    
    def export_to_mermaid(self, filename: str = None) -> Path:
        """Export process tree as Mermaid diagram"""
        if not filename:
            filename = f"process_tree_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.mmd"
        
        output_path = self.output_dir / filename
        
        mermaid_lines = ["graph TD"]
        
        # Define node styles
        mermaid_lines.extend([
            "    classDef attack fill:#ff6b6b,stroke:#c92a2a,stroke-width:2px",
            "    classDef detector fill:#51cf66,stroke:#2f9e44,stroke-width:2px",
            "    classDef defender fill:#339af0,stroke:#1971c2,stroke-width:2px",
            "    classDef cloud fill:#868e96,stroke:#495057,stroke-width:1px",
            ""
        ])
        
        # Generate nodes
        for node_id, node in self.nodes.items():
            safe_id = node_id.replace("-", "_")
            label = f"{node.name}<br/>{node.cloud_provider}<br/>{node.severity}"
            
            if "attack" in node.process_type:
                style_class = "attack"
            elif "detector" in node.process_type:
                style_class = "detector"
            elif "defender" in node.process_type:
                style_class = "defender"
            else:
                style_class = "cloud"
            
            mermaid_lines.append(f"    {safe_id}[\"{label}\"]:::{style_class}")
        
        mermaid_lines.append("")
        
        # Generate edges
        for node_id, node in self.nodes.items():
            safe_id = node_id.replace("-", "_")
            for child_id in node.children:
                safe_child_id = child_id.replace("-", "_")
                mermaid_lines.append(f"    {safe_id} --> {safe_child_id}")
        
        with open(output_path, 'w') as f:
            f.write('\n'.join(mermaid_lines))
        
        print(f"Mermaid diagram exported to: {output_path}")
        return output_path
    
    def _create_node(
        self,
        timestamp: datetime,
        process_type: ProcessType,
        name: str,
        description: str,
        cloud_provider: str,
        resource_id: str,
        parent_id: Optional[str],
        severity: Severity,
        metadata: Dict
    ) -> ProcessNode:
        """Create and register a new process node"""
        
        node = ProcessNode(
            id=str(uuid.uuid4()),
            timestamp=timestamp.isoformat(),
            process_type=process_type.value,
            name=name,
            description=description,
            cloud_provider=cloud_provider,
            resource_id=resource_id,
            parent_id=parent_id,
            severity=severity.value,
            metadata=metadata,
            children=[]
        )
        
        self.nodes[node.id] = node
        return node
    
    def _build_tree_structure(self, root_id: str) -> Dict:
        """Recursively build tree structure from root node"""
        
        if root_id not in self.nodes:
            return {}
        
        node = self.nodes[root_id]
        return {
            "id": node.id,
            "name": node.name,
            "type": node.process_type,
            "severity": node.severity,
            "cloud": node.cloud_provider,
            "timestamp": node.timestamp,
            "metadata": node.metadata,
            "children": [self._build_tree_structure(child_id) for child_id in node.children]
        }
    
    def _calculate_statistics(self) -> Dict:
        """Calculate tree statistics for analysis"""
        
        process_types = {}
        severity_counts = {}
        cloud_counts = {}
        
        for node in self.nodes.values():
            process_types[node.process_type] = process_types.get(node.process_type, 0) + 1
            severity_counts[node.severity] = severity_counts.get(node.severity, 0) + 1
            cloud_counts[node.cloud_provider] = cloud_counts.get(node.cloud_provider, 0) + 1
        
        return {
            "total_nodes": len(self.nodes),
            "root_nodes": len(self.root_nodes),
            "process_type_distribution": process_types,
            "severity_distribution": severity_counts,
            "cloud_distribution": cloud_counts,
        }


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

if __name__ == "__main__":
    generator = ProcessTreeGenerator()
    
    # Simulate embedding attractor attack on AWS
    aws_attack = generator.generate_attack_tree(
        attack_scenario="embedding_attractor",
        cloud_provider="aws",
        attack_metadata={
            "corpus_bucket": "llm-rag-ps-aws-corpus-a1b2c3d4",
            "vector_store_id": "faiss_index_aws",
            "doc_count": 5,
            "drift_score": 0.45,
            "radius": 3,
            "method": "api_injection",
            "source_ip": "203.0.113.42",
        }
    )
    
    # Simulate defender response
    defender_response = generator.generate_defender_tree(
        attack_tree=aws_attack,
        detection_metadata={
            "detection_delay_seconds": 45,
            "vectors_scanned": 1000,
            "baseline_hash": "abc123def456",
            "drift_score": 0.45,
            "threshold": 0.3,
            "confidence": 0.92,
            "doc_ids": ["doc1", "doc2", "doc3", "doc4", "doc5"],
            "quarantine_bucket": "llm-rag-ps-aws-quarantine-a1b2c3d4",
            "backup_timestamp": "2026-01-03T10:00:00Z",
            "restore_count": 995,
        }
    )
    
    # Export results
    json_path = generator.export_to_json()
    mermaid_path = generator.export_to_mermaid()
    
    print(f"\n✅ Process tree generation complete!")
    print(f"📊 Statistics: {generator._calculate_statistics()}")
