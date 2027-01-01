import math

import pytest

from battery_status import battery_status


@pytest.mark.parametrize(
    "percent,voltage,temp,cells,expected",
    [
        (80, 12.6, 25.0, 3, "OK"),
        (30, 12.6, 25.0, 3, "LOW"),
        (15, 12.6, 25.0, 3, "CRITICAL"),
        (80, 10.0, 25.0, 3, "LOW_VOLT"),
        (80, 12.6, 45.0, 3, "TEMP_WARN"),
        (80, 12.6, 60.0, 3, "TEMP_CRITICAL"),
        (-1, 12.6, 25.0, 3, "INVALID"),
        (50, 12.6, 25.0, -2, "INVALID"),
    ],
)
def test_battery_status(percent, voltage, temp, cells, expected):
    assert (
        battery_status(percent, voltage=voltage, temperature_c=temp, cell_count=cells) == expected
    )


def test_nan_is_not_ok():
    assert battery_status(math.nan) == "INVALID"
    assert battery_status(80, voltage=math.inf) == "INVALID"
    assert battery_status(80, temperature_c=-math.inf) == "INVALID"
