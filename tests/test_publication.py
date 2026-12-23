"""Keep historical evidence and verify the preprint metadata at release."""

from pathlib import Path
import hashlib
import json
import re
import struct
import sys
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "vendor"), str(ROOT / "packages"), str(ROOT)]
from gnn_research import test_publication as previous


class PublicationTests(previous.PublicationTests):
    def test_unreleased_author_metadata(self):
        """Compare the historical reservation with the final DOI and byline."""
        r = json.loads((ROOT / "docs/manuscript/reservation.json").read_bytes())
        self.assertFalse(r["submitted"])
        self.assertEqual(r["file_count"], 0)
        self.assertEqual(
            r["title"], json.loads((ROOT / "evidence/pilot.json").read_bytes())["title"]
        )
        self.assertEqual(r["doi"], "10.5281/zenodo." + str(r["deposition_id"]))
        self.assertEqual(
            r["doi"], json.loads((ROOT / "publication.json").read_bytes())["doi"]
        )
        text = (ROOT / "docs/manuscript/config.yaml").read_text()
        for line in [
            "email: daniel@activeinference.institute",
            "orcid: 0000-0001-6232-9096",
            "release_status: published",
            "doi: " + r["doi"],
        ]:
            self.assertIn(line, text)
        self.assertNotIn("(reserved)", text)
        self.assertNotIn("doi_status:", text)

    def test_citation(self):
        project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
        x = json.loads((ROOT / "publication.json").read_bytes())
        self.assertEqual(project["version"], x["version"])
        for key in ["doi", "version", "title"]:
            self.assertIn(x[key], (ROOT / "CITATION.cff").read_text())
        self.assertEqual(
            (ROOT / "README.md").read_text().splitlines()[0], "# " + x["title"]
        )

    def test_sensitivity_bindings(self):
        data = json.loads((ROOT / "data/measurements.json").read_bytes())
        self.assertIn("exploratory/margins.json", data["exploratory_sources"])
        for k, v in data["exploratory_sources"].items():
            self.assertEqual(
                hashlib.sha256((ROOT / k).read_bytes()).hexdigest(), v["sha256"]
            )
            self.assertEqual(json.loads((ROOT / k).read_bytes()), v["data"])
        if (ROOT / "domain.json").exists():
            for k in ("primary", "second"):
                x = json.loads((ROOT / "exploratory" / (k + ".json")).read_bytes())
                old = json.loads(
                    (ROOT / "evidence" / ("public-" + k + ".json")).read_bytes()
                )
                self.assertEqual(x["labels"], old["labels"])
                self.assertTrue(x["exploratory"])
                self.assertFalse(x["smoke"])
                self.assertEqual(x["n"], 512)
                self.assertEqual(len(x["levels"]) * 2, len(x["cells"]))
                for i, name in ((0, "stress"), (len(x["levels"]) - 1, "restored")):
                    self.assertEqual(
                        x["cells"][i]["gain"], old["phases"][name]["summary"]["gain"]
                    )

    def test_component_bindings(self):
        for p, h in json.loads((ROOT / "publication.json").read_bytes())[
            "components"
        ].items():
            self.assertEqual(hashlib.sha256((ROOT / p).read_bytes()).hexdigest(), h, p)

    def test_upgraded_manuscript_structure(self):
        paper = ROOT / "docs/manuscript"
        chapters = {p.name: p.read_text() for p in sorted(paper.glob("0[0-5]_*.md"))}
        self.assertEqual(list(chapters), [f"0{i}_" + name for i, name in enumerate(
            ["abstract.md", "introduction.md", "methods.md", "results.md", "discussion.md", "reproducibility.md"]
        )])
        abstract = chapters["00_abstract.md"]
        body_words = abstract.split("# Abstract", 1)[1].split("**Keywords:**")[0].split()
        self.assertGreaterEqual(len(body_words), 250)
        self.assertLessEqual(len(body_words), 360)
        self.assertIn("**Keywords:**", abstract)
        self.assertIn("## Contributions", chapters["01_introduction.md"])
        self.assertIn("## Relation to prior work", chapters["01_introduction.md"])
        self.assertIn("## Design at a glance", chapters["02_methods.md"])
        self.assertIn("{#tbl:design-glance}", chapters["02_methods.md"])
        self.assertIn("## What the evidence supports—and what it does not", chapters["03_results.md"])
        self.assertIn("## Limitations and threats to validity", chapters["04_discussion.md"])
        self.assertIn("## Implications and next tests", chapters["04_discussion.md"])
        self.assertIn("## Conclusion", chapters["04_discussion.md"])
        self.assertIn("## Authorship and AI assistance", chapters["05_reproducibility.md"])

    def test_formal_and_equation_cross_references(self):
        paper = ROOT / "docs/manuscript"
        text = "\n".join(p.read_text() for p in sorted(paper.glob("0[0-5]_*.md")))
        formal = re.findall(r"::: \{#((?:def|prop|ex):[\w-]+)\s+\.(definition|proposition|example)\s+title=", text)
        labels = {label for label, _ in formal}
        expected = {
            "def:decision-window",
            "def:prevalence-estimand",
            "prop:transient-conditional-retry",
            "prop:outage-retry-information",
            "prop:eligibility-monotonicity",
            "prop:inverse-inclusion-recovery",
            "prop:squared-error-boundary",
            "ex:retry-microcase",
            "ex:field-versus-population",
        }
        self.assertEqual(labels, expected)
        self.assertGreaterEqual(len([l for l in labels if l.startswith(("def:", "prop:", "ex:"))]) - 3, 3)
        for label in labels:
            self.assertIn(f"[@{label}]", text, label)
        self.assertNotRegex(text, r"\b(?:Definition|Proposition|Theorem|Lemma|Corollary|Example|Remark|Axiom|Claim)\s+\d")
        equations = re.findall(r"\{#eq:([\w-]+)\}", text)
        # Ignore the literal inline-code example in the reproducibility chapter.
        equations = [k for k in equations if k != "key"]
        self.assertGreaterEqual(len(equations), 11)
        for key in equations:
            self.assertIn(f"[@eq:{key}]", text, key)
        self.assertNotRegex(text, r"\\(?:tag|nonumber|notag)\b")
        tables = re.findall(r"\{#(tbl:[\w-]+)\}", text)
        self.assertGreaterEqual(len(tables), 11)
        for key in tables:
            self.assertIn(f"[@{key}]", text, key)

    def test_figures_cover_and_alt_bindings(self):
        paper = ROOT / "docs/manuscript"
        registry = json.loads((paper / "figures/figure_registry.json").read_text())
        rows = registry["figures"]
        expected = {f"fig:panel{i}" for i in range(1, 8)} | {
            "fig:paired",
            "fig:protocol",
            "fig:sensitivity",
            "fig:retry",
        }
        self.assertEqual(len(rows), 11)
        self.assertEqual({row["label"] for row in rows}, expected)
        text = "\n".join(p.read_text() for p in sorted(paper.glob("0*.md")))
        for row in rows:
            self.assertEqual(row["generated_by"], "scripts/illustrate.py")
            self.assertTrue(row["metadata"]["alt_text"].strip())
            for field in (row["label"], row["caption"], row["metadata"]["alt_text"]):
                self.assertIn(field, text)
            path = paper / "figures" / row["filename"]
            self.assertTrue(path.is_file())
            header = path.read_bytes()[:32]
            self.assertEqual(header[:8], b"\x89PNG\r\n\x1a\n")
            width, height = struct.unpack(">II", header[16:24])
            self.assertGreaterEqual(width, 1800)
            self.assertGreaterEqual(height, 650)
            self.assertEqual(header[25], 2, "PNG must be RGB truecolor")
        cover = paper / "figures/cover.png"
        self.assertTrue(cover.is_file())
        header = cover.read_bytes()[:32]
        width, height = struct.unpack(">II", header[16:24])
        self.assertGreaterEqual(width, 1800)
        self.assertEqual(header[25], 2)
        pub = json.loads((ROOT / "publication.json").read_bytes())
        cfg_text = (paper / "config.yaml").read_text()
        alt = cfg_text.split("cover:", 1)[1].split("frontmatter:", 1)[0]
        self.assertIn(pub["alt"], alt)
        self.assertIn("image: docs/manuscript/figures/cover.png", alt)
        self.assertIn("512", pub["alt"])
        self.assertIn("stress", pub["alt"].lower())
        self.assertIn("public-summary.json", pub["alt"])

    def test_verified_new_references(self):
        paper = ROOT / "docs/manuscript"
        bib = (paper / "references.bib").read_text()
        body = "\n".join(p.read_text() for p in sorted(paper.glob("0[0-5]_*.md")))
        for key in ("ivezic2019", "kessler2010", "rosenbaum1983", "robins2000"):
            self.assertIn("{" + key + ",", bib)
            self.assertIn("@" + key, body)
        claims = (ROOT / "docs/claims.md").read_text()
        for key in ("ivezic2019", "kessler2010", "rosenbaum1983", "robins2000"):
            self.assertIn(key, claims)


if __name__ == "__main__":
    unittest.main()
