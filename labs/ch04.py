"""Hydrostatic teaching checks. Standard library only; no file effects."""
import json
import math


def integrate(function, lower, upper, count=10000):
    step = (upper - lower) / count
    return step * sum(function(lower + (i + 0.5) * step)
                      for i in range(count))


def main():
    gas, gravity, temperature = 287.0, 9.81, 280.0
    ratio = 2.0
    thickness = gas * temperature / gravity * math.log(ratio)
    numerical = gas / gravity * integrate(
        lambda log_p: temperature, math.log(50000), math.log(100000))
    assert math.isclose(thickness, numerical, rel_tol=1e-12)
    assert math.isclose(math.log(1000 / 500), math.log(100000 / 50000))
    warming = gas * 10 / gravity * math.log(ratio)
    assert math.isclose(warming / thickness, 10 / temperature)
    radius, altitude = 6371000.0, 10000.0
    geopotential_height = radius * altitude / (radius + altitude)
    assert 15 < altitude - geopotential_height < 16
    lapse, initial, z = 0.006, 290.0, 5000.0
    analytic = (1 - lapse * z / initial) ** (gravity / (gas * lapse))
    numerical = math.exp(-integrate(
        lambda h: gravity / (gas * (initial - lapse * h)), 0, z))
    assert math.isclose(analytic, numerical, rel_tol=1e-9)
    print(json.dumps(dict(thickness_m=thickness, warming_10K_m=warming,
                          geopotential_height_m=geopotential_height,
                          lapse_column_pressure_ratio=analytic)))


if __name__ == '__main__':
    main()
