"""Tests for the scripts. They run in a temporary copy, so the repo is never changed.

Usage: python tests/test_scripts.py
"""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


class ScriptsTest(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.folder)
        self.nexus = self.folder / "my nexus"  # a space, because real folders have them
        shutil.copytree(REPO, self.nexus, ignore=shutil.ignore_patterns(".git", "run*", "__pycache__"))
        self.project = self.folder / "project"
        self.project.mkdir()

    def run_script(self, script, *args, ok=True):
        result = subprocess.run([sys.executable, str(self.nexus / "scripts" / script), *args],
                                capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(result.returncode == 0, ok, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def test_resolve_prints_the_branch_from_global_down(self):
        text = self.run_script("resolve.py", "bread")
        order = [text.index(f"--- {name} ---") for name in ("global", "kitchen", "kitchen/baking")]
        self.assertEqual(order, sorted(order))
        self.assertNotIn("--- service ---", text)

    def test_resolve_prints_shared_folders_once(self):
        text = self.run_script("resolve.py", "bread,", "coffee")
        self.assertEqual(text.count("--- kitchen ---"), 1)

    def test_unknown_topic_lists_the_topics(self):
        self.assertIn("kitchen/baking", self.run_script("resolve.py", "tea", ok=False))

    def test_from_template_to_connected_project(self):
        self.run_script("nexus.py", "start")
        self.assertFalse((self.nexus / "kitchen").exists())
        self.run_script("nexus.py", "add", "work/reports", "--names", "report, memo", "--about", "Weekly reports")
        self.run_script("nexus.py", "add", "home", "--names", "house")
        self.run_script("nexus.py", "add", "work/email")
        self.assertIn("5 topics", self.run_script("check.py"))
        self.run_script("nexus.py", "connect", "memo", str(self.project))
        lines = [line for line in (self.project / "CLAUDE.md").read_text(encoding="utf-8").splitlines() if line.startswith("@")]
        self.assertEqual(len(lines), 3)
        for line in lines:
            path = Path(line[1:].replace("\\ ", " ")).expanduser()
            self.assertTrue(path.exists(), line)

    def test_connect_keeps_the_rest_and_can_be_repeated(self):
        file = self.project / "CLAUDE.md"
        file.write_text("# My project\n\nRun the tests.\n", encoding="utf-8")
        self.run_script("nexus.py", "connect", "bread", str(self.project))
        self.run_script("nexus.py", "connect", "orders", str(self.project))
        text = file.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("# My project\n\nRun the tests.\n"))
        self.assertIn("online-orders", text)
        self.assertNotIn("baking", text)

    def test_connect_keeps_agents_md_loaded(self):
        (self.project / "AGENTS.md").write_text("Rules", encoding="utf-8")
        self.run_script("nexus.py", "connect", "bread", str(self.project), "--local")
        self.assertIn("@AGENTS.md", (self.project / "CLAUDE.local.md").read_text(encoding="utf-8"))

    def test_add_refuses_names_that_are_taken(self):
        self.run_script("nexus.py", "add", "bakery", "--names", "bread", ok=False)
        self.assertFalse((self.nexus / "bakery").exists())


if __name__ == "__main__":
    unittest.main()
