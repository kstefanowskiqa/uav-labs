from __future__ import annotations

from dataclasses import dataclass

from battery_status import battery_status


@dataclass(frozen=True)
class BatteryTelemetry:
    percent: float
    voltage: float = 12.6
    temperature_c: float = 25.0


@dataclass(frozen=True)
class BatteryAssessment:
    status: str
    is_healthy: bool
    requires_landing: bool


class BatteryMonitor:
    """Czysty interfejs pod przyszły węzeł ROS 2."""

    def __init__(self, cell_count: int = 3) -> None:
        self.cell_count = cell_count

    def evaluate(self, reading: BatteryTelemetry) -> BatteryAssessment:
        status = battery_status(
            percent=reading.percent,
            voltage=reading.voltage,
            temperature_c=reading.temperature_c,
            cell_count=self.cell_count,
        )
        return BatteryAssessment(
            status=status,
            is_healthy=(status == "OK"),
            requires_landing=(
                status in {"CRITICAL", "LOW_VOLT", "TEMP_CRITICAL", "INVALID"}
            ),
        )