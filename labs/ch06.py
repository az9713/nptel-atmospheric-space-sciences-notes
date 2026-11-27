"""Humidity and dilute pseudoadiabatic model checks."""
import json
import math


def saturation(temperature):
    return 611.2 * math.exp(2.5e6 / 461.5 * (1 / 273.15 - 1 / temperature))


def moist_lapse(temperature, mixing):
    return 9.81 * (1 + 2.5e6 * mixing / (287 * temperature)) / (
        1004 + 2.5e6**2 * mixing / (461.5 * temperature**2))


def main():
    temperature, pressure, vapor = 293.15, 100000.0, 1000.0
    mixing = (287 / 461.5) * vapor / (pressure - vapor)
    recovered = mixing * pressure / (287 / 461.5 + mixing)
    assert math.isclose(recovered, vapor)
    dewpoint = 1 / (1 / 273.15 - 461.5 / 2.5e6 * math.log(vapor / 611.2))
    assert math.isclose(saturation(dewpoint), vapor, rel_tol=1e-13)
    increment = 0.001
    derivative = (math.log(saturation(300 + increment))
                  - math.log(saturation(300 - increment))) / (2 * increment)
    assert math.isclose(derivative, 2.5e6 / (461.5 * 300**2), rel_tol=1e-9)
    assert math.isclose(moist_lapse(280, 0), 9.81 / 1004)
    assert 0 < moist_lapse(280, 0.010) < moist_lapse(280, 0)
    print(json.dumps(dict(saturation_293K_Pa=saturation(temperature),
                          relative_humidity_percent=100 * vapor / saturation(temperature),
                          mixing_ratio_g_kg=1000 * mixing,
                          dewpoint_K=dewpoint,
                          saturation_log_derivative_K_inverse=derivative,
                          moist_lapse_K_km=1000 * moist_lapse(280, 0.010))))


if __name__ == '__main__':
    main()
