from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from pathlib import Path

REQUIRED_COLUMNS = (
    "timestamp_s",
    "altitude_m",
    "speed_mps",
    "voltage_v",
    "temperature_c",
)


@dataclass(frozen=True)
class TelemetrySample:
    timestamp_s: float
    altitude_m: float
    speed_mps: float
    voltage_v: float
    temperature_c: float


@dataclass(frozen=True)
class FlightSummary:
    valid_samples: int
    rejected_rows: int
    duration_s: float
    max_altitude_m: float
    max_speed_mps: float
    voltage_drop_v: float
    anomalies: tuple[str, ...]


def _parse_row(row: dict[str, str], line_number: int) -> tuple[TelemetrySample | None, str | None]:
    try:
        sample = TelemetrySample(
            timestamp_s=float(row["timestamp_s"]),
            altitude_m=float(row["altitude_m"]),
            speed_mps=float(row["speed_mps"]),
            voltage_v=float(row["voltage_v"]),
            temperature_c=float(row["temperature_c"]),
        )
    except (TypeError, ValueError, KeyError):
        return None, f"line {line_number}: invalid numeric value"

    values = (
        sample.timestamp_s,
        sample.altitude_m,
        sample.speed_mps,
        sample.voltage_v,
        sample.temperature_c,
    )
    if not all(math.isfinite(v) for v in values):
        return None, f"line {line_number}: non-finite value"
    if sample.timestamp_s < 0:
        return None, f"line {line_number}: negative timestamp"
    if sample.speed_mps < 0:
        return None, f"line {line_number}: negative speed"
    if sample.voltage_v <= 0:
        return None, f"line {line_number}: non-positive voltage"

    return sample, None


def analyze_flight_log(csv_path: str | Path) -> FlightSummary:
    path = Path(csv_path)
    samples: list[TelemetrySample] = []
    anomalies: list[str] = []

    with path.open(mode="r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise ValueError("CSV file is empty or missing header")

        missing = [col for col in REQUIRED_COLUMNS if col not in reader.fieldnames]
        if missing:
            raise ValueError(f"Missing required columns: {', '.join(missing)}")

        for line_number, row in enumerate(reader, start=2):
            sample, error = _parse_row(row, line_number)
            if error is not None:
                anomalies.append(error)
                continue
            assert sample is not None
            samples.append(sample)

    if not samples:
        raise ValueError("No valid telemetry samples found")

    samples.sort(key=lambda s: s.timestamp_s)

    duration_s = samples[-1].timestamp_s - samples[0].timestamp_s
    max_altitude_m = max(s.altitude_m for s in samples)
    max_speed_mps = max(s.speed_mps for s in samples)
    voltage_drop_v = round(samples[0].voltage_v - samples[-1].voltage_v, 3)

    return FlightSummary(
        valid_samples=len(samples),
        rejected_rows=len(anomalies),
        duration_s=duration_s,
        max_altitude_m=max_altitude_m,
        max_speed_mps=max_speed_mps,
        voltage_drop_v=voltage_drop_v,
        anomalies=tuple(anomalies),
    )
