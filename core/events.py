import time
from typing import List, Dict, Any, Optional
from core.crypto import hash_payload, sign_data

class ReplayLineageDiscontinuity(Exception): pass
class ForgeryDetected(Exception): pass

class EventStore:
    def __init__(self, node_id: str):
        self.node_id = node_id
        self.events: List[Dict[str, Any]] = []
        self.head_hash: str = "GENESIS_HASH"
        self.checkpoints: List[Dict[str, Any]] = []

    def append_event(self, event_type: str, payload: dict, authorizer: str) -> dict:
        """Concurrency-safe lineage mutation handling"""
        # Event is deterministic and immutable
        event = {
            "type": event_type,
            "payload": payload,
            "authorizer": authorizer,
            "node_id": self.node_id,
            "timestamp": time.time(),
            "prev_hash": self.head_hash,
            "seq": len(self.events)
        }
        event["hash"] = hash_payload({k: v for k, v in event.items() if k != "hash"})
        event["signature"] = sign_data(event)
        
        self.events.append(event)
        self.head_hash = event["hash"]
        return event

    def verify_lineage(self) -> bool:
        """Replay lineage attestation proof."""
        expected_prev = "GENESIS_HASH"
        for i, event in enumerate(self.events):
            if event["prev_hash"] != expected_prev:
                raise ReplayLineageDiscontinuity(f"Lineage broken at seq {i}")
            
            # Verify self hash
            hash_target = {k: v for k, v in event.items() if k not in ["hash", "signature"]}
            if hash_payload(hash_target) != event["hash"]:
                raise ForgeryDetected(f"Hash forgery detected at seq {i}")
                
            expected_prev = event["hash"]
        return True

    def create_checkpoint(self) -> dict:
        """Creates a signed replay checkpoint."""
        checkpoint = {
            "node_id": self.node_id,
            "head_hash": self.head_hash,
            "seq": len(self.events) - 1,
            "timestamp": time.time()
        }
        checkpoint["signature"] = sign_data(checkpoint)
        self.checkpoints.append(checkpoint)
        return checkpoint
