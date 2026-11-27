"""Piecewise mountain parcel: saturation and free-convection thresholds."""
import json
import math


def main():
    surface, dewpoint = 300.0, 290.0
    dry_lapse, dew_lapse, moist_lapse, environment_lapse = 9.81 / 1004, 0.0018, 0.005, 0.007
    condensation = (surface - dewpoint) / (dry_lapse - dew_lapse)

    def parcel(z):
        if z <= condensation:
            return surface - dry_lapse * z
        return surface - dry_lapse * condensation - moist_lapse * (z - condensation)

    def environment(z):
        return surface - environment_lapse * z

    deficit = environment(condensation) - parcel(condensation)
    free_convection = condensation + deficit / (environment_lapse - moist_lapse)
    assert 1200 < condensation < 1300
    assert deficit > 0
    assert free_convection > condensation
    assert math.isclose(parcel(free_convection), environment(free_convection))
    assert parcel(condensation / 2) < environment(condensation / 2)
    assert parcel(free_convection + 100) > environment(free_convection + 100)
    buoyancy = 9.81 * (301 - 300) / 300
    assert math.isclose(buoyancy, 0.0327)
    print(json.dumps(dict(LCL_m=condensation,
                          temperature_deficit_at_LCL_K=deficit,
                          free_convection_level_m=free_convection,
                          one_kelvin_buoyancy_m_s2=buoyancy)))


if __name__ == '__main__':
    main()
