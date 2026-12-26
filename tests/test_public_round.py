"""Run shared protocol checks in a subprocess with the integrated Execute import."""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PublicRound(unittest.TestCase):
    def run_command(self, *args, ok=True, cwd=ROOT):
        p = subprocess.run(
            args,
            cwd=cwd,
            text=True,
            capture_output=True,
            env={
                **os.environ,
                "PYTHON": sys.executable,
                "PYTHONPATH": "public_core:vendor:.",
                "PYTHONDONTWRITEBYTECODE": "1",
            },
        )
        self.assertEqual(p.returncode == 0, ok, p.stderr[-550:])
        return p.stdout

    def test_reference(self):
        out = self.run_command(
            sys.executable, "-B", "-m", "unittest", "gnn_round.test_round"
        )
        self.assertEqual(out, "")

    def test_native_records(self):
        out = self.run_command("sh", "run.sh", "round", "nativecheck", "--all")
        self.assertEqual(
            [json.loads(s)["verified"] for s in out.splitlines()], [True, True]
        )

    def test_explicit_sample(self):
        self.run_command("sh", "run.sh", "inference", "primary", ok=False)
        values = [
            json.loads(
                self.run_command("sh", "run.sh", "inference", "primary", "--sample", s)
            )
            for s in ["registered", "historical", "validation"]
        ]
        self.assertEqual(len({r["ledger"] for r in values}), 3)

    def test_intervention(self):
        out = self.run_command("sh", "run.sh", "round", "smoke", "--all")
        self.assertTrue(
            all(json.loads(line)["development"] for line in out.splitlines())
        )

    def test_kernel_bindings(self):
        for key in ("primary", "second"):
            x = json.loads((ROOT / "evidence" / f"jax-{key}.json").read_bytes())
            self.assertEqual(
                x["kernel"],
                hashlib.sha256(
                    (ROOT / "studies" / key / "jax_policy.py").read_bytes()
                ).hexdigest(),
            )

    def test_derived_evidence(self):
        out = self.run_command(sys.executable, "-B", "scripts/verify_evidence.py")
        self.assertEqual(json.loads(out), {"evidence/public-summary.json": True})

    def git(self, cwd, *args):
        p = subprocess.run(["git", *args], cwd=cwd, text=True, capture_output=True)
        self.assertEqual(p.returncode == 0, True, p.stderr[-550:])
        return p.stdout.strip()

    def make_history(
        self, key="second", premature_draw=False, premature_evidence=False
    ):
        temp = Path(tempfile.mkdtemp(prefix="gnn-round-")).resolve()
        self.addCleanup(shutil.rmtree, temp, ignore_errors=True)
        for name in ("public_core", "src", "settings", "studies"):
            shutil.copytree(
                ROOT / name,
                temp / name,
                ignore=shutil.ignore_patterns("__pycache__"),
            )
        for name in ("round.lock.json", "methods.lock.json", "run.sh", "domain.json"):
            shutil.copy2(ROOT / name, temp / name)
        (temp / "docs").mkdir()
        shutil.copy2(
            ROOT / "docs" / "registration.md", temp / "docs" / "registration.md"
        )
        (temp / "scripts").mkdir()
        shutil.copy2(
            ROOT / "scripts" / "generative.py", temp / "scripts" / "generative.py"
        )
        for other in ("primary", "second"):
            draw = temp / "studies" / other / "public-draw.json"
            if draw.exists():
                draw.unlink()
        record = json.loads((ROOT / "studies" / key / "public-draw.json").read_bytes())
        if premature_draw:
            record["commit"] = "0" * 40
            (temp / "studies" / key / "public-draw.json").write_text(
                json.dumps(record, indent=2, sort_keys=True) + "\n"
            )
        if premature_evidence:
            (temp / "evidence").mkdir()
            (temp / "evidence" / f"public-{key}.json").write_text("{}\n")
        self.git(temp, "init", "--object-format=sha1", "-q", "-b", "main")
        # Commits in this disposable history must never prompt for a signing key.
        self.git(temp, "config", "--local", "commit.gpgsign", "false")
        self.git(temp, "config", "user.email", "test@example.invalid")
        self.git(temp, "config", "user.name", "Test")
        self.git(temp, "add", "-A")
        self.git(temp, "commit", "-qm", "protocol")
        protocol = self.git(temp, "rev-parse", "HEAD")
        record["commit"] = protocol
        (temp / "studies" / key / "public-draw.json").write_text(
            json.dumps(record, indent=2, sort_keys=True) + "\n"
        )
        self.git(temp, "add", "-A")
        self.git(temp, "commit", "-qm", "draw")
        return temp

    def run_ancestry(self, cwd, key="second", ok=True):
        p = subprocess.run(
            [sys.executable, "-B", "-m", "gnn_round", "ancestry", "--key", key],
            cwd=cwd,
            text=True,
            capture_output=True,
            env={
                **os.environ,
                "PYTHON": sys.executable,
                "PYTHONPATH": f"{ROOT / 'public_core'}:{ROOT / 'vendor'}:{ROOT}",
                "PYTHONDONTWRITEBYTECODE": "1",
            },
        )
        self.assertEqual(p.returncode == 0, ok, p.stderr[-550:])
        return p

    def test_ancestry(self):
        for key in ("primary", "second"):
            with self.subTest(study=key):
                cwd = self.make_history(key=key)
                result = self.run_ancestry(cwd, key=key)
                self.assertEqual(json.loads(result.stdout)["labels"], 512)

    def test_ancestry_rejects_drift_non_ancestor_and_premature_records(self):
        cwd = self.make_history()
        self.run_ancestry(cwd)
        source = cwd / "src" / "gnn_transients" / "lightcurves.py"
        source.write_bytes(source.read_bytes() + b"\n")
        protocol_path = cwd / "studies" / "second" / "protocol.json"
        protocol = json.loads(protocol_path.read_bytes())
        protocol["inputs"]["src/gnn_transients/lightcurves.py"] = hashlib.sha256(
            source.read_bytes()
        ).hexdigest()
        protocol_path.write_bytes(
            json.dumps(
                protocol,
                ensure_ascii=False,
                sort_keys=True,
                separators=(",", ":"),
                allow_nan=False,
            ).encode()
            + b"\n"
        )
        draw_path = cwd / "studies" / "second" / "public-draw.json"
        draw = json.loads(draw_path.read_bytes())
        draw["protocol"] = hashlib.sha256(protocol_path.read_bytes()).hexdigest()
        draw_path.write_text(json.dumps(draw, indent=2, sort_keys=True) + "\n")
        self.git(cwd, "add", "-A")
        self.git(cwd, "commit", "-qm", "drift")
        p = self.run_ancestry(cwd, ok=False)
        self.assertIn("published source drift studies/second/protocol.json", p.stderr)

        cwd = self.make_history()
        self.git(cwd, "checkout", "-q", "--detach", "HEAD")
        (cwd / "side.txt").write_text("side\n")
        self.git(cwd, "add", "side.txt")
        self.git(cwd, "commit", "-qm", "side")
        side = self.git(cwd, "rev-parse", "HEAD")
        self.git(cwd, "checkout", "-q", "main")
        draw_path = cwd / "studies" / "second" / "public-draw.json"
        draw = json.loads(draw_path.read_bytes())
        draw["commit"] = side
        draw_path.write_text(json.dumps(draw, indent=2, sort_keys=True) + "\n")
        self.git(cwd, "add", "-A")
        self.git(cwd, "commit", "-qm", "non-ancestor")
        p = self.run_ancestry(cwd, ok=False)
        self.assertIn("merge-base", p.stderr)

        for flag in ("premature_draw", "premature_evidence"):
            cwd = self.make_history(**{flag: True})
            p = self.run_ancestry(cwd, ok=False)
            self.assertIn("premature draw", p.stderr)
