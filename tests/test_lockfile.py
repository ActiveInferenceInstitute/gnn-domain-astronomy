import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class LockfileTest(unittest.TestCase):
    def test_lock_records_the_project_version(self):
        project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
        lock = tomllib.loads((ROOT / "uv.lock").read_text(encoding="utf-8"))
        entry = next(package for package in lock["package"] if package["name"] == project["name"])
        self.assertEqual(entry["version"], project["version"])


if __name__ == "__main__":
    unittest.main()
