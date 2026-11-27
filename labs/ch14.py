"""Two-stage ion chemistry and linear collective plasma checks."""
import json
import math


def main():
    production, recombination, conversion = 1e10, 1e-12, 0.1
    atomic = production / conversion
    electrons = (atomic + math.sqrt(atomic**2 + 4*production/recombination)) / 2
    molecular = production / (recombination * electrons)
    assert math.isclose(atomic + molecular, electrons)
    assert math.isclose(conversion * atomic, recombination * molecular * electrons)
    epsilon, boltzmann, charge, mass = 8.8541878128e-12, 1.380649e-23, 1.602176634e-19, 9.1093837139e-31
    density, temperature = 1e11, 1000.0
    debye = math.sqrt(epsilon * boltzmann * temperature / (density * charge**2))
    angular = math.sqrt(density * charge**2 / (epsilon * mass))
    thermal = math.sqrt(boltzmann * temperature / mass)
    assert math.isclose(debye * angular, thermal, rel_tol=1e-14)
    # In dimensionless r/lambda, u=r*phi is proportional to exp(-r/lambda).
    x, step = 2.0, 0.001
    second = (math.exp(-(x+step)) - 2*math.exp(-x) + math.exp(-(x-step))) / step**2
    assert math.isclose(second, math.exp(-x), rel_tol=1e-6)
    count = 4*math.pi/3 * density * debye**3
    assert count > 1e5
    print(json.dumps(dict(two_stage_electrons_m3=electrons,
                          Debye_length_m=debye,
                          plasma_frequency_Hz=angular / (2 * math.pi),
                          particles_per_Debye_sphere=count,
                          thermal_speed_m_s=thermal)))


if __name__ == '__main__':
    main()
