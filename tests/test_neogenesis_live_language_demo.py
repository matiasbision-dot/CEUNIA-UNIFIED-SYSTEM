import unittest

from examples.neogenesis_live_language_demo import run_demo


class NeogenesisLiveLanguageDemoTests(unittest.TestCase):
    def test_lexical_and_music_inputs_share_one_runtime_and_metaobserver(self):
        result = run_demo()
        self.assertEqual(result["runtime_mode"], "volatile_demo_only")
        self.assertEqual(result["event_count"], 2)
        self.assertEqual(len(result["events"]), 2)
        self.assertTrue(result["lexical_recorded"])
        self.assertEqual(result["meta_observation"]["order"], 3)
        self.assertEqual(result["meta_observation"]["observation_count"], 2)
        self.assertEqual(result["meta_observation"]["unknown_count"], 2)
        self.assertEqual(result["meta_observation"]["negative_count"], 0)
        self.assertEqual(result["adoption_status"], "not_adopted")
        self.assertEqual(result["authorization_status"], "not_granted")
        self.assertEqual(result["execution_status"], "not_executed")
        self.assertEqual({item["kind"] for item in result["events"]}, {"hypothesis"})


if __name__ == "__main__":
    unittest.main()
