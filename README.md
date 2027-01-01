# UAV Labs

Moduł `battery_status.py` ocenia stan baterii drona na podstawie procentu, napięcia, temperatury i liczby cel (zwracając statusy takie jak `OK`, `LOW`, `CRITICAL`, `TEMP_CRITICAL` lub `INVALID`), a `test_battery_status.py` weryfikuje progi i przypadki brzegowe.

Uruchomienie testów lokalnie:
```bash
pytest -v
