from typing import Dict, Any
from isha.observability import ObservabilityTelemetry

class SemanticGovernanceError(Exception): pass

class SemanticGovernance:
    """Isha - Semantic Governance & Observability"""

    @staticmethod
    def validate_mutation_authority(payload: Dict[str, Any], authorizer: str):
        """Ensures that mutations come from authorized governance boundaries."""
        if not authorizer or authorizer not in ["SYSTEM_CORE", "RAJ_PRAJAPATI", "AUTHORIZED_ADMIN"]:
            raise SemanticGovernanceError(f"Unauthorized mutation attempt by {authorizer}")
            
    @staticmethod
    def detect_semantic_drift(event: Dict[str, Any], previous_state: Dict[str, Any]):
        """Detects contradiction or semantic drift in state mutation."""
        if "schema_version" in event["payload"] and "schema_version" in previous_state:
            if event["payload"]["schema_version"] < previous_state["schema_version"]:
                raise SemanticGovernanceError("Semantic downgrade detected. Drift is disallowed.")

    @staticmethod
    def enforce_lineage_continuity(event: Dict[str, Any], expected_prev_hash: str):
        """Governance check on deterministic lineage continuity."""
        if event["prev_hash"] != expected_prev_hash:
            ObservabilityTelemetry.emit_lineage_discontinuity(
                node_id=event.get("node_id", "UNKNOWN"),
                expected_hash=expected_prev_hash,
                actual_hash=event["prev_hash"]
            )
            raise SemanticGovernanceError("Lineage discontinuity detected.")
