"""Opt-in checks for decoded public records from the synthetic cadence example."""

from gnn_transients.lightcurves import Config, Reading
from gnn_transients.schedule import PublicView


def _check_row_types(row: object) -> dict:
    if not isinstance(row, dict):
        raise ValueError("Expected a photometry dictionary")
    # Equality alone cannot distinguish False, 0 and 0.0 in channel metadata.
    if type(row.get("minute")) is not int:
        raise ValueError("Photometry minute must be an integer")
    for key in ("uncertainty", "lower_flux", "upper_flux"):
        value = row.get(key)
        if value is not None and type(value) not in (int, float):
            raise ValueError(f"Invalid numeric photometry field {key}")
    return row


def parse_reading(record: object, config: Config) -> Reading:
    """Check one row's types and validate it against the configured channel."""
    return Reading.from_public(_check_row_types(record), config)


def parse_public_view(record: object, config: Config) -> PublicView:
    """Check the containers and row types before validating the complete history."""
    if not isinstance(record, dict):
        raise ValueError("Expected a public view dictionary")
    rows = record.get("observations")
    if not isinstance(rows, (list, tuple)):
        raise ValueError("Expected a list or tuple of observations")
    for row in rows:
        _check_row_types(row)
    return PublicView.from_public(record, config)
