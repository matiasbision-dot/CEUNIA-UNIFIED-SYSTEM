import unittest
from ceunia.omega11_decision_memory import Episode, DecisionMemory, export_records

def episode(i, context="drift", action="ABSTAIN", outcome="SUPPORTED"):
 return Episode(f"ep{i}",f"d{i}",context,action,outcome,(f"evidence{i}",),
                "reviewer-A",f"2026-12-01T10:0{i}:00Z","Reviewed with supporting evidence")

class Omega11Tests(unittest.TestCase):
 def setUp(self): self.memory=DecisionMemory()
 def test_append_and_read_only_view(self):
  self.assertEqual(self.memory.append(episode(1)),1)
  self.assertEqual(len(self.memory.episodes),1)
  self.assertIsInstance(self.memory.episodes,tuple)
 def test_duplicate_episode_rejected(self):
  self.memory.append(episode(1))
  with self.assertRaisesRegex(ValueError,"unique"): self.memory.append(episode(1))
 def test_recurrence_is_descriptive(self):
  self.memory.append(episode(1)); self.memory.append(episode(2))
  report=self.memory.analyze()
  self.assertEqual(report["recurrent_patterns"][0]["count"],2)
  self.assertEqual(report["learning_candidates"],[])
  self.assertFalse(report["automatic_learning"])
 def test_different_context_not_merged(self):
  self.memory.append(episode(1)); self.memory.append(episode(2,context="other"))
  self.assertEqual(self.memory.analyze()["recurrent_patterns"],[])
 def test_invalid_minimum_recurrence(self):
  with self.assertRaisesRegex(ValueError,"at_least_2"): self.memory.analyze(minimum_recurrence=1)
 def test_invalid_episode_rejected(self):
  bad=Episode("x","d","ctx","MAGIC","SUPPORTED",(),"reviewer","now","notes")
  with self.assertRaisesRegex(ValueError,"invalid_action"): self.memory.append(bad)
 def test_export_discloses_no_durability(self):
  self.memory.append(episode(1))
  out=export_records(self.memory)
  self.assertEqual(out["record_count"],1)
  self.assertEqual(out["durability"],"NOT_PROVIDED")
 def test_timestamp_and_evidence_types_are_strict(self):
  bad=Episode("x","d","ctx","WAIT","SUPPORTED",["e1"],"reviewer","2026-12-01T10:00:00","notes")
  with self.assertRaisesRegex(ValueError,"tuple_of_nonempty_strings"): self.memory.append(bad)
  bad=Episode("x","d","ctx","WAIT","SUPPORTED",(),"reviewer","2026-12-01T10:00:00","notes")
  with self.assertRaisesRegex(ValueError,"timezone"): self.memory.append(bad)
 def test_append_and_export_types_are_strict(self):
  with self.assertRaisesRegex(ValueError,"episode_must_be"): self.memory.append(object())
  with self.assertRaisesRegex(ValueError,"memory_must_be"): export_records(object())
  with self.assertRaisesRegex(ValueError,"integer_at_least_2"): self.memory.analyze(minimum_recurrence=True)
 def test_no_automatic_permission_or_model_changes(self):
  self.memory.append(episode(1))
  guard=self.memory.analyze()["guardrails"]
  self.assertFalse(guard["model_updated"])
  self.assertFalse(guard["permissions_changed"])
  self.assertFalse(guard["autonomy_changed"])
if __name__=="__main__": unittest.main()
