import threading
from typing import Dict, Any
from core.events import EventStore
from isha.governance import SemanticGovernance

class EnforcementError(Exception): pass

class DeterministicEnforcement:
    """Raj Prajapati - Enforcement & Deterministic Execution"""
    
    def __init__(self, event_store: EventStore):
        self.store = event_store
        self.mutation_lock = threading.Lock()
        
    def execute_mutation(self, event_type: str, payload: dict, authorizer: str) -> dict:
        """Concurrency-safe lineage mutation handling"""
        with self.mutation_lock:
            # 1. Authority Enforcement
            SemanticGovernance.validate_mutation_authority(payload, authorizer)
            
            # 2. Replay & Drift Enforcement
            current_state = self._build_ephemeral_state()
            SemanticGovernance.detect_semantic_drift({"payload": payload}, current_state)
            
            # 3. Commit to append-only store (deterministic append)
            event = self.store.append_event(event_type, payload, authorizer)
            return event

    def _build_ephemeral_state(self) -> dict:
        """Deterministically reconstruct current state to validate drift rules."""
        state = {"schema_version": 0}
        for event in self.store.get_events() if hasattr(self.store, 'get_events') else self.store.events:
            if "schema_version" in event["payload"]:
                state["schema_version"] = event["payload"]["schema_version"]
        return state
