"""Mirror turning fields, angular fractions, and flux weighting."""
import json
import math


def main():
    ratio = 4.0
    half_angle = math.asin(1 / math.sqrt(ratio))
    fraction = 1 - math.cos(half_angle)
    # Isotropic directions are uniform in cos(alpha), not alpha.
    samples = 100000
    count = sum(abs(-1 + 2 * (i + 0.5) / samples) > math.cos(half_angle)
                for i in range(samples))
    sampled = count / samples
    assert abs(sampled - fraction) < 2 / samples
    alpha = math.radians(45)
    turning_ratio = 1 / math.sin(alpha)**2
    assert math.isclose(turning_ratio, 2)
    total_energy, central_field = 1.0, 1.0
    moment = total_energy * math.sin(alpha)**2 / central_field
    for index in range(101):
        local_field = 1 + index * (turning_ratio - 1) / 100
        perpendicular = moment * local_field
        parallel = total_energy - perpendicular
        assert parallel > -1e-14
        assert math.isclose(parallel + perpendicular, total_energy)
    flux_fraction = math.sin(half_angle)**2
    assert math.isclose(flux_fraction, 1 / ratio)
    assert not math.isclose(flux_fraction, fraction)
    print(json.dumps(dict(loss_cone_half_angle_degrees=math.degrees(half_angle),
                          two_cone_population_fraction=fraction,
                          deterministic_sample_fraction=sampled,
                          outward_hemisphere_flux_fraction=flux_fraction,
                          turning_field_ratio_for_45_degrees=turning_ratio)))


if __name__ == '__main__':
    main()
