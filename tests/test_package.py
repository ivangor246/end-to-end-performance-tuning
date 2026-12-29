"""Check the launch command and references against an unpacked installation."""
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_skill import build, NAME


class PackageTests(unittest.TestCase):
    def test_installable(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            archive = build(ROOT, path)
            version = (ROOT / "VERSION").read_text().strip()
            self.assertEqual(archive.name, f"{NAME}-{version}-skill.zip")
            with ZipFile(archive) as z:
                self.assertIsNone(z.testzip())
                z.extractall(path)
                self.assertEqual(len(z.namelist()), 8)
            folder = path / NAME
            skill = (folder / "SKILL.md").read_text(encoding="utf-8")
            self.assertTrue(skill.startswith(f"---\nname: {NAME}\n"))
            self.assertIn("description:", skill.split("---\n")[1])
            self.assertEqual((folder / "VERSION").read_text().strip(), version)
            for doc in folder.rglob("*.md"):
                for link in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
                    if "://" not in link:
                        target = (doc.parent / link.split("#")[0]).resolve()
                        self.assertIn(folder.resolve(), target.parents)
                        self.assertTrue(target.is_file(), link)
            proc = subprocess.run(
                [sys.executable, str(folder / "scripts/measure.py"), "--runs", "1",
                 "--", sys.executable, "-c", "pass"],
                capture_output=True, text=True, timeout=15)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("Median", proc.stdout)
