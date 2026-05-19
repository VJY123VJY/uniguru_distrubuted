from typing import Dict, Any
from core.crypto import verify_signature

class TrustBoundaryError(Exception): pass

class DownstreamTrustGating:
    """Raj Prajapati - Downstream Trust Gating & Validation"""

    @staticmethod
    def validate_downstream_trust(event: Dict[str, Any]):
        """Ensure any event passed downstream is cryptographic authentic."""
        if "signature" not in event:
            raise TrustBoundaryError("Missing signature in event. Trust degraded.")
            
        is_valid = verify_signature({k: v for k, v in event.items() if k not in ["signature"]}, event["signature"])
        if not is_valid:
            raise TrustBoundaryError("Replay forgery resistance validation failed: invalid signature.")
        
    @staticmethod
    def validate_checkpoint_authenticity(checkpoint: Dict[str, Any]) -> bool:
        """Validates checkpoint signature."""
        if "signature" not in checkpoint:
            return False
            
        is_valid = verify_signature({k: v for k, v in checkpoint.items() if k not in ["signature"]}, checkpoint["signature"])
        return is_valid
