from examples.ceunia_public_demo import run_demo


def test_public_demo_proves_local_interoperability_and_offline_evidence_flow():
    result = run_demo()

    assert result["network_calls"] == 0
    assert result["external_actions"] == 0
    assert result["agent_handoff"]["prepared_without_execution"] is True
    assert result["agent_handoff"]["trace_id_preserved"] is True
    assert result["agent_handoff"]["handler_invoked_after_grant"] is True
    assert result["transport"]["accepted"] is True
    assert result["transport"]["trace_id_preserved"] is True
    assert result["offline_continuity"]["local_hash_chain_valid"] is True
    assert result["offline_continuity"]["learning_chain_valid"] is True
    assert result["offline_continuity"]["evidence_level"] == "unknown"
    assert result["offline_continuity"]["action_execution"] == "NOT_PERFORMED"
