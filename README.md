[![CI Tests](https://github.com/kstefanowskiqa/uav-labs/actions/workflows/tests.yml/badge.svg)](https://github.com/kstefanowskiqa/uav-labs/actions/workflows/tests.yml)

# UAV Labs

Moduł `battery_status.py` ocenia stan baterii drona na podstawie procentu, napięcia, temperatury i liczby cel (zwracając statusy takie jak `OK`, `LOW`, `CRITICAL`, `TEMP_CRITICAL` lub `INVALID`), a `test_battery_status.py` weryfikuje progi i przypadki brzegowe.

## Struktura projektu
- `battery_status.py` – logika oceny parametrów baterii i progów bezpieczeństwa.
- `battery_monitor.py` – warstwa domenowa (`BatteryTelemetry`, `BatteryAssessment`, `BatteryMonitor`) niezależna od middleware.
- `test_battery_status.py`, `test_battery_monitor.py` – testy jednostkowe i przypadki brzegowe (`pytest`).

## Roadmapa
- [x] Logika progów baterii i walidacja danych (`NaN`, `inf`, zakresy)
- [x] Testy automatyczne w GitHub Actions (CI)
- [x] Warstwa domenowa `BatteryMonitor`
- [ ] Integracja z węzłem ROS 2 (publisher/subscriber)
- [ ] Symulacja w Gazebo

Uruchomienie testów lokalnie:
```bash
pytest -v