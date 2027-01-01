import pytest

from flight_log_analyzer.flight_log_analyzer import analyze_flight_log


def test_analyze_valid_flight_log(tmp_path):
    log_file = tmp_path / "flight.csv"
    log_file.write_text(
        "timestamp_s,altitude_m,speed_mps,voltage_v,temperature_c\n"
        "0.0,0.0,0.0,12.6,24.0\n"
        "10.0,25.5,6.2,12.1,26.0\n"
        "20.0,12.0,3.1,11.8,28.0\n",
        encoding="utf-8",
    )

    summary = analyze_flight_log(log_file)

    assert summary.valid_samples == 3
    assert summary.rejected_rows == 0
    assert summary.duration_s == 20.0
    assert summary.max_altitude_m == 25.5
    assert summary.max_speed_mps == 6.2
    assert summary.voltage_drop_v == 0.8
    assert summary.anomalies == ()


def test_analyze_rejects_corrupted_rows(tmp_path):
    log_file = tmp_path / "dirty_flight.csv"
    log_file.write_text(
        "timestamp_s,altitude_m,speed_mps,voltage_v,temperature_c\n"
        "0.0,1.0,0.0,12.5,22.0\n"
        "-5.0,10.0,4.0,12.2,23.0\n"
        "5.0,nan,3.0,12.0,24.0\n"
        "10.0,15.0,5.0,0.0,25.0\n"
        "15.0,20.0,5.5,11.9,26.0\n",
        encoding="utf-8",
    )

    summary = analyze_flight_log(log_file)

    assert summary.valid_samples == 2
    assert summary.rejected_rows == 3
    assert summary.duration_s == 15.0
    assert len(summary.anomalies) == 3


def test_missing_columns_raises_value_error(tmp_path):
    log_file = tmp_path / "bad_header.csv"
    log_file.write_text(
        "timestamp_s,altitude_m\n"
        "0.0,1.0\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Missing required columns"):
        analyze_flight_log(log_file)