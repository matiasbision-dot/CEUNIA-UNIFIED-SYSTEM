import os
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from core.agents.enterprise_watch import AgentAction, AgentLedger, ClockSource, RepositoryFusionAgent, RepositorySnapshot, SynchronizedClock, SynchronizedInstant, build_company_watch_agents

class AgentTests(unittest.TestCase):
 def setUp(self): self.now=datetime(2026,12,15,12,0,tzinfo=timezone.utc); self.clock=SynchronizedClock(lambda:SynchronizedInstant(self.now,ClockSource.TICE))
 def test_roster(self):
  agents=build_company_watch_agents(self.clock); self.assertGreaterEqual(len(agents),10); self.assertIn('openai',agents); self.assertIn('microsoft',agents); self.assertIn('mercado_pago',agents); self.assertIsNot(agents['openai'],agents['microsoft'])
 def test_clock_provenance(self): self.assertEqual(self.clock.now().source,ClockSource.TICE); self.assertEqual(SynchronizedClock().now().source,ClockSource.UTC_FALLBACK)
 def test_cadence(self):
  a=build_company_watch_agents(self.clock)['openai']; self.assertTrue(a.due(None)); self.assertFalse(a.due(self.now)); self.assertTrue(a.due(self.now-timedelta(hours=7)))
 def test_observation(self):
  e=build_company_watch_agents(self.clock)['github'].record('API update','New API capability','https://docs.github.com/example',0.9); self.assertEqual(e.clock_source,ClockSource.TICE); self.assertEqual(e.action,AgentAction.PROPOSE); self.assertEqual(len(e.evidence_hash),64)
 def test_invalid_observation(self):
  a=build_company_watch_agents(self.clock)['openai']
  with self.assertRaises(ValueError): a.record('x','y','http://insecure.example',0.5)
  with self.assertRaises(ValueError): a.record('x','y','https://example.com',1.1)
 def test_fusion_never_merges(self):
  a=RepositorySnapshot('org/a','main','a1',self.now,'passed','verified'); b=RepositorySnapshot('org/b','feature','b2',self.now,'passed','verified'); p=RepositoryFusionAgent().compare(a,b); self.assertEqual(p.action,AgentAction.PROPOSE); self.assertTrue(p.requires_human_review); self.assertFalse(p.auto_merge_allowed)
 def test_unverified_flagged(self):
  a=RepositorySnapshot('org/a','main','a1',self.now); b=RepositorySnapshot('org/b','feature','b2',self.now); p=RepositoryFusionAgent().compare(a,b); self.assertIn('evidence_level_not_verified',p.reasons); self.assertIn('tests_not_confirmed_passed',p.reasons)
 def test_ledger_dedup(self):
  with tempfile.TemporaryDirectory() as d:
   l=AgentLedger(os.path.join(d,'agents.sqlite3')); t=self.clock.now(); self.assertTrue(l.append('openai','watch','hash1',t,{'topic':'API'})); self.assertFalse(l.append('openai','watch','hash1',t,{'topic':'API'}))

if __name__=='__main__': unittest.main()
