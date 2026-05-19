import json
from datetime import datetime
from typing import Any, Dict

class ObservabilityTelemetry:
    """Isha - Semantic Governance & Observability"""
    
    @staticmethod
    def _emit(event_type: str, data: Dict[str, Any]):
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": event_type,
            "data": data
        }
        print(f"[ISHA_OBSERVABILITY] {json.dumps(log_entry)}")

    @classmethod
    def emit_replay_integrity(cls, node_id: str, status: str, head_hash: str):
        cls._emit("REPLAY_INTEGRITY", {"node_id": node_id, "status": status, "head_hash": head_hash})

    @classmethod
    def emit_reconstruction_trace(cls, node_id: str, action: str, details: str):
        cls._emit("RECONSTRUCTION_TRACE", {"node_id": node_id, "action": action, "details": details})

    @classmethod
    def emit_corruption_detection(cls, node_id: str, seq: int, reason: str):
        cls._emit("CORRUPTION_DETECTED", {"node_id": node_id, "seq": seq, "reason": reason})

    @classmethod
    def emit_trust_degradation(cls, node_id: str, target: str, reason: str):
        cls._emit("TRUST_DEGRADATION", {"node_id": node_id, "target": target, "reason": reason})

    @classmethod
    def emit_lineage_discontinuity(cls, node_id: str, expected_hash: str, actual_hash: str):
        cls._emit("LINEAGE_DISCONTINUITY", {
            "node_id": node_id, 
            "expected_prev_hash": expected_hash, 
            "actual_prev_hash": actual_hash
        })
