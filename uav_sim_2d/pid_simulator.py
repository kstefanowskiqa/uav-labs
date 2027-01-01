from __future__ import annotations

from dataclasses import dataclass


@dataclass
class PIDController:
    kp: float
    ki: float
    kd: float
    min_output: float = 0.0
    max_output: float = 20.0
    _integral: float = 0.0
    _prev_error: float = 0.0

    def step(self, setpoint: float, measured: float, dt: float) -> float:
        if dt <= 0:
            raise ValueError("dt must be positive")
        error = setpoint - measured
        self._integral += error * dt
        derivative = (error - self._prev_error) / dt
        self._prev_error = error

        output = self.kp * error + self.ki * self._integral + self.kd * derivative
        return max(self.min_output, min(self.max_output, output))


def simulate_altitude_hold(
    target_alt_m: float,
    duration_s: float = 10.0,
    dt: float = 0.05,
    wind_accel_mps2: float = 0.0,
) -> list[float]:
    pid = PIDController(kp=4.0, ki=0.8, kd=2.5, min_output=0.0, max_output=25.0)
    gravity = 9.81
    alt = 0.0
    vel = 0.0
    history: list[float] = []

    steps = int(duration_s / dt)
    for _ in range(steps):
        thrust_accel = pid.step(target_alt_m, alt, dt)
        accel = thrust_accel - gravity + wind_accel_mps2
        vel += accel * dt
        alt = max(0.0, alt + vel * dt)
        history.append(alt)

    return history
