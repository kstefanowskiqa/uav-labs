import pytest

from uav_flight_fsm.flight_fsm import (
    FlightState,
    FlightStateMachine,
    InvalidTransitionError,
    PreflightStatus,
)


def test_full_nominal_flight_cycle():
    fsm = FlightStateMachine(min_battery_percent=30.0)
    assert fsm.state == FlightState.IDLE

    fsm.transition(FlightState.PREFLIGHT_CHECK)
    fsm.arm(PreflightStatus(battery_percent=85.0, sensors_ok=True, gps_lock=True))
    assert fsm.state == FlightState.ARMED

    fsm.transition(FlightState.IN_FLIGHT)
    fsm.transition(FlightState.RETURN_TO_HOME)
    fsm.transition(FlightState.LANDED)
    fsm.transition(FlightState.IDLE)
    assert fsm.state == FlightState.IDLE


def test_cannot_jump_directly_from_idle_to_in_flight():
    fsm = FlightStateMachine()
    with pytest.raises(InvalidTransitionError):
        fsm.transition(FlightState.IN_FLIGHT)


@pytest.mark.parametrize(
    "status,expected_msg",
    [
        (PreflightStatus(battery_percent=20.0, sensors_ok=True, gps_lock=True), "battery"),
        (PreflightStatus(battery_percent=80.0, sensors_ok=False, gps_lock=True), "sensors"),
        (PreflightStatus(battery_percent=80.0, sensors_ok=True, gps_lock=False), "GPS lock"),
    ],
)
def test_arm_blocked_on_failed_preflight(status, expected_msg):
    fsm = FlightStateMachine(min_battery_percent=30.0)
    fsm.transition(FlightState.PREFLIGHT_CHECK)

    with pytest.raises(InvalidTransitionError, match=expected_msg):
        fsm.arm(status)
    assert fsm.state == FlightState.PREFLIGHT_CHECK
