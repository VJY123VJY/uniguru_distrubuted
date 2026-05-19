import hashlib
import json
import time
from typing import Any, Dict

SECRET_KEY = "sovereign_trust_anchor_v1"

def hash_payload(payload: Dict[str, Any]) -> str:
    """Deterministically hash a payload."""
    serialized = json.dumps(payload, sort_keys=True).encode('utf-8')
    return hashlib.sha256(serialized).hexdigest()

def sign_data(data: Dict[str, Any], secret: str = SECRET_KEY) -> str:
    """Generate a cryptographic signature for data."""
    to_sign = {
        "data": data,
        "secret": secret
    }
    return hash_payload(to_sign)

def verify_signature(data: Dict[str, Any], signature: str, secret: str = SECRET_KEY) -> bool:
    """Verify the authenticity of a signature."""
    return sign_data(data, secret) == signature

def create_merkle_root(hashes: list[str]) -> str:
    """Create a simple merkle root from a list of hashes for quorum consensus."""
    if not hashes:
        return hash_payload({"empty": True})
    current_level = hashes
    while len(current_level) > 1:
        next_level = []
        for i in range(0, len(current_level), 2):
            if i + 1 < len(current_level):
                combined = current_level[i] + current_level[i+1]
            else:
                combined = current_level[i] + current_level[i]
            next_level.append(hash_payload({"pair": combined}))
        current_level = next_level
    return current_level[0]
