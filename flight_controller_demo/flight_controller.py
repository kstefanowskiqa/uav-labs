from __future__ import annotations

from dataclasses import dataclass

from battery_monitor import BatteryMonitor, BatteryTelemetry
from geofence_guard.geofence_guard import GeofenceGuard, GeoPoint
from uav_flight_fsm.flight_fsm import FlightState, FlightStateMachine, PreflightStatus


@dataclass(frozen=True)
class ControllerDecision:
    state: FlightState
    battery_status: str
    geofence_ok: bool
    action: str


class FlightController:
    def __init__(
        self,
        home: GeoPoint,
        cell_count: int = 3,
        max_radius_m: float = 120.0,
        max_altitude_m: float = 120.0,
        min_arm_battery_percent: float = 30.0,
    ) -> None:
        self.battery = BatteryMonitor(cell_count=cell_count)
        self.geofence = GeofenceGuard(
            home=home,
            max_radius_m=max_radius_m,
            max_altitude_m=max_altitude_m,
        )
        self.fsm = FlightStateMachine(min_battery_percent=min_arm_battery_percent)

    def start_mission(self, preflight: PreflightStatus) -> FlightState:
        self.fsm.transition(FlightState.PREFLIGHT_CHECK)
        self.fsm.arm(preflight)
        return self.fsm.transition(FlightState.IN_FLIGHT)

    def update(self, telemetry: BatteryTelemetry, position: GeoPoint) -> ControllerDecision:
        bat = self.battery.evaluate(telemetry)
        geo = self.geofence.check(position)

        if self.fsm.state == FlightState.IN_FLIGHT:
            if bat.requires_landing:
                self.fsm.transition(FlightState.RETURN_TO_HOME)
                return ControllerDecision(
                    state=self.fsm.state,
                    battery_status=bat.status,
                    geofence_ok=geo.within_bounds,
                    action=f"RTH_BATTERY_{bat.status}",
                )
            if not geo.within_bounds:
                self.fsm.transition(FlightState.RETURN_TO_HOME)
                return ControllerDecision(
                    state=self.fsm.state,
                    battery_status=bat.status,
                    geofence_ok=False,
                    action=f"RTH_GEOFENCE_{geo.violation_reason}",
                )

        return ControllerDecision(
            state=self.fsm.state,
            battery_status=bat.status,
            geofence_ok=geo.within_bounds,
            action="CONTINUE",
        )
