"""Coupled map lattice simulations for spatial population dynamics."""

from __future__ import annotations

import math
from collections.abc import Callable
from typing import Any

import numpy as np

# Type alias for first-class map functions: f(x, r) -> per-capita growth factor
MapCallable = Callable[[np.ndarray, float], np.ndarray]

# Type alias for bring-your-own order parameter functions: history of q lattice states -> local amplitude field
OrderParameterCallable = Callable[[list[np.ndarray]], np.ndarray]


def fourier_cycle_order_parameter(history: list[np.ndarray]) -> np.ndarray:
    """Default discrete Fourier phase weighting for cycle order parameter.

    Phi = (1 / q) * sum_{k=0}^{q-1} exp(2j * pi * k / q) * X_k

    For q=2, this simplifies to the canonical 2-cycle amplitude (X_1 - X_0) / 2.
    """
    q = len(history)
    if q == 2:
        return (history[1] - history[0]) / 2.0
    phi = np.zeros(history[0].shape, dtype=complex)
    for k, x_k in enumerate(history):
        phi += (np.exp(2j * np.pi * k / q) / q) * x_k
    return phi


def ricker_map(x: np.ndarray, r: float = 2.3) -> np.ndarray:
    """Per-capita density dependence for the Ricker map: f(x) = exp(r * (1 - x))."""
    return np.exp(r * (1.0 - x))


def logistic_map(x: np.ndarray, r: float = 3.3) -> np.ndarray:
    """Per-capita density dependence for the Logistic map: f(x) = r * (1 - x)."""
    return r * (1.0 - x)


DEFAULT_MAP_PARAMS: dict[str, dict[str, Any]] = {
    "ricker": {
        "func": ricker_map,
        "name": "Ricker",
        "r": 2.3,
        "eps": 0.1,
        "lambda_c": 0.14131,
        "a_model": 2.60,
        "b_model": 2.028,
        "neighborhood": "nearest",
    },
    "logistic": {
        "func": logistic_map,
        "name": "Logistic",
        "r": 3.3,
        "eps": 0.1,
        "lambda_c": 0.05074,
        "a_model": 2.85,
        "b_model": 7.228,
        "neighborhood": "nearest",
    },
    "ricker-moore": {
        "func": ricker_map,
        "name": "Ricker-Moore",
        "r": 2.3,
        "eps": 0.1,
        "lambda_c": 0.15016,
        "a_model": 2.65,
        "b_model": 2.179,
        "neighborhood": "moore",
    },
}


def get_map_function(name_or_func: str | MapCallable) -> tuple[MapCallable, str]:
    """Resolve a map function from a string name or return the callable directly."""
    if isinstance(name_or_func, str):
        key = name_or_func.strip().lower()
        if key in DEFAULT_MAP_PARAMS:
            return DEFAULT_MAP_PARAMS[key]["func"], DEFAULT_MAP_PARAMS[key]["name"]
        raise ValueError(
            f"Unknown map name '{name_or_func}'. Available: {list(DEFAULT_MAP_PARAMS.keys())}"
        )
    name = getattr(name_or_func, "__name__", "CustomMap")
    return name_or_func, name


def diffuse_2d(
    x: np.ndarray, eps: float = 0.1, neighborhood: str = "nearest"
) -> np.ndarray:
    """Apply 2D spatial dispersal with periodic boundary conditions."""
    if eps <= 0.0:
        return x

    # 4 nearest neighbors: (up, down, left, right)
    up = np.roll(x, -1, axis=0)
    down = np.roll(x, 1, axis=0)
    left = np.roll(x, -1, axis=1)
    right = np.roll(x, 1, axis=1)

    if neighborhood == "nearest":
        nn_sum = up + down + left + right
        return (1.0 - eps) * x + (eps / 4.0) * nn_sum

    if neighborhood == "moore":
        diag_ul = np.roll(up, -1, axis=1)
        diag_ur = np.roll(up, 1, axis=1)
        diag_dl = np.roll(down, -1, axis=1)
        diag_dr = np.roll(down, 1, axis=1)
        all_neighbors = up + down + left + right + diag_ul + diag_ur + diag_dl + diag_dr
        return (1.0 - eps) * x + (eps / 8.0) * all_neighbors

    raise ValueError(
        f"Unknown neighborhood '{neighborhood}'. Must be 'nearest' or 'moore'."
    )


class CoupledMapLattice:
    """2D Coupled Map Lattice simulation with multiplicative environmental noise."""

    def __init__(
        self,
        size: int = 32,
        map_func: MapCallable = ricker_map,
        r: float = 2.3,
        eps: float = 0.1,
        noise_lambda: float = 0.14131,
        neighborhood: str = "nearest",
        rng: np.random.Generator | None = None,
        mu0: float = 0.5,
        sig0: float = 0.1,
    ) -> None:
        if size <= 0:
            raise ValueError("Lattice size must be positive.")
        self.size = size
        self.N = size * size
        self.map_func = map_func
        self.r = r
        self.eps = eps
        self.noise_lambda = noise_lambda
        self.neighborhood = neighborhood
        self.rng = rng if rng is not None else np.random.default_rng()

        init = self.rng.normal(loc=mu0, scale=sig0, size=(size, size))
        self.x = np.clip(init, 1e-6, 10.0)

    def step(self) -> np.ndarray:
        """Advance one generation with multiplicative Gaussian noise and dispersal."""
        fx = self.map_func(self.x, self.r)
        noise = self.rng.normal(0.0, 1.0, size=(self.size, self.size))
        x_prime = self.x * fx * (1.0 + self.noise_lambda * noise)
        x_prime = np.maximum(0.0, x_prime)

        self.x = diffuse_2d(x_prime, eps=self.eps, neighborhood=self.neighborhood)
        return self.x


def compute_structure_factor(field: np.ndarray) -> tuple[float, float]:
    """Compute structure factor at k=(0,0) and k_min from a 2D scalar field."""
    N = field.size
    ft = np.fft.fft2(field)
    abs_ft_sq = np.abs(ft) ** 2
    g00 = float(abs_ft_sq[0, 0] / N)
    gk = float(0.5 * (abs_ft_sq[1, 0] + abs_ft_sq[0, 1]) / N)
    return g00, gk


def simulate_map_point(
    map_func: MapCallable | str = ricker_map,
    size: int = 32,
    noise_lambda: float = 0.14131,
    r: float = 2.3,
    eps: float = 0.1,
    neighborhood: str = "nearest",
    sweeps: int = 1000,
    burnin: int = 200,
    sample_interval: int = 2,
    q_cycle: int = 2,
    order_param_func: OrderParameterCallable | None = None,
    lambda_c: float | None = None,
    seed: int | None = None,
) -> dict[str, Any]:
    """Simulate a coupled map lattice at a single noise level and compute statistics."""
    func, _name = get_map_function(map_func)
    rng = np.random.default_rng(seed)
    calc_order_param = (
        order_param_func
        if order_param_func is not None
        else fourier_cycle_order_parameter
    )

    cml = CoupledMapLattice(
        size=size,
        map_func=func,
        r=r,
        eps=eps,
        noise_lambda=noise_lambda,
        neighborhood=neighborhood,
        rng=rng,
    )

    for _ in range(burnin):
        for _ in range(q_cycle):
            cml.step()

    m_samples: list[float] = []
    g00_sum = 0.0
    gk_sum = 0.0
    n_samples = 0
    history: list[np.ndarray] = []

    for s in range(sweeps):
        history.clear()
        for _ in range(q_cycle):
            history.append(np.copy(cml.step()))

        if s % sample_interval == 0:
            phi = calc_order_param(history)
            if np.iscomplexobj(phi):
                m_t = float(np.abs(np.mean(phi)))
                g00, gk = compute_structure_factor(np.real(phi))
            else:
                m_t = float(np.mean(phi))
                g00, gk = compute_structure_factor(phi)

            m_samples.append(m_t)
            g00_sum += g00
            gk_sum += gk
            n_samples += 1

    m_arr = np.array(m_samples)
    abs_m = np.abs(m_arr)
    m_L = float(np.mean(abs_m))
    m2_mean = float(np.mean(m_arr**2))
    m4_mean = float(np.mean(m_arr**4))

    N = size * size
    chi_L = float(N * (m2_mean - m_L**2))
    binder_u = float(1.0 - m4_mean / (3.0 * (m2_mean**2))) if m2_mean > 0 else 0.0

    mean_g00 = g00_sum / n_samples if n_samples > 0 else 0.0
    mean_gk = gk_sum / n_samples if n_samples > 0 else 0.0

    if mean_gk > 0 and mean_g00 > mean_gk:
        xi_L = float((size / (2.0 * np.pi)) * math.sqrt(mean_g00 / mean_gk - 1.0))
    else:
        xi_L = 0.0

    tau_lambda = (
        (noise_lambda - lambda_c) / noise_lambda
        if (lambda_c is not None and noise_lambda > 0)
        else 0.0
    )

    return {
        "size": size,
        "N": N,
        "lambda": noise_lambda,
        "lambda_c": lambda_c,
        "tau_lambda": tau_lambda,
        "r": r,
        "eps": eps,
        "neighborhood": neighborhood,
        "q_cycle": q_cycle,
        "m_L": m_L,
        "chi_L": max(0.0, chi_L),
        "xi_L": xi_L,
        "binder_u": binder_u,
        "n_samples": n_samples,
    }


def scan_map(
    map_func: MapCallable | str = ricker_map,
    size: int = 32,
    noise_levels: list[float] | None = None,
    tau_range: tuple[float, float] = (-0.05, 0.05),
    n_points: int = 15,
    r: float = 2.3,
    eps: float = 0.1,
    neighborhood: str = "nearest",
    sweeps: int = 1000,
    burnin: int = 200,
    sample_interval: int = 2,
    q_cycle: int = 2,
    order_param_func: OrderParameterCallable | None = None,
    lambda_c: float | None = None,
    seed: int | None = None,
) -> list[dict[str, Any]]:
    """Scan a range of noise levels or reduced noise parameters for a coupled map."""
    func, name = get_map_function(map_func)

    if lambda_c is None:
        key = name.lower()
        if key in DEFAULT_MAP_PARAMS:
            lambda_c = float(DEFAULT_MAP_PARAMS[key]["lambda_c"])
        else:
            lambda_c = 0.14131

    if noise_levels is None:
        tau_vals = np.linspace(tau_range[0], tau_range[1], n_points)
        noise_levels = [float(lambda_c / (1.0 - t)) for t in tau_vals]

    results: list[dict[str, Any]] = []
    base_seed = seed if seed is not None else 42
    for idx, lam in enumerate(noise_levels):
        pt = simulate_map_point(
            map_func=func,
            size=size,
            noise_lambda=lam,
            r=r,
            eps=eps,
            neighborhood=neighborhood,
            sweeps=sweeps,
            burnin=burnin,
            sample_interval=sample_interval,
            q_cycle=q_cycle,
            order_param_func=order_param_func,
            lambda_c=lambda_c,
            seed=base_seed + idx * 1000,
        )
        pt["map_name"] = name
        results.append(pt)

    return results
