import math
import random

def battery_status(
    percent: float,
    voltage: float = 12.6,
    temperature_c: float = 25.0,
    cell_count: int = 3,
) -> str:
    if not (
        math.isfinite(percent)
        and math.isfinite(voltage)
        and math.isfinite(temperature_c)
    ):
        return "INVALID"

    min_safe_voltage = 3.5 * cell_count  # 10.5 V dla 3S, 14.0 V dla 4S

    # 1. Najpierw sprawdzamt dane ewidentnie błedne    
    if percent < 0 or percent > 100 or voltage <= 0 or cell_count <= 0:
        return "INVALID"
    # 2. Potem krytyczne zagrożenia sprzętowe/bezpieczeństwa
    if temperature_c >= 60 or temperature_c <= -15:
        return "TEMP_CRITICAL"
    if percent <= 15:
        return "CRITICAL"
    # 3. Ostrzeżenia
    if voltage < min_safe_voltage:
        return "LOW_VOLT"
    if temperature_c >= 45 or temperature_c <= 0:
        return "TEMP_WARN"
    if percent <= 30:
        return "LOW"
    
    return "OK"

for _ in range(5):
    cell_count = random.choice([3,4])
    percent = round(random.uniform(0, 100), 1)
    voltage = round(random.uniform(9.5, 12.6), 2)
    temperature_c = round(random.uniform(-20, 70), 1)

    status = battery_status(percent, voltage, temperature_c, cell_count)
    print(
        f"{cell_count}S | {percent:5.1f}% | {voltage:5.2f}V | {temperature_c:5.1f}°C -> {status}"
    )