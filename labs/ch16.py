"""Gradient and curvature drift weights, signs, and current addition."""
import json
import math


def cross(left, right):
    a, b, c = left
    x, y, z = right
    return (b*z-c*y, c*x-a*z, a*y-b*x)


def main():
    charge, magnetic, length, curvature_radius = 1.602176634e-19, 50e-6, 1e5, 1e5
    perpendicular_energy = parallel_energy = 100 * charge
    gradient = perpendicular_energy / (charge * magnetic * length)
    curvature = 2 * parallel_energy / (charge * magnetic * curvature_radius)
    assert math.isclose(gradient, 20)
    assert math.isclose(curvature, 40)
    assert cross((0, 0, 1), (0, 1, 0)) == (-1, 0, 0)
    ion_velocity, electron_velocity, density = -gradient, gradient, 1e6
    ion_current = density * charge * ion_velocity
    electron_current = density * (-charge) * electron_velocity
    assert ion_current < 0 and electron_current < 0
    assert math.isclose(ion_current, electron_current)
    # B=B(y) zhat has zero field-line curvature, but nonzero gradient.
    straight_field_curvature = 0.0
    assert straight_field_curvature == 0 and gradient > 0
    proton_radius = math.sqrt(2 * 1.67262192595e-27 * perpendicular_energy) / (charge * magnetic)
    assert proton_radius / length < 1e-3
    print(json.dumps(dict(gradient_drift_m_s=gradient,
                          curvature_drift_m_s=curvature,
                          ion_current_A_m2=ion_current,
                          electron_current_A_m2=electron_current,
                          total_current_A_m2=ion_current + electron_current,
                          gyroradius_to_gradient_length=proton_radius / length)))


if __name__ == '__main__':
    main()
