"""Chapman profile maxima, alpha density, and integrated photon budget."""
import json
import math


def production(x, cosine):
    return math.exp(1 - x - math.exp(-x) / cosine)


def main():
    rows = []
    for degrees in (0, 30, 45, 60, 80):
        cosine = math.cos(math.radians(degrees))
        predicted_peak = -math.log(cosine)
        grid = [-3 + i * 0.001 for i in range(11001)]
        peak = max(grid, key=lambda x: production(x, cosine))
        assert abs(peak - predicted_peak) < 0.001
        assert math.isclose(production(predicted_peak, cosine), cosine, rel_tol=1e-13)
        step = 0.001
        integral = step * sum(production(-8 + (i + 0.5)*step, cosine)
                              for i in range(28000))
        # Normalization is to P_m0 = eta F_infinity / (e H).
        assert math.isclose(integral / math.e, cosine, rel_tol=1e-7)
        density_fraction = math.sqrt(production(predicted_peak, cosine))
        assert math.isclose(density_fraction, math.sqrt(cosine))
        rows.append(dict(zenith_degrees=degrees,
                         peak_shift_H=predicted_peak,
                         production_peak_fraction=cosine,
                         electron_peak_fraction=density_fraction,
                         integrated_projected_photon_fraction=integral / math.e))
    print(json.dumps(rows))


if __name__ == '__main__':
    main()
