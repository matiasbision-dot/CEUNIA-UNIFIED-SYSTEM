import json
import unittest

from ceunia.music_third_order import (
    Correspondence, MultimodalCue, MusicThirdOrderScore,
    record_music_score_hypothesis,
)
from ceunia.neogenesis_runtime import NeogenesisRuntime


def sample_score(order=3):
    return MusicThirdOrderScore(
        score_id="mt3-demo-001",
        title="Correspondencia rítmico-lumínica",
        intent="Explorar una representación multimodal sincronizada",
        order_level=order,
        criteria_version="MT3-OMEGA-1.0",
        cues=(
            MultimodalCue("cue-1", 0, 500, {
                "sound": {"pitch_hz": 440.0, "timbre": "sine"},
                "rhythm": {"pulse": 1, "unit": "quarter"},
                "mathematical": {"ratio": 2.0, "pattern": "1:2"},
                "light": {"hue_degrees": 210, "intensity": 0.5},
                "temporal": {"offset_ms": 0, "clock": "score"},
            }),
            MultimodalCue("cue-2", 500, 500, {
                "sound": {"pitch_hz": 880.0, "timbre": "sine"},
                "rhythm": {"pulse": 2, "unit": "quarter"},
                "mathematical": {"ratio": 2.0, "pattern": "1:2"},
                "light": {"hue_degrees": 240, "intensity": 0.7},
                "temporal": {"offset_ms": 500, "clock": "score"},
            }),
        ),
        correspondences=(
            Correspondence("rel-1", "sound", "mathematical", "frequency ratio maps to numeric ratio", "design-rule:1"),
            Correspondence("rel-2", "rhythm", "temporal", "pulse position maps to score offset", "design-rule:2"),
            Correspondence("rel-3", "sound", "light", "pitch class maps to a declared hue table", "mapping-table:1"),
        ),
        meta_observation=(
            {"observer": "CEUNIA meta-observer",
             "review_question": "Do channel mappings preserve the declared pattern?",
             "revision_policy": "Version mapping changes; retain prior score and evidence."}
            if order == 3 else None
        ),
        declared_author="Néstor Matías de la Peña",
        source_reference="ceunia-research:music-third-order",
    )


class MusicThirdOrderTests(unittest.TestCase):
    def test_third_order_requires_meta_observation_contract(self):
        score = sample_score()
        score.validate()
        invalid = MusicThirdOrderScore(**{**score.__dict__, "meta_observation": None})
        with self.assertRaisesRegex(ValueError, "third_order_requires_meta_observation"):
            invalid.validate()

    def test_score_is_deterministic_and_preserves_modal_correspondences(self):
        score = sample_score()
        self.assertEqual(score.sha256(), sample_score().sha256())
        payload = score.to_payload()
        self.assertEqual(set(payload["cues"][0]["channels"]), {
            "sound", "rhythm", "mathematical", "light", "temporal"
        })
        self.assertEqual(len(payload["correspondences"]), 3)

    def test_invalid_channels_times_and_duplicate_ids_rejected(self):
        cue = MultimodalCue("bad", -1, 0, {"sound": {"pitch": 440}, "unknown": {"x": 1}})
        with self.assertRaises(ValueError):
            cue.validate()
        score = sample_score()
        duplicate = MusicThirdOrderScore(**{
            **score.__dict__, "cues": (score.cues[0], score.cues[0])
        })
        with self.assertRaisesRegex(ValueError, "duplicate_cue_id"):
            duplicate.validate()

    def test_score_enters_neogenesis_as_hypothesis_not_action(self):
        runtime = NeogenesisRuntime()
        event = record_music_score_hypothesis(
            runtime, sample_score(), occurred_at_utc="2026-12-30T12:30:00Z"
        )
        self.assertEqual(event.kind, "hypothesis")
        payload = json.loads(event.content)
        self.assertEqual(payload["universality_status"], "hypothesis_not_established")
        self.assertEqual(payload["adoption_status"], "not_adopted")
        self.assertEqual(payload["authorization_status"], "not_granted")
        self.assertEqual(payload["execution_status"], "not_executed")
        self.assertEqual(len(runtime.events), 1)

    def test_same_score_replay_is_idempotent(self):
        runtime = NeogenesisRuntime()
        score = sample_score()
        first = record_music_score_hypothesis(
            runtime, score, occurred_at_utc="2026-12-30T12:30:00Z"
        )
        second = record_music_score_hypothesis(
            runtime, score, occurred_at_utc="2026-12-30T12:31:00Z"
        )
        self.assertEqual(first.digest, second.digest)
        self.assertEqual(len(runtime.events), 1)


if __name__ == "__main__":
    unittest.main()
