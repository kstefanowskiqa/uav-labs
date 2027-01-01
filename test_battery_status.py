from battery_status import battery_status

def test_ok_default():
    assert battery_status(80) == "OK"

def test_invalid_inputs():
    assert battery_status(-10) == "INVALID"
    assert battery_status(110) == "INVALID"
    assert battery_status(50, voltage=-5) == "INVALID"
    assert battery_status(50, cell_count=0) == "INVALID"

def test_temp_critical():
    assert battery_status(80, voltage=12.6, temperature_c=60, cell_count=3) == "TEMP_CRITICAL"
    assert battery_status(80, voltage=12.6, temperature_c=-15, cell_count=3) == "TEMP_CRITICAL"

def test_critical_and_low_battery():
    assert battery_status(15, voltage=12.6, temperature_c=25, cell_count=3) == "CRITICAL"
    assert battery_status(25, voltage=12.6, temperature_c=25, cell_count=3) == "LOW"

def test_low_voltage_depends_on_cell_count():
    # 35 -> próg 3.5 * 3 = 10.5 V
    assert battery_status(60, voltage=10.4, temperature_c=25, cell_count=3) == "LOW_VOLT"
    # 45 -> próg 3.5 * 4 = 14.0 V (12.6 V jest już za niskie 4S)
    assert battery_status(60, voltage=12.6, temperature_c=25, cell_count=4) == "LOW_VOLT"