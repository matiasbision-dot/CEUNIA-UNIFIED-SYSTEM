import tempfile
import unittest
from pathlib import Path

from experiments.CEUNIA_METAPOTERCIA_NATIVE_AUDIT_OMEGA31 import (
    audit, read_native_csv,
)


class NativeMetaPoterciaAuditTests(unittest.TestCase):
    def _file(self, content):
        f = tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", suffix=".csv", delete=False)
        f.write(content)
        f.close()
        self.addCleanup(Path(f.name).unlink, missing_ok=True)
        return f.name

    def test_paired_seed_comparison_and_family_separation(self):
        path = self._file(
            "family,seed,arm,MAE\n"
            "smooth,1,Core,0.50\nsmooth,1,Core+Potercia,0.45\n"
            "smooth,2,Core,0.52\nsmooth,2,Core+Potercia,0.47\n"
            "abrupt,1,Core,0.60\nabrupt,1,Core+Potercia,0.65\n"
            "abrupt,2,Core,0.62\nabrupt,2,Core+Potercia,0.67\n"
        )
        report = audit(read_native_csv(path), iterations=500)
        smooth = report["families"]["smooth"]["Core+Potercia"]
        abrupt = report["families"]["abrupt"]["Core+Potercia"]
        self.assertEqual(smooth["descriptive_interpretation"], "improvement")
        self.assertEqual(abrupt["descriptive_interpretation"], "deterioration")
        self.assertEqual(smooth["paired_seeds"], 2)

    def test_duplicate_rows_rejected(self):
        row = "smooth,1,Core,0.5\n"
        with self.assertRaisesRegex(ValueError, "duplicate_family_seed_arm"):
            read_native_csv(self._file("family,seed,arm,MAE\n" + row + row))

    def test_missing_core_pairs_are_not_imputed(self):
        path = self._file(
            "family,seed,arm,MAE\n"
            "smooth,1,Core,0.5\nsmooth,1,Core+Potercia,0.4\n"
            "smooth,2,Core,0.5\n"
            "smooth,3,Core,0.5\nsmooth,3,Core+Potercia,0.4\n"
        )
        report = audit(read_native_csv(path), iterations=500)
        self.assertEqual(report["families"]["smooth"]["Core+Potercia"]["paired_seeds"], 2)


if __name__ == "__main__":
    unittest.main()
