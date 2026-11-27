"""Exact uniform crossed-field orbits and Euler false heating."""
import json
import math


def main():
    charge, mass, field, electric = 1.602176634e-19, 1.67262192595e-27, 50e-6, 0.01
    energy = 100 * charge
    speed = math.sqrt(2 * energy / mass)
    omega = charge * field / mass
    radius = speed / abs(omega)
    period = 2 * math.pi / abs(omega)
    drift = -electric / field
    errors = []
    for fraction in (0, 0.1, 0.25, 0.7, 1.0, 2.0):
        time = period * fraction
        # Residual drift-frame initial velocity is (speed, 0).
        vx = speed * math.cos(omega * time)
        vy = drift - speed * math.sin(omega * time)
        x = speed * math.sin(omega * time) / omega
        y = drift * time + speed * (math.cos(omega * time) - 1) / omega
        guiding_x = x + (vy - drift) / omega
        guiding_y = y - vx / omega
        errors.extend([abs(guiding_x), abs(guiding_y - (drift * time - speed / omega))])
        assert math.isclose(vx**2 + (vy - drift)**2, speed**2, rel_tol=1e-14)
    assert max(errors) < 1e-12
    u, v, normalized_step = 1.0, 0.0, 0.1
    euler_energy_factor = (u + normalized_step * v)**2 + (v - normalized_step*u)**2
    assert math.isclose(euler_energy_factor, 1.01)
    electric_acceleration = charge * electric / mass
    assert electric_acceleration > 0
    print(json.dumps(dict(proton_speed_m_s=speed,
                          gyroradius_m=radius, gyroperiod_s=period,
                          electric_drift_y_m_s=drift,
                          max_guiding_center_residual_m=max(errors),
                          Euler_one_step_energy_factor=euler_energy_factor,
                          electric_only_acceleration_m_s2=electric_acceleration)))


if __name__ == '__main__':
    main()
