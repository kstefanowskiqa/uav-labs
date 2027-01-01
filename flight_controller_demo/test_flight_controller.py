from battery_monitor import BatteryTelemetry
from flight_controller_demo.flight_controller import FlightController
from geofence_guard.geofence_guard import GeoPoint
from uav_flight_fsm.flight_fsm import FlightState, PreflightStatus

HOME = GeoPoint(lat_deg=52.2530, lon_deg=20.9000, alt_m=0.0)


def test_nominal_flight_continues():
    fc = FlightController(home=HOME, max_radius_m=200.0, max_altitude_m=120.0)
    fc.start_mission(PreflightStatus(battery_percent=90.0, sensors_ok=True, gps_lock=True))

    decision = fc.update(
        BatteryTelemetry(percent=80.0, voltage=12.1, temperature_c=26.0),
        GeoPoint(lat_deg=52.2533, lon_deg=20.9000, alt_m=40.0),
    )

    assert decision.state == FlightState.IN_FLIGHT
    assert decision.action == "CONTINUE"
    assert decision.geofence_ok is True


def test_low_battery_triggers_rth():
    fc = FlightController(home=HOME)
    fc.start_mission(PreflightStatus(battery_percent=90.0, sensors_ok=True, gps_lock=True))

    decision = fc.update(
        BatteryTelemetry(percent=12.0, voltage=11.0, temperature_c=26.0),
        GeoPoint(lat_deg=52.2531, lon_deg=20.9000, alt_m=30.0),
    )

    assert decision.state == FlightState.RETURN_TO_HOME
    assert decision.action == "RTH_BATTERY_CRITICAL"


def test_geofence_breach_triggers_rth():
    fc = FlightController(home=HOME, max_radius_m=100.0, max_altitude_m=120.0)
    fc.start_mission(PreflightStatus(battery_percent=90.0, sensors_ok=True, gps_lock=True))

    decision = fc.update(
        BatteryTelemetry(percent=80.0, voltage=12.1, temperature_c=26.0),
        GeoPoint(lat_deg=52.2560, lon_deg=20.9000, alt_m=30.0),
    )

    assert decision.state == FlightState.RETURN_TO_HOME
    assert decision.action == "RTH_GEOFENCE_RADIUS_EXCEEDED"
