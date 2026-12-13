"""Tests for coupled map lattice simulation of population dynamics."""

import math

import numpy as np
import pytest

from cline_gemini_dev.maps import (
    CoupledMapLattice,
    diffuse_2d,
    get_map_function,
    logistic_map,
    ricker_map,
    scan_map,
    simulate_map_point,
)


def test_first_class_map_functions() -> None:
    x = np.array([0.5, 1.0, 1.5])

    # Ricker map f(x) = exp(r * (1 - x))
    f_ricker = ricker_map(x, r=2.0)
    assert math.isclose(f_ricker[1], 1.0)
    assert f_ricker[0] > 1.0
    assert f_ricker[2] < 1.0

    # Logistic map f(x) = r * (1 - x)
    f_logistic = logistic_map(x, r=3.0)
    assert math.isclose(f_logistic[1], 0.0)
    assert math.isclose(f_logistic[0], 1.5)

    # Custom first-class user function
    def custom_map(arr: np.ndarray, r: float) -> np.ndarray:
        return np.exp(-r * arr)

    func, name = get_map_function(custom_map)
    assert func is custom_map
    assert name == "custom_map"

    # Named map resolution
    r_func, r_name = get_map_function("ricker")
    assert r_name == "Ricker"
    assert r_func(np.array([1.0]), 2.3)[0] == 1.0

    with pytest.raises(ValueError, match="Unknown map name"):
        get_map_function("unknown_map_xyz")


def test_diffuse_2d() -> None:
    # Uniform field should remain unchanged under diffusion
    x_uni = np.ones((8, 8))
    diff_nearest = diffuse_2d(x_uni, eps=0.2, neighborhood="nearest")
    assert np.allclose(diff_nearest, 1.0)

    diff_moore = diffuse_2d(x_uni, eps=0.2, neighborhood="moore")
    assert np.allclose(diff_moore, 1.0)

    # eps = 0.0 returns unchanged
    x_rand = np.random.default_rng(1).uniform(0, 1, size=(6, 6))
    assert np.array_equal(diffuse_2d(x_rand, eps=0.0), x_rand)

    # Invalid neighborhood
    with pytest.raises(ValueError, match="Unknown neighborhood"):
        diffuse_2d(x_rand, eps=0.1, neighborhood="invalid")


def test_coupled_map_lattice_dynamics() -> None:
    with pytest.raises(ValueError, match="positive"):
        CoupledMapLattice(size=0)

    cml = CoupledMapLattice(
        size=8, map_func=ricker_map, r=2.3, eps=0.1, noise_lambda=0.05
    )
    assert cml.size == 8
    assert cml.x.shape == (8, 8)
    assert np.all(cml.x > 0)

    x_next = cml.step()
    assert x_next.shape == (8, 8)
    assert np.all(x_next >= 0)


def test_simulate_map_point_q2_and_q3() -> None:
    # Test q=2 cycle (standard Noble et al. 2-cycle amplitude)
    res2 = simulate_map_point(
        map_func=ricker_map,
        size=8,
        noise_lambda=0.14,
        sweeps=50,
        burnin=10,
        q_cycle=2,
        seed=42,
    )
    assert res2["size"] == 8
    assert res2["q_cycle"] == 2
    assert 0.0 <= res2["m_L"] <= 1.0
    assert res2["chi_L"] >= 0.0
    assert res2["xi_L"] >= 0.0
    assert res2["n_samples"] > 0

    # Test generalized q=3 cycle
    res3 = simulate_map_point(
        map_func=ricker_map,
        size=8,
        noise_lambda=0.14,
        sweeps=30,
        burnin=10,
        q_cycle=3,
        seed=42,
    )
    assert res3["q_cycle"] == 3
    assert res3["m_L"] >= 0.0


def test_scan_map() -> None:
    # Test scan with default parameters
    results = scan_map(
        map_func="ricker",
        size=8,
        tau_range=(-0.02, 0.02),
        n_points=3,
        sweeps=30,
        burnin=5,
        seed=123,
    )
    assert len(results) == 3
    assert all(r["map_name"] == "Ricker" for r in results)
    assert all("m_L" in r and "chi_L" in r and "xi_L" in r for r in results)


def test_bring_your_own_order_parameter() -> None:
    # User-defined custom order parameter: difference between max and min across cycle
    def custom_order_param(history: list[np.ndarray]) -> np.ndarray:
        stacked = np.stack(history, axis=0)
        return 0.5 * (np.max(stacked, axis=0) - np.min(stacked, axis=0))

    res = simulate_map_point(
        map_func=ricker_map,
        size=8,
        noise_lambda=0.14,
        sweeps=30,
        burnin=5,
        q_cycle=3,
        order_param_func=custom_order_param,
        seed=99,
    )
    assert res["q_cycle"] == 3
    assert res["m_L"] >= 0.0
    assert res["chi_L"] >= 0.0
