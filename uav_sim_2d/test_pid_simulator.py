from uav_sim_2d.pid_simulator import simulate_altitude_hold


def test_pid_reaches_and_holds_target_altitude():
    history = simulate_altitude_hold(target_alt_m=10.0, duration_s=12.0, dt=0.05)
    assert abs(history[-1] - 10.0) < 0.5


def test_pid_compensates_steady_wind_disturbance():
    history = simulate_altitude_hold(
        target_alt_m=10.0,
        duration_s=15.0,
        dt=0.05,
        wind_accel_mps2=-1.5,
    )
    assert abs(history[-1] - 10.0) < 0.8
