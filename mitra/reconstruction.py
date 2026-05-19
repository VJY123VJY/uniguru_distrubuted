from typing import List, Dict, Any
from core.events import EventStore, ReplayLineageDiscontinuity, ForgeryDetected
from isha.observability import ObservabilityTelemetry
from isha.governance import SemanticGovernance

class ReconstructionError(Exception): pass

class ReplayReconstruction:
    """Mitra - Semantic Reconstruction & Recovery Engine"""
    
    def __init__(self, target_store: EventStore):
        self.store = target_store
        
    def reconstruct_from_peers(self, peer_events: List[Dict[str, Any]]):
        """Distributed semantic reconstruction flow."""
        ObservabilityTelemetry.emit_reconstruction_trace(self.store.node_id, "START_RECONSTRUCTION", f"Events: {len(peer_events)}")
        
        peer_events.sort(key=lambda e: e["seq"])
        
        # Rollback current store if head is out of sync or corrupted
        try:
            self.store.verify_lineage()
        except (ReplayLineageDiscontinuity, ForgeryDetected) as e:
            ObservabilityTelemetry.emit_corruption_detection(self.store.node_id, -1, str(e))
            self._isolate_and_rollback()
        
        # Apply missing events
        applied_count = 0
        for event in peer_events:
            if event["seq"] > len(self.store.events) - 1:
                # We need to append this
                self._safe_append_reconstructed(event)
                applied_count += 1
                
        ObservabilityTelemetry.emit_reconstruction_trace(self.store.node_id, "FINISH_RECONSTRUCTION", f"Applied: {applied_count}")
        
    def _isolate_and_rollback(self):
        """Lineage-safe rollback restoration and corruption isolation handling."""
        ObservabilityTelemetry.emit_reconstruction_trace(self.store.node_id, "ROLLBACK", "Isolating corrupted state and resetting to GENESIS")
        # In a real system, we'd roll back to last valid signed checkpoint. 
        # Here we hard reset to genesis for deterministic replay from scratch.
        self.store.events.clear()
        self.store.head_hash = "GENESIS_HASH"
        
    def _safe_append_reconstructed(self, event: Dict[str, Any]):
        """Safely append a reconstructed event without blindly trusting."""
        SemanticGovernance.enforce_lineage_continuity(event, self.store.head_hash)
        
        # Validate event internally
        # We simulate appending without going through Enforcement which enforces active authority.
        self.store.events.append(event)
        self.store.head_hash = event["hash"]
