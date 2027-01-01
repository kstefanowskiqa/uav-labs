from battery_monitor import BatteryMonitor, BatteryTelemetry


def test_monitor_healthy_reading():
    monitor = BatteryMonitor(cell_count=3)
    assessment = monitor.evaluate(
        BatteryTelemetry(percent=85.0, voltage=12.2, temperature_c=28.0)
    )

    assert assessment.status == "OK"
    assert assessment.is_healthy is True
    assert assessment.requires_landing is False


def test_monitor_triggers_landing_on_low_volt_4s():
    monitor = BatteryMonitor(cell_count=4)
    assessment = monitor.evaluate(
        BatteryTelemetry(percent=60.0, voltage=12.6, temperature_c=25.0)
    )

    assert assessment.status == "LOW_VOLT"
    assert assessment.is_healthy is False
    assert assessment.requires_landing is True