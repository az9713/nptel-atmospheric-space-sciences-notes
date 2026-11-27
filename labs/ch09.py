"""Linear parcel stability, conserved oscillator energy, and CAPE."""
import json
import math


def main():
    gravity, temperature, dry_lapse, environment = 9.81, 280.0, 9.81 / 1004, 0.006
    frequency_squared = gravity / temperature * (dry_lapse - environment)
    frequency = math.sqrt(frequency_squared)
    errors = []
    for time in range(2000):
        displacement = 100 * math.cos(frequency * time)
        speed = -100 * frequency * math.sin(frequency * time)
        energy = (speed**2 + frequency_squared * displacement**2) / 2
        errors.append(abs(energy - frequency_squared * 100**2 / 2))
    assert max(errors) < 1e-12

    def buoyancy(z):
        return max(0, 0.2 * (1 - abs(z - 3000) / 2000))

    numerical_cape = sum(buoyancy(i + 0.5) for i in range(1000, 5000))
    assert math.isclose(numerical_cape, 400, rel_tol=1e-12)
    instability_rate = math.sqrt(gravity / temperature * (0.012 - dry_lapse))
    assert instability_rate > 0
    logarithmic_theta_gradient = -environment / temperature + gravity / (1004 * temperature)
    assert math.isclose(gravity * logarithmic_theta_gradient, frequency_squared)
    print(json.dumps(dict(N_squared_s_inverse2=frequency_squared,
                          period_seconds=2 * math.pi / frequency,
                          max_energy_error_J_kg=max(errors),
                          CAPE_J_kg=numerical_cape,
                          ideal_updraft_m_s=math.sqrt(2 * numerical_cape),
                          unstable_e_folding_seconds=1 / instability_rate)))


if __name__ == '__main__':
    main()
