from __future__ import annotations

import math
from dataclasses import dataclass

EARTH_RADIUS_M = 6_371_000.0


@dataclass(frozen=True)
class GeoPoint:
    lat_deg: float
    lon_deg: float
    alt_m: float = 0.0

    def is_valid(self) -> bool:
        return (
            math.isfinite(self.lat_deg)
            and math.isfinite(self.lon_deg)
            and math.isfinite(self.alt_m)
            and -90.0 <= self.lat_deg <= 90.0
            and -180.0 <= self.lon_deg <= 180.0
        )


@dataclass(frozen=True)
class GeofenceResult:
    within_bounds: bool
    distance_m: float
    altitude_m: float
    violation_reason: str | None


def haversine_distance_m(p1: GeoPoint, p2: GeoPoint) -> float:
    """Oblicza odległość w metrach po powierzchni Ziemi (wzór Haversine'a)."""
    if not (p1.is_valid() and p2.is_valid()):
        raise ValueError("Invalid GPS coordinates")

    lat1 = math.radians(p1.lat_deg)
    lat2 = math.radians(p2.lat_deg)
    dlat = math.radians(p2.lat_deg - p1.lat_deg)
    dlon = math.radians(p2.lon_deg - p1.lon_deg)

    a = (
        math.sin(dlat / 2.0) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2.0) ** 2
    )
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return EARTH_RADIUS_M * c


class GeofenceGuard:
    def __init__(
        self,
        home: GeoPoint,
        max_radius_m: float = 120.0,
        max_altitude_m: float = 120.0,
    ) -> None:
        if not home.is_valid():
            raise ValueError("Invalid home GPS coordinates")
        if max_radius_m <= 0 or max_altitude_m <= 0:
            raise ValueError("Geofence limits must be positive")

        self.home = home
        self.max_radius_m = max_radius_m
        self.max_altitude_m = max_altitude_m

    def check(self, current: GeoPoint) -> GeofenceResult:
        if not current.is_valid():
            return GeofenceResult(
                within_bounds=False,
                distance_m=math.nan,
                altitude_m=current.alt_m,
                violation_reason="INVALID_COORDINATES",
            )

        distance_m = haversine_distance_m(self.home, current)

        if current.alt_m > self.max_altitude_m:
            return GeofenceResult(
                within_bounds=False,
                distance_m=distance_m,
                altitude_m=current.alt_m,
                violation_reason="ALTITUDE_EXCEEDED",
            )
        if distance_m > self.max_radius_m:
            return GeofenceResult(
                within_bounds=False,
                distance_m=distance_m,
                altitude_m=current.alt_m,
                violation_reason="RADIUS_EXCEEDED",
            )

        return GeofenceResult(
            within_bounds=True,
            distance_m=distance_m,
            altitude_m=current.alt_m,
            violation_reason=None,
        )