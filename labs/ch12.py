"""Reaction-order comparison with an independent RK4 decay integration."""
import json
import math


def main():
    initial, alpha, beta = 1e11, 1e-12, 0.01
    density = initial
    step = 0.01
    for _ in range(10000):
        def rate(value):
            return -alpha * value**2
        k1 = rate(density)
        k2 = rate(density + step * k1 / 2)
        k3 = rate(density + step * k2 / 2)
        k4 = rate(density + step * k3)
        density += step * (k1 + 2*k2 + 2*k3 + k4) / 6
    exact = initial / (1 + alpha * initial * 100)
    assert math.isclose(density, exact, rel_tol=1e-10)
    first_order = initial * math.exp(-beta * 100)
    assert not math.isclose(first_order, exact, rel_tol=0.1)
    production = 1e10
    equilibrium = math.sqrt(production / alpha)
    assert math.isclose(alpha * equilibrium**2, production)
    relaxation = 1 / (2 * alpha * equilibrium)
    transport = 1e5 / 100
    assert relaxation < transport
    print(json.dumps(dict(quadratic_density_after_100s=density,
                          first_order_density_after_100s=first_order,
                          equilibrium_density_m3=equilibrium,
                          linear_relaxation_seconds=relaxation,
                          advection_seconds=transport)))


if __name__ == '__main__':
    main()
