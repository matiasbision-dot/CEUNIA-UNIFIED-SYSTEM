import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import ceunia_meta_code_omega as omega


class MetaCodeOmegaTests(unittest.TestCase):
    def test_cer_chain_serializes_numpy_scalars(self):
        events = [{"active": omega.np.bool_(True), "count": omega.np.int64(1)}]

        chain = omega.cer_chain(events)

        self.assertTrue(omega.verify_cer(chain))
        self.assertEqual(chain[0]["event"]["active"], True)
        self.assertEqual(chain[0]["event"]["count"], 1)

    def test_run_is_deterministic_for_core_metrics(self):
        timestamp = "2026-12-16T18:00:00+00:00"
        with TemporaryDirectory() as directory:
            first_path = Path(directory) / "first.json"
            second_path = Path(directory) / "second.json"
            first = omega.run(first_path, timestamp)
            second = omega.run(second_path, timestamp)
            self.assertTrue(first_path.exists())
            self.assertTrue(second_path.exists())

            for key in ("seed", "regime", "strategy", "integrated_coherence", "risk", "novelty"):
                self.assertEqual(first[key], second[key])
            self.assertTrue(first["cer_valid"])
            self.assertTrue(second["cer_valid"])
            self.assertTrue(first["tests"]["all_passed"])
            self.assertEqual(first["cer"], second["cer"])


if __name__ == "__main__":
    unittest.main()
