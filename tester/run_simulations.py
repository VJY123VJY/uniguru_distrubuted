import time
import json
import traceback
from core.events import EventStore, ForgeryDetected
from isha.governance import SemanticGovernanceError
from raj_prajapati.enforcement import DeterministicEnforcement
from raj_prajapati.trust import DownstreamTrustGating, TrustBoundaryError
from mitra.orchestration import DistributedOrchestration, OrchestrationError
from mitra.reconstruction import ReplayReconstruction
from isha.observability import ObservabilityTelemetry

def run_tests():
    print("--- STARTING DETERMINISTIC REPLAY & FAILURE-STATE HARDENING TESTS ---")

    # 1. Normal Lineage & Mutation Race Condition
    print("\n[TEST] Normal Lineage & Concurrency Safe Mutations")
    store1 = EventStore("NODE_1")
    enforcer1 = DeterministicEnforcement(store1)
    
    import threading
    def worker(i):
        enforcer1.execute_mutation("UPDATE_SEMANTICS", {"val": i, "schema_version": i}, "SYSTEM_CORE")
        
    threads = [threading.Thread(target=worker, args=(i,)) for i in range(1, 10)]
    for t in threads: t.start()
    for t in threads: t.join()
    
    assert store1.verify_lineage() == True
    print("SUCCESS: Lineage valid after concurrent mutations.")

    # 2. Forged Replay Chain
    print("\n[TEST] Forged Replay Chain")
    store2 = EventStore("NODE_2")
    enforcer2 = DeterministicEnforcement(store2)
    enforcer2.execute_mutation("INIT", {"schema_version": 1}, "SYSTEM_CORE")
    
    # Tamper with the event
    store2.events[0]["payload"]["schema_version"] = 999
    
    try:
        store2.verify_lineage()
        print("FAIL: Forgery not detected.")
    except ForgeryDetected as e:
        print(f"SUCCESS: Forgery detected -> {e}")

    # 3. Checkpoint Tampering & Downstream Trust Failure
    print("\n[TEST] Checkpoint Tampering & Downstream Trust")
    cp = store1.create_checkpoint()
    cp["head_hash"] = "TAMPERED_HASH"
    
    try:
        DistributedOrchestration.verify_quorum_replay([cp, cp], 2)
        print("FAIL: Tampered checkpoint accepted.")
    except OrchestrationError as e:
        print(f"SUCCESS: Tampered checkpoint rejected -> {e}")

    # 4. Partial Replay Recovery & Inconsistent Node Reconstruction
    print("\n[TEST] Partial Replay Recovery")
    store_healthy = EventStore("NODE_HEALTHY")
    enforcer_h = DeterministicEnforcement(store_healthy)
    enforcer_h.execute_mutation("STEP_1", {"schema_version": 1}, "SYSTEM_CORE")
    enforcer_h.execute_mutation("STEP_2", {"schema_version": 2}, "SYSTEM_CORE")
    
    store_broken = EventStore("NODE_BROKEN")
    enforcer_b = DeterministicEnforcement(store_broken)
    enforcer_b.execute_mutation("STEP_1", {"schema_version": 1}, "SYSTEM_CORE")
    
    # Tamper broken node
    store_broken.events[0]["payload"]["tampered"] = True
    
    reconstructor = ReplayReconstruction(store_broken)
    reconstructor.reconstruct_from_peers(store_healthy.events)
    
    assert store_broken.verify_lineage() == True
    assert len(store_broken.events) == 2
    print("SUCCESS: Corrupted node isolated, rolled back, and reconstructed from peers.")
    
    # 5. Semantic Drift / Mutation Authorization Failure
    print("\n[TEST] Semantic Drift & Mutation Authorization")
    try:
        enforcer_h.execute_mutation("HACK", {"schema_version": 99}, "UNAUTHORIZED_USER")
        print("FAIL: Unauthorized mutation succeeded.")
    except SemanticGovernanceError as e:
        print(f"SUCCESS: Authorization failure caught -> {e}")
        
    try:
        enforcer_h.execute_mutation("DOWNGRADE", {"schema_version": 0}, "SYSTEM_CORE")
        print("FAIL: Semantic downgrade succeeded.")
    except SemanticGovernanceError as e:
        print(f"SUCCESS: Semantic drift caught -> {e}")

    print("\n--- ALL TESTS COMPLETED SUCCESSFULLY ---")

if __name__ == "__main__":
    run_tests()
