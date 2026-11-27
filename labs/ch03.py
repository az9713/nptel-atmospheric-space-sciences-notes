"""Rotating-frame signs, inertial motion, and curved-flow balance."""
import json
import math


def main():
    coriolis, density, gradient = 1e-4, 1.2, 0.001
    geostrophic = -gradient / (density * coriolis)
    assert geostrophic < 0
    assert abs(coriolis * geostrophic + gradient / density) < 1e-14
    speed_errors = []
    for time in range(0, 100000, 37):
        u, v = 10 * math.cos(coriolis * time), -10 * math.sin(coriolis * time)
        speed_errors.append(abs(u*u + v*v - 100))
    assert max(speed_errors) < 1e-12
    pressure_acceleration, radius = 0.001, 1e5
    curved = (-coriolis * radius + math.sqrt(
        (coriolis * radius)**2 + 4 * pressure_acceleration * radius)) / 2
    assert math.isclose(curved**2 / radius + coriolis * curved,
                        pressure_acceleration)
    assert 6.17 < curved < 6.19
    viscosity, wave_number, time = 1.5e-5, 2.0, 1000.0
    damping = math.exp(-viscosity * wave_number**2 * time)
    assert 0 < damping < 1
    print(json.dumps(dict(geostrophic_east_velocity_m_s=geostrophic,
                          inertial_period_hours=2 * math.pi / coriolis / 3600,
                          max_speed_squared_error=max(speed_errors),
                          cyclonic_gradient_wind_m_s=curved,
                          viscous_amplitude_fraction=damping,
                          Rossby_1000km=10 / (coriolis * 1e6))))


if __name__ == '__main__':
    main()
