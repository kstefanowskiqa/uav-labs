from geofence_guard.geofence_guard import GeofenceGuard, GeoPoint
from mission_planner.mission_planner import plan_mission

HOME = GeoPoint(lat_deg=52.2530, lon_deg=20.9000, alt_m=0.0)


def test_valid_mission_calculates_distance_and_battery():
    guard = GeofenceGuard(home=HOME, max_radius_m=300.0, max_altitude_m=120.0)
    waypoints = [
        GeoPoint(lat_deg=52.2535, lon_deg=20.9000, alt_m=40.0),
        GeoPoint(lat_deg=52.2535, lon_deg=20.9010, alt_m=40.0),
    ]

    summary = plan_mission(
        waypoints, guard=guard, cruise_speed_mps=5.0, battery_drain_pct_per_min=6.0
    )

    assert summary.is_valid is True
    assert summary.waypoint_count == 2
    assert summary.total_distance_m > 100.0
    assert summary.estimated_time_s > 20.0
    assert summary.estimated_battery_pct > 0.0
    assert summary.invalid_waypoints == ()


def test_mission_rejects_waypoint_outside_geofence():
    guard = GeofenceGuard(home=HOME, max_radius_m=100.0, max_altitude_m=120.0)
    waypoints = [
        GeoPoint(lat_deg=52.2532, lon_deg=20.9000, alt_m=40.0),
        GeoPoint(lat_deg=52.2560, lon_deg=20.9000, alt_m=40.0),
    ]

    summary = plan_mission(waypoints, guard=guard)

    assert summary.is_valid is False
    assert summary.invalid_waypoints == ((1, "RADIUS_EXCEEDED"),)
