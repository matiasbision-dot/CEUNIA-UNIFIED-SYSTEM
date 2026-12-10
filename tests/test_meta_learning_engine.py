import json
import tempfile
import unittest
from pathlib import Path

from experiments.meta_learning_engine import (
    Episode, EpisodeMemory, compare_strategies, evaluate_holdout,
    punto_albedrio_review, verify_jsonl_chain,
)


class MetaLearningEngineTests(unittest.TestCase):
    def make_memory(self):
        memory = EpisodeMemory()
        for i in range(4):
            memory.add(Episode(f"a{i}", "reasoning", "steady", 0.8, split="validation"))
            memory.add(Episode(f"b{i}", "reasoning", "adaptive", 0.5, split="validation"))
        memory.add(Episode("t1", "transfer", "adaptive", 0.9, split="test"))
        return memory

    def test_validation_comparison_selects_lower_loss(self):
        result = compare_strategies(self.make_memory(), min_episodes=3)
        self.assertEqual(result["best"], "adaptive")
        self.assertEqual(result["status"], "comparable")

    def test_punto_albedrio_recommends_but_does_not_execute(self):
        review = punto_albedrio_review(self.make_memory(), "steady")
        self.assertEqual(review.action, "modify")
        self.assertEqual(review.selected_strategy, "adaptive")
        self.assertIn("independent test", review.reason)

    def test_insufficient_evidence_waits(self):
        memory = EpisodeMemory()
        memory.add(Episode("one", "f", "new", 0.1, split="validation"))
        review = punto_albedrio_review(memory, "old")
        self.assertEqual(review.action, "wait")
        self.assertEqual(review.selected_strategy, "old")

    def test_holdout_is_separate_from_validation_decision(self):
        memory = self.make_memory()
        before = punto_albedrio_review(memory, "steady")
        holdout = evaluate_holdout(memory, "adaptive")
        after = punto_albedrio_review(memory, "steady")
        self.assertEqual(before, after)
        self.assertEqual(holdout["status"], "descriptive_only")
        self.assertEqual(holdout["n"], 1)

    def test_holdout_splits_cannot_select_strategies(self):
        memory = self.make_memory()
        for split in ("test", "transfer"):
            with self.subTest(split=split):
                with self.assertRaisesRegex(ValueError, "holdout-only"):
                    compare_strategies(memory, split=split)

    def test_duplicate_ids_rejected(self):
        memory = EpisodeMemory()
        row = Episode("same", "f", "s", 0.2)
        memory.add(row)
        with self.assertRaises(ValueError):
            memory.add(row)

    def test_invalid_loss_rejected(self):
        with self.assertRaises(ValueError):
            Episode("bad", "f", "s", float("nan"))

    def test_hash_chain_detects_tampering(self):
        memory = self.make_memory()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "episodes.jsonl"
            memory.export_jsonl(path)
            self.assertTrue(verify_jsonl_chain(path))
            lines = path.read_text(encoding="utf-8").splitlines()
            record = json.loads(lines[0])
            record["episode"]["loss"] = 999
            lines[0] = json.dumps(record, sort_keys=True, separators=(",", ":"))
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            self.assertFalse(verify_jsonl_chain(path))


if __name__ == "__main__":
    unittest.main()
