"""Source-only checks for the independent research edition."""

import json
import math
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "vendor"), str(ROOT)]
PAPER = ROOT / "docs/manuscript"


def _minus(text: str) -> str:
    return text.replace("-", "\u2212")


class ManuscriptTests(unittest.TestCase):
    def test_followup_recomputes(self) -> None:
        from scripts.robustness import recompute

        current = recompute()
        expected = (ROOT / "evidence/robustness.json").read_bytes()
        self.assertEqual(current, expected, "Follow-up changed. Review sh run.sh robustness and the evidence diff.")

    def test_publication_inputs(self) -> None:
        pilot = json.loads((ROOT / "evidence/pilot.json").read_text())
        rows = json.loads((PAPER / "figures/figure_registry.json").read_text())["figures"]
        self.assertEqual(len(rows), 11)
        self.assertEqual(len(pilot["panels"]), 4)
        labels = [row["label"] for row in rows]
        expected = {f"fig:panel{i}" for i in range(1, 8)} | {
            "fig:paired",
            "fig:protocol",
            "fig:sensitivity",
            "fig:retry",
        }
        self.assertEqual(set(labels), expected)
        self.assertEqual(len(labels), len(set(labels)))
        by_label = {row["label"]: row for row in rows}
        if (ROOT / "domain.json").exists():
            paired = by_label["fig:paired"]
            self.assertEqual(paired["filename"], "paired.png")
            text = (PAPER / "03_results.md").read_text()
            for field in (paired["label"], paired["caption"], paired["metadata"]["alt_text"]):
                self.assertIn(field, text)
        manuscript = "\n".join(path.read_text() for path in sorted(PAPER.glob("0*.md")))
        for row in rows:
            self.assertEqual(row["generated_by"], "scripts/illustrate.py")
            self.assertGreater(len(row["caption"].strip()), 24)
            self.assertGreater(len(row["metadata"]["alt_text"].strip()), 24)
            self.assertGreater((PAPER / "figures" / row["filename"]).stat().st_size, 3000)
            for field in (row["label"], row["caption"], row["metadata"]["alt_text"]):
                self.assertIn(field, manuscript)
        plates = [by_label[f"fig:panel{i}"] for i in range(1, 5)]
        for panel, row in zip(pilot["panels"], plates):
            self.assertEqual(len(panel["labels"]), len(panel["values"]))
            self.assertTrue(panel["values"])
            self.assertTrue(
                all(type(n) in (int, float) and math.isfinite(n) for n in panel["values"])
            )
        for value in pilot["panels"][0]["values"]:
            self.assertIn(_minus(format(value, ".5g")), plates[0]["metadata"]["alt_text"])
        for value in pilot["panels"][1]["values"]:
            self.assertIn(_minus(format(value, ".5g")), plates[1]["metadata"]["alt_text"])
        for value in pilot["panels"][2]["values"]:
            self.assertIn(_minus(format(value, ".3g")), plates[2]["metadata"]["alt_text"])
        for value in pilot["panels"][3]["values"]:
            self.assertIn(_minus(format(value, ".4g")), plates[3]["metadata"]["alt_text"])
        robustness = json.loads((ROOT / "evidence/robustness.json").read_text())
        self.assertIn(
            _minus(format(robustness["outputs"]["all_worlds"]["balanced_loss_difference"], ".4g")),
            by_label["fig:panel5"]["metadata"]["alt_text"],
        )
        extension = json.loads((ROOT / "evidence/extension.json").read_text())
        for value in extension["plot"]["values"]:
            self.assertIn(_minus(format(value, ".5g")), by_label["fig:panel6"]["metadata"]["alt_text"])
        domain = json.loads((ROOT / "evidence/domain-check.json").read_text())
        self.assertIn(
            _minus(format(domain["measures"]["rows"][0]["retry_minus_fallback_nats"], ".4g")),
            by_label["fig:retry"]["metadata"]["alt_text"],
        )
        exploratory = json.loads((ROOT / "exploratory/second.json").read_text())
        cell = next(c for c in exploratory["cells"] if c["context"] == 0.5 and c["value"] == 0.07)
        self.assertIn(
            _minus(format(cell["gain"][0], ".4g")),
            by_label["fig:sensitivity"]["metadata"]["alt_text"],
        )
        self.assertTrue((PAPER / "figures/cover.png").is_file())

    def test_followup_evidence_and_exhibit(self) -> None:
        extra = json.loads((ROOT / "evidence/robustness.json").read_text())
        for key in ("question", "finding", "limitation"):
            self.assertGreater(len(extra[key].strip()), 12)
        registry = json.loads((ROOT / "data/measurements.json").read_text())
        self.assertEqual(registry["inputs"]["evidence/robustness.json"]["data"], extra)
        self.assertEqual((PAPER / "03_results.md").read_text().count("#fig:panel5"), 1)
        self.assertTrue((ROOT / "scripts/robustness.py").is_file())
        self.assertEqual(
            len(json.loads((ROOT / "scripts/edition.json").read_text())["interpretation"]),
            4,
        )

    def test_chapters_and_references(self) -> None:
        files = sorted(PAPER.glob("[0-9][0-9]_*.md"))
        self.assertEqual([p.name[:2] for p in files], [f"{n:02d}" for n in range(6)])
        body = "\n".join(path.read_text() for path in files)
        self.assertIn("Daniel Ari Friedman", (PAPER / "config.yaml").read_text())
        self.assertIn("AI assistance", body)
        self.assertNotRegex(body, r"\{\{[A-Z][A-Z0-9_]*\}\}")
        keys = set(re.findall(r"@\w+\s*\{\s*([^,\s]+)", (PAPER / "references.bib").read_text()))
        citations = set(re.findall(r"(?<!\w)@([a-zA-Z][\w-]*)(?![\w:-])", body))
        self.assertTrue(keys & citations)
        self.assertFalse(citations - keys, citations - keys)

    def test_local_domain_digest(self) -> None:
        from hashlib import sha256

        if not (ROOT / "reference.py").exists():
            self.assertTrue((ROOT / "dispatch.py").is_file() or (ROOT / "benchmark.py").is_file())
            return
        records = json.loads((ROOT / "models/domain-reader.json").read_text())
        self.assertTrue(records)
        for record in records:
            source = ROOT / record["file"]
            self.assertEqual(sha256(source.read_bytes()).hexdigest(), record["source_sha256"])
            self.assertTrue(record["axes"])
            self.assertGreater(record["edge_count"], 0)

    def test_registered_measurement_inputs(self) -> None:
        from hashlib import sha256

        registry = json.loads((ROOT / "data/measurements.json").read_text())
        self.assertIn("evidence/pilot.json", registry["inputs"])
        for name, value in registry["inputs"].items():
            source = ROOT / name
            self.assertTrue(source.resolve().is_relative_to(ROOT))
            self.assertEqual(sha256(source.read_bytes()).hexdigest(), value["sha256"], name)
            self.assertEqual(json.loads(source.read_bytes()), value["data"], name)


if __name__ == "__main__":
    unittest.main()
