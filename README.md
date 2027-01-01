[![CI Tests](https://github.com/kstefanowskiqa/uav-labs/actions/workflows/tests.yml/badge.svg)](https://github.com/kstefanowskiqa/uav-labs/actions/workflows/tests.yml)

# UAV Labs

Zestaw modułów inżynierskich w Pythonie skupionych wokół telemetrii, bezpieczeństwa lotu i walidacji danych dla systemów bezzałogowych (UAV), z naciskiem na czysty kod, testy jednostkowe (`pytest`) oraz automatyczne CI w GitHub Actions.

## Moduły w repozytorium

### 1. Monitorowanie baterii (`battery_status.py`, `battery_monitor.py`, `ros2_battery_node.py`)
- `battery_status.py` – ocena stanu baterii na podstawie procentu naładowania, napięcia, temperatury i liczby cel (`OK`, `LOW`, `CRITICAL`, `LOW_VOLT`, `TEMP_WARN`, `TEMP_CRITICAL`, `INVALID`) z walidacją wartości brzegowych (`NaN`, `inf`, ujemne wartości).
- `battery_monitor.py` – warstwa domenowa (`BatteryTelemetry`, `BatteryAssessment`, `BatteryMonitor`) oddzielająca logikę progów od middleware.
- `ros2_battery_node.py` – szkielet węzła ROS 2 (`BatteryStatusNode`) owijający `BatteryMonitor` pod tematy `/uav/battery_telemetry` i `/uav/battery_status`.

### 2. Analizator logów telemetrii CSV (`flight_log_analyzer/`)
- Parser i walidator logów lotu (`timestamp_s`, `altitude_m`, `speed_mps`, `voltage_v`, `temperature_c`).
- Odsiewa uszkodzone wiersze (brakujące pola, `NaN`/`inf`, ujemne czasy lub prędkości, niedodatnie napięcie) i wylicza czas lotu, maksymalną wysokość/prędkość, spadek napięcia oraz listę anomalii.

### 3. Maszyna stanów lotu drona (`uav_flight_fsm/`)
- Implementacja FSM (`IDLE → PREFLIGHT_CHECK → ARMED → IN_FLIGHT → RETURN_TO_HOME → LANDED`) z kontrolą dozwolonych przejść (`InvalidTransitionError`).
- Blokuje uzbrojenie (`arm`), jeśli bateria jest poniżej progu lub nie przeszły testy czujników / blokady GPS.

### 4. Monitor strefy lotu – Geofence (`geofence_guard/`)
- Obliczanie odległości GPS od punktu startowego (*home*) wzorem Haversine'a.
- Walidacja współrzędnych (`NaN`, zakresy szerokości/długości) oraz wykrywanie naruszeń promienia strefy i maksymalnej wysokości (`RADIUS_EXCEEDED`, `ALTITUDE_EXCEEDED`, `INVALID_COORDINATES`).

## Uruchomienie testów lokalnie

```bash
pip install pytest
pytest -v