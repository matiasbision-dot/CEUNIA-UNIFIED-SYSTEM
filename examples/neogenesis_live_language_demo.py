"""End-to-end local demo: NEOLEX + Music Third Order -> Neogenesis -> Ω³ observer.

This example uses an in-memory runtime by default. When the caller supplies an
existing LivingMemoryEngine, it attaches to that shared ledger and supports replay.
It does not create a second database or claim audio decoding, device control,
universal comprehension, or automatic adoption.
"""
from __future__ import annotations

from ceunia.integration.neogenesis_meta_observer import observe_neogenesis_runtime
from ceunia.music_third_order import (
    Correspondence,
    MultimodalCue,
    MusicThirdOrderScore,
    record_music_score_hypothesis,
)
from ceunia.neogenesis_runtime import NeogenesisRuntime
from ceunia.neogenesis_persistence import NeogenesisLedgerAdapter
from ceunia.neolex import propose_candidate
from ceunia.neolex_neogenesis import record_lexical_candidate


def run_demo(memory_engine=None) -> dict:
    """Run in memory by default, or attach the existing shared Living Memory ledger.

    The caller owns the ledger lifecycle, consent policy, access controls and backup.
    No second database is created by this demo.
    """
    runtime = NeogenesisRuntime()
    persistence = None
    if memory_engine is not None:
        persistence = NeogenesisLedgerAdapter(memory_engine)
        persistence.restore_runtime(runtime)

    lexical_candidate = propose_candidate(
        term="Neoglosia",
        definition="Generación y exploración de vocablos para conceptos emergentes.",
        formation="neo- + -glosia",
        context="CEUNIA METALEXICON Ω",
        related_terms=("neogénesis", "metasemántica"),
        possibilities=("nombrar fenómenos", "abrir nuevas interpretaciones"),
        created_at_utc="2026-12-30T12:00:00Z",
    )
    lexical_result = record_lexical_candidate(
        runtime,
        lexical_candidate,
        occurred_at_utc="2026-12-30T12:01:00Z",
        source_reference="experiment:CEUNIA_AFTERLIGHTS_EV7_METALEXICON_OMEGA",
    )

    score = MusicThirdOrderScore(
        score_id="ceunia-mt3-live-demo-001",
        title="Pulso, proporción y correspondencia lumínica",
        intent="Representar un patrón temporal compartido entre canales.",
        order_level=3,
        criteria_version="MT3-OMEGA-1.0",
        cues=(
            MultimodalCue("pulse-1", 0, 500, {
                "sound": {"pitch_hz": 440.0, "timbre": "sine"},
                "rhythm": {"pulse": 1, "unit": "quarter"},
                "mathematical": {"ratio": 1.0, "pattern": "1:2"},
                "light": {"hue_degrees": 210, "intensity": 0.5},
                "temporal": {"offset_ms": 0, "clock": "score"},
            }),
            MultimodalCue("pulse-2", 500, 500, {
                "sound": {"pitch_hz": 880.0, "timbre": "sine"},
                "rhythm": {"pulse": 2, "unit": "quarter"},
                "mathematical": {"ratio": 2.0, "pattern": "1:2"},
                "light": {"hue_degrees": 240, "intensity": 0.7},
                "temporal": {"offset_ms": 500, "clock": "score"},
            }),
        ),
        correspondences=(
            Correspondence(
                "frequency-ratio",
                "sound",
                "mathematical",
                "Frequency ratio is represented by the numeric ratio.",
                "demo-rule:frequency-ratio",
            ),
            Correspondence(
                "pulse-time",
                "rhythm",
                "temporal",
                "Pulse position maps to the score time offset.",
                "demo-rule:pulse-time",
            ),
            Correspondence(
                "pitch-light",
                "sound",
                "light",
                "Pitch class maps through an explicit hue table.",
                "demo-rule:pitch-light",
            ),
        ),
        meta_observation={
            "observer": "CEUNIA meta-observer",
            "review_question": "Do the declared mappings preserve the score pattern?",
            "revision_policy": "Version mapping changes and retain prior evidence.",
        },
        declared_author="Néstor Matías de la Peña",
        source_reference="ceunia-research:music-third-order",
    )
    music_event = record_music_score_hypothesis(
        runtime, score, occurred_at_utc="2026-12-30T12:02:00Z"
    )

    report = observe_neogenesis_runtime(runtime, order=3)
    return {
        "runtime_mode": "shared_living_memory_ledger" if persistence is not None else "volatile_demo_only",
        "persistence_verification": persistence.verify() if persistence is not None else None,
        "event_count": len(runtime.events),
        "events": [
            {
                "event_id": event.event_id,
                "kind": event.kind,
                "evidence_level": event.evidence_level,
                "digest": event.digest,
            }
            for event in runtime.events
        ],
        "lexical_candidate_id": lexical_candidate.candidate_id,
        "lexical_recorded": not lexical_result.already_recorded,
        "music_score_sha256": score.sha256(),
        "music_event_id": music_event.event_id,
        "meta_observation": {
            "order": report.order,
            "observation_count": report.observation_count,
            "unknown_count": report.unknown_count,
            "negative_count": report.negative_count,
            "source_digest": report.source_digest,
        },
        "adoption_status": "not_adopted",
        "authorization_status": "not_granted",
        "execution_status": "not_executed",
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run_demo(), ensure_ascii=False, indent=2))
