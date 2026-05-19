from typing import List, Dict, Any
from core.crypto import create_merkle_root
from raj_prajapati.trust import DownstreamTrustGating
from isha.observability import ObservabilityTelemetry

class OrchestrationError(Exception): pass

class DistributedOrchestration:
    """Mitra - Orchestration & Consensus"""
    
    @staticmethod
    def verify_quorum_replay(checkpoints: List[Dict[str, Any]], required_quorum: int) -> bool:
        """Quorum-aware replay verification across distributed nodes."""
        valid_checkpoints = []
        for cp in checkpoints:
            if DownstreamTrustGating.validate_checkpoint_authenticity(cp):
                valid_checkpoints.append(cp)
            else:
                ObservabilityTelemetry.emit_trust_degradation(cp.get("node_id", "UNKNOWN"), "Checkpoint", "Invalid Signature")
                
        if len(valid_checkpoints) < required_quorum:
            raise OrchestrationError(f"Quorum not reached. Expected {required_quorum}, got {len(valid_checkpoints)}")
            
        # Group by head_hash
        hash_counts = {}
        for cp in valid_checkpoints:
            h = cp["head_hash"]
            hash_counts[h] = hash_counts.get(h, 0) + 1
            
        # Check if any hash reached quorum
        for h, count in hash_counts.items():
            if count >= required_quorum:
                return True
                
        raise OrchestrationError("Checkpoints validated, but distributed consensus not reached on head hash.")
        
    @staticmethod
    def reconcile_checkpoints(checkpoints: List[Dict[str, Any]]) -> str:
        """Checkpoint reconciliation logic."""
        # Finds the most advanced, valid checkpoint
        valid_checkpoints = [cp for cp in checkpoints if DownstreamTrustGating.validate_checkpoint_authenticity(cp)]
        if not valid_checkpoints:
            raise OrchestrationError("No valid checkpoints found for reconciliation.")
            
        valid_checkpoints.sort(key=lambda cp: cp["seq"], reverse=True)
        return valid_checkpoints[0]["head_hash"]
