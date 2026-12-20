import json
import re
import shutil
import subprocess
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "apps" / "ceunia-living-graph" / "index.html"
INVENTORY = ROOT / "apps" / "ceunia-living-graph" / "inventory.js"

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
        cls.inventory_js = INVENTORY.read_text(encoding="utf-8")
        cls.parser = LivingGraphHTMLParser()
        cls.parser.feed(cls.html)
    def test_required_interface_controls_exist(self):
        required = {"graph","search","domainFilter","statusFilter","discover","nodeForm","export","importToggle","fileInput","reset","detail","proposals"}
        self.assertTrue(required.issubset(self.parser.ids))
    def test_local_first_contract_and_recursive_features(self):
        self.assertIn("ceunia.living-graph.v1.1", self.html)
        self.assertIn("localStorage", self.html)
        self.assertIn("validate(candidate)", self.html)
        self.assertIn("exportSubgraph", self.html)
        self.assertIn("generateOpportunity", self.html)
        self.assertEqual(re.findall(r'<script[^>]+src="([^"]+)"', self.html), ["./inventory.js"])
        self.assertNotRegex(self.html, r"\b(fetch|XMLHttpRequest|WebSocket)\s*\(")
    def test_all_indexed_documents_are_in_inventory(self):
        match = re.search(r"window\.CEUNIA_GRAPH_INVENTORY\s*=\s*(\[.*\]);\s*$", self.inventory_js, re.S)
        self.assertIsNotNone(match)
        docs = json.loads(match.group(1))
        self.assertEqual(len(docs), 110)
        self.assertEqual(len({d["path"] for d in docs}), 110)
        self.assertTrue({"ideas","mathematics","consciousness","technology","projects","business","evidence"}.issubset({d["domain"] for d in docs}))
        for doc in docs:
            self.assertTrue((ROOT / doc["path"]).exists(), doc["path"])
    def test_embedded_javascript_syntax(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("Node.js not installed; syntax check is run in GitHub Actions.")
        scripts = [self.inventory_js] + [s for s in self.parser.scripts if s.strip()]
        for script in scripts:
            with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as handle:
                handle.write(script)
                temp_path = handle.name
            try:
                result = subprocess.run([node, "--check", temp_path], capture_output=True, text=True, check=False)
                self.assertEqual(result.returncode, 0, result.stderr)
            finally:
                Path(temp_path).unlink(missing_ok=True)

if __name__ == "__main__":
    unittest.main()
