"""Fog cooling and monodisperse extinction at fixed liquid-water content."""
import json
import math


def main():
    density, heat, depth, loss, cooling = 1.2, 1004.0, 50.0, 30.0, 2.0
    duration = density * heat * depth * cooling / loss
    assert math.isclose(duration, 4016)
    liquid_content, radius, efficiency, water_density = 0.05e-3, 10e-6, 2.0, 1000.0
    count = liquid_content / ((4 * math.pi / 3) * water_density * radius**3)
    extinction = count * efficiency * math.pi * radius**2
    alternate = 3 * efficiency * liquid_content / (4 * water_density * radius)
    assert math.isclose(extinction, alternate)
    contrast_range = -math.log(0.02) / extinction
    half_radius_count = 8 * count
    half_radius_extinction = half_radius_count * efficiency * math.pi * (radius / 2)**2
    assert math.isclose(half_radius_extinction, 2 * extinction)
    assert 520 < contrast_range < 525
    print(json.dumps(dict(cooling_seconds=duration,
                          droplet_number_m3=count,
                          extinction_m_inverse=extinction,
                          two_percent_contrast_range_m=contrast_range)))


if __name__ == '__main__':
    main()
