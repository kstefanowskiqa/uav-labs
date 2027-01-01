import math

import pytest

from geofence_guard.geofence_guard import (
    GeofenceGuard,
    GeoPoint,
    haversine_distance_m,
)

HOME = GeoPoint(lat_deg=52.2530, lon_deg=20.9000, alt_m=0.0)


def test_haversine_same_point_is_zero():
    assert haversine_distance_m(HOME, HOME) == pytest.approx(0.0, abs=1e-6)


def test_point_inside_geofence():
    guard = GeofenceGuard(home=HOME, max_radius_m=200.0, max_altitude_m=120.0)
    # ~55 m na północ od punktu startowego
    current = GeoPoint(lat_deg=52.2535, lon_deg=20.9000, alt_m=50.0)

    result = guard.check(current)

    assert result.within_bounds is True
    assert result.violation_reason is None
    assert 50.0 < result.distance_m < 65.0


def test_altitude_violation():
    guard = GeofenceGuard(home=HOME, max_radius_m=200.0, max_altitude_m=120.0)
    current = GeoPoint(lat_deg=52.2530, lon_deg=20.9000, alt_m=135.0)

    result = guard.check(current)

    assert result.within_bounds is False
    assert result.violation_reason == "ALTITUDE_EXCEEDED"


def test_radius_violation():
    guard = GeofenceGuard(home=HOME, max_radius_m=100.0, max_altitude_m=120.0)
    # ~333 m na północ od punktu startowego
    current = GeoPoint(lat_deg=52.2560, lon_deg=20.9000, alt_m=40.0)

    result = guard.check(current)

    assert result.within_bounds is False
    assert result.violation_reason == "RADIUS_EXCEEDED"


def test_invalid_coordinates_rejected():
    guard = GeofenceGuard(home=HOME)
    result = guard.check(GeoPoint(lat_deg=math.nan, lon_deg=20.9, alt_m=10.0))

    assert result.within_bounds is False
    assert result.violation_reason == "INVALID_COORDINATES"
