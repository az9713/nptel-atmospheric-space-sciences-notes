"""Kohler activation, stability, diffusion, and thermal resistance."""
import json
import math


def main():
    curvature, solute = 1.1e-9, 1e-21

    def equilibrium(radius):
        return curvature / radius - solute / radius**3

    critical_radius = math.sqrt(3 * solute / curvature)
    critical_supersaturation = 2 * curvature / (3 * critical_radius)
    radii = [critical_radius * (0.5 + i / 10000) for i in range(15001)]
    numerical_peak = max(radii, key=equilibrium)
    assert math.isclose(numerical_peak, critical_radius, rel_tol=1e-12)
    assert math.isclose(equilibrium(critical_radius), critical_supersaturation)
    h = critical_radius * 1e-4
    stable_slope = (equilibrium(0.8 * critical_radius + h)
                    - equilibrium(0.8 * critical_radius - h)) / (2 * h)
    unstable_slope = (equilibrium(1.2 * critical_radius + h)
                      - equilibrium(1.2 * critical_radius - h)) / (2 * h)
    assert stable_slope > 0 and unstable_slope < 0
    growth = 1e-12
    time = ((20e-6)**2 - (10e-6)**2) / (2 * growth)
    assert math.isclose(time, 150)
    temperature, diffusivity, conductivity = 280.0, 2.4e-5, 0.025
    saturation_pressure = 611.2 * math.exp(2.5e6 / 461.5 * (1 / 273.15 - 1 / temperature))
    vapor_density = saturation_pressure / (461.5 * temperature)
    diffusive = 1000 / (diffusivity * vapor_density)
    thermal = 1000 * 2.5e6 / (conductivity * temperature) * (2.5e6 / (461.5 * temperature) - 1)
    assert thermal > 0
    assert 1 / (diffusive + thermal) < 1 / diffusive
    print(json.dumps(dict(critical_radius_m=critical_radius,
                          critical_supersaturation=critical_supersaturation,
                          growth_10_to_20_micrometres_seconds=time,
                          diffusive_resistance_s_m2=diffusive,
                          thermal_resistance_s_m2=thermal)))


if __name__ == '__main__':
    main()
