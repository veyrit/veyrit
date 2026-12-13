"""All test writes go to a disposable candidate without repository metadata."""

import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

SOURCE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SOURCE / "scripts"))
import build_profile as build
import verify_profile as gate


class CopyCase(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.root = shutil.copytree(SOURCE, Path(folder) / "profile", ignore=shutil.ignore_patterns(".git"))
        self.registry = self.root / gate.REGISTRY
        self.data = json.loads(self.registry.read_bytes())
        self.systems = self.data["systems"]
        self.hub = self.data["case_study_hub"]
        self.readme = self.root / "README.md"
        self.claims = self.root / gate.CLAIMS

    def reject(self, pattern):
        with self.assertRaisesRegex(gate.Violation, pattern):
            gate.verify(self.root)

    def change(self, path, old, new):
        text = path.read_text()
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1))
