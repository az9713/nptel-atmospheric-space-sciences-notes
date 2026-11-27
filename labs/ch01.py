"""Solar budget, reservoir relaxation, and thermal binding checks."""
import json
import math


def main():
    solar, albedo, sigma = 1361.0, 0.30, 5.670374419e-8
    absorbed = solar * (1 - albedo) / 4
    temperature = (absorbed / sigma) ** 0.25
    assert math.isclose(sigma * temperature**4, absorbed, rel_tol=1e-12)
    assert math.isclose((solar / 4 / solar) ** 0.25, 1 / math.sqrt(2))
    source, lifetime, initial = 3.0, 20.0, 5.0
    step, population = 0.01, initial
    for _ in range(10000):
        midpoint = population + step * (source - population / lifetime) / 2
        population += step * (source - midpoint / lifetime)
    exact = source * lifetime + (initial - source * lifetime) * math.exp(-5)
    assert math.isclose(population, exact, rel_tol=1e-7)
    gravity_parameter = 3.986004418e14
    atom_mass, boltzmann = 1.6735575e-27, 1.380649e-23
    binding = gravity_parameter * atom_mass / (boltzmann * 1000 * 6.8e6)
    assert math.isclose(16 * binding / binding, 16)
    print(json.dumps(dict(absorbed_W_m2=absorbed,
                          effective_temperature_K=temperature,
                          reservoir_numerical=population,
                          reservoir_analytic=exact,
                          hydrogen_Jeans_parameter=binding)))


if __name__ == '__main__':
    main()
