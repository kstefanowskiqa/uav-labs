from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class FlightState(Enum):
    IDLE = "IDLE"
    PREFLIGHT_CHECK = "PREFLIGHT_CHECK"
    ARMED = "ARMED"
    IN_FLIGHT = "IN_FLIGHT"
    RETURN_TO_HOME = "RETURN_TO_HOME"
    LANDED = "LANDED"


ALLOWED_TRANSITIONS: dict[FlightState, set[FlightState]] = {
    FlightState.IDLE: {FlightState.PREFLIGHT_CHECK},
    FlightState.PREFLIGHT_CHECK: {FlightState.ARMED, FlightState.IDLE},
    FlightState.ARMED: {FlightState.IN_FLIGHT, FlightState.IDLE},
    FlightState.IN_FLIGHT: {FlightState.RETURN_TO_HOME, FlightState.LANDED},
    FlightState.RETURN_TO_HOME: {FlightState.LANDED},
    FlightState.LANDED: {FlightState.IDLE},
}


class InvalidTransitionError(ValueError):
    """Podnoszony przy niedozwolonym przejściu między stanami lotu."""


@dataclass(frozen=True)
class PreflightStatus:
    battery_percent: float
    sensors_ok: bool
    gps_lock: bool


class FlightStateMachine:
    def __init__(self, min_battery_percent: float = 30.0) -> None:
        self.min_battery_percent = min_battery_percent
        self._state = FlightState.IDLE

    @property
    def state(self) -> FlightState:
        return self._state

    def transition(self, target: FlightState) -> FlightState:
        allowed = ALLOWED_TRANSITIONS[self._state]
        if target not in allowed:
            raise InvalidTransitionError(
                f"Cannot transition from {self._state.value} to {target.value}"
            )
        self._state = target
        return self._state

    def arm(self, status: PreflightStatus) -> FlightState:
        if self._state != FlightState.PREFLIGHT_CHECK:
            raise InvalidTransitionError(
                f"Arming requires PREFLIGHT_CHECK, current state: {self._state.value}"
            )
        if not status.sensors_ok:
            raise InvalidTransitionError("Cannot arm: sensors check failed")
        if not status.gps_lock:
            raise InvalidTransitionError("Cannot arm: GPS lock missing")
        if status.battery_percent < self.min_battery_percent:
            raise InvalidTransitionError(
                f"Cannot arm: battery {status.battery_percent}% below {self.min_battery_percent}%"
            )
        self._state = FlightState.ARMED
        return self._state
