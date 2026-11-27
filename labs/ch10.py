"""Rain-rate and reflectivity moments; a synthetic selection-bias example."""
import json
import math


def population(diameter_mm, count, speed):
    diameter_m = diameter_mm / 1000
    rate = math.pi / 6 * diameter_m**3 * count * speed * 3.6e6
    water = math.pi / 6 * diameter_m**3 * count * 1000
    reflectivity = count * diameter_mm**6
    return dict(rate_mm_h=rate, water_kg_m3=water,
                Z_mm6_m3=reflectivity, dBZ=10 * math.log10(reflectivity))


def main():
    small = population(1, 100, 4)
    large = population(2, 100 / 64, 4)
    assert small['Z_mm6_m3'] == large['Z_mm6_m3'] == 100
    assert math.isclose(large['rate_mm_h'], small['rate_mm_h'] / 8)
    assert math.isclose(small['rate_mm_h'], 0.7539822368615504)
    # Synthetic zero-effect treatment targeted at wetter natural conditions.
    natural_wet, natural_dry = [10, 12, 14, 16], [2, 4, 6, 8]
    biased_difference = sum(natural_wet) / 4 - sum(natural_dry) / 4
    balanced_treated = [10, 14, 2, 6]
    balanced_control = [12, 16, 4, 8]
    balanced_difference = sum(balanced_treated) / 4 - sum(balanced_control) / 4
    assert biased_difference == 8
    assert balanced_difference == -2  # finite assignment noise, no causal effect
    print(json.dumps(dict(small_drop_population=small,
                          equal_Z_large_drop_population=large,
                          synthetic_selection_bias=biased_difference,
                          synthetic_balanced_assignment_difference=balanced_difference,
                          true_synthetic_treatment_effect=0)))


if __name__ == '__main__':
    main()
