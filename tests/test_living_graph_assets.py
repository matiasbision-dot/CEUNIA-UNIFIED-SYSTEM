import re
import shutil
import subprocess
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path


APP = Path(__file__).resolve().parents[1] / "apps" / "ceunia-living-graph" / "index.html"


class LivingGraphHTMLParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.scripts = []
        self._in_script = False
        self._script_parts = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "script":
            self._in_script = True
            self._script_parts = []

    def handle_data(self, data):
        if self._in_script:
            self._script_parts.append(data)

    def handle_endtag(self, tag):
        if tag == "script" and self._in_script:
            self.scripts.append("".join(self._script_parts))
            self._in_script = False


class TestLivingGraphAssets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = APP.read_text(encoding="utf-8")
        cls.parser = LivingGraphHTMLParser()
        cls.parser.feed(cls.html)

    def test_required_interface_controls_exist(self):
        required = {
            "graph", "search", "domainFilter", "statusFilter", "discover",
            "nodeForm", "export", "importToggle", "fileInput", "reset",
            "detail", "proposals",
        }
        self.assertTrue(required.issubset(self.parser.ids))

    def test_local_first_and_import_export_contract_present(self):
        self.assertIn("ceunia.living-graph.v1", self.html)
        self.assertIn("localStorage", self.html)
        self.assertIn("JSON.stringify(graph", self.html)
        self.assertIn("validate(candidate)", self.html)
        self.assertNotRegex(self.html, r"<script[^>]+src=")
        self.assertNotRegex(self.html, r"\b(fetch|XMLHttpRequest|WebSocket)\s*\(")

    def test_seed_covers_core_domains(self):
        for domain in ("ideas", "mathematics", "consciousness", "technology", "projects", "business", "evidence"):
            self.assertIn('domain:"' + domain + '"', self.html)

    def test_embedded_javascript_syntax(self):
        self.assertTrue(self.parser.scripts, "Expected an embedded application script")
        node = shutil.which("node")
        if not node:
            self.skipTest("Node.js is not installed; browser syntax check is delegated to CI environment")
        with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as handle:
            handle.write(self.parser.scripts[-1])
            temp_path = handle.name
        try:
            result = subprocess.run([node, "--check", temp_path], capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, 0, result.stderr)
        finally:
            Path(temp_path).unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
