"""Emission energy, quenching, optically thin brightness, and ambiguity."""
import json
import math


def main():
    planck, light, charge = 6.62607015e-34, 299792458.0, 1.602176634e-19
    green = planck * light / (557.7e-9 * charge)
    red = planck * light / (630e-9 * charge)
    assert green > red
    production, radiative, collision = 1e8, 1.0, 9.0
    equilibrium = production / (radiative + collision)
    photons = radiative * equilibrium
    assert math.isclose(photons / production, 0.1)
    duration = 1.0
    initial = 0.0
    exact = equilibrium + (initial - equilibrium) * math.exp(-(radiative + collision)*duration)
    assert 0 < exact < equilibrium
    brightness = 1e8 * 10000 / 1e10
    assert brightness == 100
    radiance = 1e8 * 10000 / (4 * math.pi)
    assert math.isclose(4 * math.pi * radiance / 1e10, brightness)
    profile_a, profile_b, path_lengths = [1, 3], [2, 2], [1, 1]
    observed_a = sum(x*y for x, y in zip(profile_a, path_lengths))
    observed_b = sum(x*y for x, y in zip(profile_b, path_lengths))
    assert profile_a != profile_b and observed_a == observed_b
    print(json.dumps(dict(green_photon_eV=green, red_photon_eV=red,
                          photon_yield=photons / production,
                          effective_lifetime_s=1 / (radiative + collision),
                          excited_population_after_1s=exact,
                          brightness_Rayleigh=brightness,
                          distinct_profiles_same_observation=observed_a)))


if __name__ == '__main__':
    main()
