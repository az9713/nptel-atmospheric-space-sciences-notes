"""Mixture density and dry-adiabatic invariants."""
import json
import math


def main():
    dry_gas, vapor_gas, heat = 287.0, 461.5, 1004.0
    epsilon = dry_gas / vapor_gas
    temperature, pressure, vapor = 300.0, 100000.0, 2000.0
    mixing = epsilon * vapor / (pressure - vapor)
    specific = mixing / (1 + mixing)
    virtual = temperature / (1 - (1 - epsilon) * vapor / pressure)
    alternative = temperature * (1 + (1 / epsilon - 1) * specific)
    density = (pressure - vapor) / (dry_gas * temperature)
    density += vapor / (vapor_gas * temperature)
    assert math.isclose(virtual, alternative, rel_tol=1e-14)
    assert math.isclose(density, pressure / (dry_gas * virtual))
    assert density < pressure / (dry_gas * temperature)
    adiabat = []
    for final_pressure in (100000, 90000, 80000, 50000):
        final_temperature = temperature * (final_pressure / pressure) ** (dry_gas / heat)
        theta = final_temperature * (pressure / final_pressure) ** (dry_gas / heat)
        assert math.isclose(theta, temperature, rel_tol=1e-14)
        adiabat.append([final_pressure, final_temperature, theta])
    assert heat - dry_gas == 717
    print(json.dumps(dict(virtual_temperature_K=virtual,
                          density_kg_m3=density,
                          mixing_ratio_kg_kg=mixing,
                          dry_lapse_K_km=9.81 / heat * 1000,
                          adiabatic_states=adiabat)))


if __name__ == '__main__':
    main()
