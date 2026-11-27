"""Direct transmission, deposition, and one-layer energy budgets."""
import json
import math


def main():
    transmissions = [math.exp(-tau) for tau in (0, 1, 3)]
    assert transmissions[0] == 1 and transmissions[2] < 0.05
    samples = [(i / 10000, (i / 10000) * math.exp(-i / 10000))
               for i in range(1, 50001)]
    peak, _ = max(samples, key=lambda point: point[1])
    assert abs(peak - 1) < 1e-8
    sigma, flux = 5.670374419e-8, 238.175
    layer = (flux / sigma) ** 0.25
    surface = (2 * flux / sigma) ** 0.25
    assert math.isclose(sigma * surface**4, 2 * sigma * layer**4)
    assert math.isclose(flux + sigma * layer**4, sigma * surface**4)
    energy_ratio = (1000 / 100) / 1e6
    assert math.isclose(energy_ratio, 1e-5)
    print(json.dumps(dict(transmission=transmissions,
                          deposition_peak_optical_depth=peak,
                          layer_temperature_K=layer,
                          surface_temperature_K=surface,
                          rare_hot_gas_energy_density_ratio=energy_ratio)))


if __name__ == '__main__':
    main()
