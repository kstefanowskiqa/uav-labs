from __future__ import annotations

from dataclasses import dataclass

from geofence_guard.geofence_guard import GeofenceGuard, GeoPoint, haversine_distance_m


@dataclass(frozen=True)
class MissionPlanSummary:
    waypoint_count: int
    total_distance_m: float
    estimated_time_s: float
    estimated_battery_pct: float
    is_valid: bool
    invalid_waypoints: tuple[tuple[int, str], ...]


def plan_mission(
    waypoints: list[GeoPoint],
    guard: GeofenceGuard,
    cruise_speed_mps: float = 8.0,
    battery_drain_pct_per_min: float = 4.0,
    return_home: bool = True,
) -> MissionPlanSummary:
    if not waypoints:
        raise ValueError("Mission must contain at least one waypoint")
    if cruise_speed_mps <= 0:
        raise ValueError("cruise_speed_mps must be positive")
    if battery_drain_pct_per_min < 0:
        raise ValueError("battery_drain_pct_per_min cannot be negative")

    invalid: list[tuple[int, str]] = []
    for idx, wp in enumerate(waypoints):
        res = guard.check(wp)
        if not res.within_bounds:
            invalid.append((idx, res.violation_reason or "OUT_OF_BOUNDS"))

    if invalid:
        return MissionPlanSummary(
            waypoint_count=len(waypoints),
            total_distance_m=0.0,
            estimated_time_s=0.0,
            estimated_battery_pct=0.0,
            is_valid=False,
            invalid_waypoints=tuple(invalid),
        )

    route = [guard.home, *waypoints]
    if return_home:
        route.append(guard.home)

    total_distance = sum(
        haversine_distance_m(route[i], route[i + 1]) for i in range(len(route) - 1)
    )
    estimated_time_s = total_distance / cruise_speed_mps
    estimated_battery_pct = (estimated_time_s / 60.0) * battery_drain_pct_per_min

    return MissionPlanSummary(
        waypoint_count=len(waypoints),
        total_distance_m=round(total_distance, 2),
        estimated_time_s=round(estimated_time_s, 2),
        estimated_battery_pct=round(estimated_battery_pct, 2),
        is_valid=True,
        invalid_waypoints=(),
    )
