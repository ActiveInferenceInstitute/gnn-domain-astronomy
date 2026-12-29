"""Regression tests for the opt-in cadence parsers."""

import json
import sys
import unittest
from dataclasses import asdict
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
with patch.object(sys, "path", [str(ROOT / "src"), str(ROOT), *sys.path]):
    from examples.validated_view import parse_public_view, parse_reading
    from gnn_transients.lightcurves import Exposure, load_config, reading
    from gnn_transients.schedule import PublicView


class ValidatedViewTests(unittest.TestCase):
    def setUp(self) -> None:
        self.fixture = json.loads((ROOT / "fixtures/small.json").read_bytes())
        self.config = load_config(self.fixture)
        self.exposure = Exposure(0, "anchor", "g")
        self.first = reading(self.config, self.exposure, "missing")
        self.start = PublicView(0, self.config.budget_minutes, ())
        self.after = PublicView(1, self.config.budget_minutes - 4, (self.first,))

    def assert_invalid_row(self, row: object) -> None:
        with self.assertRaises(ValueError):
            parse_reading(row, self.config)
        for container in (list, tuple):
            record = asdict(self.after) | {"observations": container([row])}
            with self.subTest(container=container.__name__), self.assertRaises(ValueError):
                parse_public_view(record, self.config)

    def test_empty_and_populated_histories(self) -> None:
        self.assertEqual(parse_reading(asdict(self.first), self.config), self.first)
        for expected in (self.start, self.after):
            record = asdict(expected)
            for view in (record, json.loads(json.dumps(record))):
                with self.subTest(view=view):
                    self.assertEqual(parse_public_view(view, self.config), expected)

    def test_rejects_non_dictionary_records(self) -> None:
        for record in (None, [], tuple(asdict(self.start))):
            with self.subTest(record=record), self.assertRaises(ValueError):
                parse_public_view(record, self.config)
        for row in (None, [], tuple(asdict(self.first))):
            with self.subTest(row=row):
                self.assert_invalid_row(row)

    def test_rejects_non_array_history_even_when_empty(self) -> None:
        for rows in ({}, "", None, 0, True):
            record = asdict(self.start) | {"observations": rows}
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                parse_public_view(record, self.config)

    def test_rejects_equal_values_with_incorrect_types(self) -> None:
        self.fixture["bands"][0].update(sigma=1.0, edges=[0.0, 1.0, 2.0])
        self.config = load_config(self.fixture)
        expected = reading(self.config, self.exposure, "low")
        row = asdict(expected)
        integers = row | {"uncertainty": 1, "lower_flux": 0, "upper_flux": 1}
        self.assertEqual(parse_reading(integers, self.config), expected)
        for field, value in (
            ("minute", False),
            ("minute", 0.0),
            ("uncertainty", True),
            ("lower_flux", False),
            ("upper_flux", True),
        ):
            with self.subTest(field=field, value=value):
                self.assert_invalid_row(row | {field: value})

    def test_checks_every_row_in_order(self) -> None:
        second = reading(self.config, Exposure(1, "flash", "g"), "non_detection")
        expected = PublicView(2, self.config.budget_minutes - 8, (self.first, second))
        record = asdict(expected)
        self.assertEqual(parse_public_view(record, self.config), expected)
        with self.assertRaises(ValueError):
            parse_public_view(record | {"observations": record["observations"][::-1]}, self.config)
        record["observations"][1]["minute"] = float(second.minute)
        with self.assertRaises(ValueError):
            parse_public_view(record, self.config)

    def test_preserves_channel_and_history_checks(self) -> None:
        row = asdict(self.first)
        for change in ({"true_flux": 3.2}, {"minute": 1}, {"outcome": "low"}):
            with self.subTest(change=change):
                self.assert_invalid_row(row | change)
        for change in ({"phase": 1}, {"window": 0}, {"remaining_minutes": 15}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                parse_public_view(asdict(self.after) | change, self.config)
