"""Compatibility entry point for gnn_research.test_integration plus local image inventory."""

from pathlib import Path
import sys

base = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(base / "vendor"), str(base)]

import gnn_research.test_integration as _published


class PublicationIntegration(_published.PublicationIntegration):
    def test_all_registered_images(self):
        from struct import unpack

        for f in (base / "docs/manuscript/figures").glob("*.png"):
            png = f.read_bytes()
            self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
            w, h = unpack(">II", png[16:24])
            self.assertGreaterEqual(w, 1800)
            self.assertGreaterEqual(h, 650)
        self.assertEqual(
            len(list((base / "docs/manuscript/figures").glob("*.png"))),
            12 if (base / "domain.json").exists() else 11,
        )


if __name__ == "__main__":
    import unittest

    unittest.main()
