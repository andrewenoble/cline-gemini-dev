"""Wolff cluster algorithm simulation of the 2D Potts model."""

from __future__ import annotations

import math
import random
from typing import Any


def critical_beta(q: int, J: float = 1.0) -> float:
    """Calculate the exact critical inverse temperature beta_c for the 2D Potts model.

    On a square lattice:
        exp(beta_c * J) = 1 + sqrt(q)
    """
    if q < 2:
        raise ValueError("Number of states q must be at least 2.")
    if J <= 0:
        raise ValueError("Coupling J must be positive.")
    return math.log(1.0 + math.sqrt(q)) / J


def create_lattice(
    size: int,
    q: int = 3,
    cold_start: bool = False,
    rng: random.Random | None = None,
) -> list[list[int]]:
    """Create an L x L square lattice with spin states in {0, ..., q - 1}."""
    if size <= 0:
        raise ValueError("Lattice size must be positive.")
    if q < 2:
        raise ValueError("Number of states q must be at least 2.")

    if cold_start:
        return [[0 for _ in range(size)] for _ in range(size)]

    r = rng if rng is not None else random
    return [[r.randrange(q) for _ in range(size)] for _ in range(size)]


def wolff_step(
    lattice: list[list[int]],
    q: int,
    beta: float,
    J: float = 1.0,
    rng: random.Random | None = None,
) -> int:
    """Perform a single Wolff cluster update on a 2D Potts lattice."""
    if q < 2:
        raise ValueError("Number of states q must be at least 2.")

    L_y = len(lattice)
    if L_y == 0:
        raise ValueError("Lattice must not be empty.")
    L_x = len(lattice[0])
    if L_x == 0:
        raise ValueError("Lattice rows must not be empty.")

    r = rng if rng is not None else random

    # 1. Choose seed site
    x0 = r.randrange(L_x)
    y0 = r.randrange(L_y)
    old_state = lattice[y0][x0]

    # 2. Pick a new state uniformly from {0, ..., q - 1} \ {old_state}
    new_state = (old_state + r.randrange(1, q)) % q

    # Bond addition probability
    if beta * J <= 0.0:
        p_add = 0.0
    else:
        p_add = 1.0 - math.exp(-beta * J)

    # 3. Grow cluster using a stack (depth-first search)
    cluster_size = 0
    stack = [(x0, y0)]
    lattice[y0][x0] = new_state

    while stack:
        x, y = stack.pop()
        cluster_size += 1

        # Periodic nearest neighbors: right, left, down, up
        neighbors = (
            ((x + 1) % L_x, y),
            ((x - 1) % L_x, y),
            (x, (y + 1) % L_y),
            (x, (y - 1) % L_y),
        )

        for nx, ny in neighbors:
            if lattice[ny][nx] == old_state and (
                p_add >= 1.0 or (p_add > 0.0 and r.random() < p_add)
            ):
                lattice[ny][nx] = new_state
                stack.append((nx, ny))

    return cluster_size


def magnetization(lattice: list[list[int]], q: int) -> float:
    """Compute the Potts order parameter (magnetization).

    Defined as:
        M = (q * (max_s N_s / N) - 1) / (q - 1)
    """
    if q < 2:
        raise ValueError("Number of states q must be at least 2.")

    total_sites = len(lattice) * len(lattice[0])
    if total_sites == 0:
        return 0.0

    counts = [0] * q
    for row in lattice:
        for val in row:
            counts[val] += 1

    max_count = max(counts)
    return float((q * (max_count / total_sites) - 1.0) / (q - 1.0))


def energy(lattice: list[list[int]], J: float = 1.0) -> float:
    """Compute the total energy of the lattice with periodic boundary conditions.

    Hamiltonian:
        E = -J * sum_<i,j> delta(sigma_i, sigma_j)
    """
    L_y = len(lattice)
    L_x = len(lattice[0])
    matches = 0

    for y in range(L_y):
        for x in range(L_x):
            spin = lattice[y][x]
            if spin == lattice[y][(x + 1) % L_x]:
                matches += 1
            if spin == lattice[(y + 1) % L_y][x]:
                matches += 1

    return -J * matches


class PottsModel:
    """A 2D Potts model simulation using the Wolff cluster algorithm."""

    def __init__(
        self,
        size: int = 16,
        q: int = 3,
        beta: float = 1.0,
        J: float = 1.0,
        cold_start: bool = False,
        seed: int | None = None,
    ) -> None:
        self.size = size
        self.q = q
        self.beta = beta
        self.J = J
        self.rng = random.Random(seed)
        self.lattice = create_lattice(
            size=size, q=q, cold_start=cold_start, rng=self.rng
        )

    def step(self) -> int:
        """Perform one Wolff cluster update and return the cluster size."""
        return wolff_step(
            lattice=self.lattice,
            q=self.q,
            beta=self.beta,
            J=self.J,
            rng=self.rng,
        )

    def run(self, steps: int) -> list[int]:
        """Run multiple Wolff steps and return a list of cluster sizes."""
        if steps < 0:
            raise ValueError("Number of steps must be non-negative.")
        return [self.step() for _ in range(steps)]

    def magnetization(self) -> float:
        """Calculate current magnetization order parameter."""
        return magnetization(self.lattice, self.q)

    def energy(self) -> float:
        """Calculate current total energy."""
        return energy(self.lattice, self.J)

    def reset(self, cold_start: bool = False) -> None:
        """Reset lattice to an initial state."""
        self.lattice = create_lattice(
            size=self.size, q=self.q, cold_start=cold_start, rng=self.rng
        )

    def __repr__(self) -> str:
        return (
            f"PottsModel(size={self.size}, q={self.q}, "
            f"beta={self.beta:.4f}, J={self.J})"
        )


def run_simulation(
    size: int = 16,
    q: int = 3,
    beta: float = 1.0,
    steps: int = 100,
    J: float = 1.0,
    cold_start: bool = False,
    seed: int | None = None,
) -> dict[str, Any]:
    """Execute a complete Potts model Wolff simulation and return summary metrics."""
    model = PottsModel(
        size=size,
        q=q,
        beta=beta,
        J=J,
        cold_start=cold_start,
        seed=seed,
    )
    cluster_sizes = model.run(steps)
    mean_cluster = sum(cluster_sizes) / len(cluster_sizes) if cluster_sizes else 0.0

    return {
        "size": size,
        "q": q,
        "beta": beta,
        "steps": steps,
        "critical_beta": critical_beta(q, J),
        "final_magnetization": model.magnetization(),
        "final_energy": model.energy(),
        "mean_cluster_size": mean_cluster,
    }


def potts_critical_exponents(q: int) -> dict[str, float]:
    """Return the exact 2D Potts critical exponents (nu, beta, gamma) for q in {2, 3, 4}."""
    if q == 2:
        return {"nu": 1.0, "beta": 0.125, "gamma": 1.75}
    elif q == 3:
        return {"nu": 5.0 / 6.0, "beta": 1.0 / 9.0, "gamma": 13.0 / 9.0}
    elif q == 4:
        return {"nu": 2.0 / 3.0, "beta": 1.0 / 12.0, "gamma": 7.0 / 6.0}
    else:
        # Approximate values for q > 4 (first-order transition regime in 2D)
        return {"nu": 1.0, "beta": 1.0 / (2.0 * q), "gamma": 2.0 - 1.0 / q}


def compute_potts_order_and_structure(
    lattice: list[list[int]], q: int
) -> tuple[float, float, float]:
    """Compute instantaneous Potts order parameter ``|m|`` and structure factor (G(0,0), G(k_min))."""
    import numpy as np

    arr = np.array(lattice, dtype=np.int32)
    N = arr.size

    # Calculate Potts magnetization magnitude |m|
    counts = np.bincount(arr.ravel(), minlength=q)
    p = counts / float(N)
    sum_p2 = float(np.sum(p**2))
    m_val = math.sqrt(max(0.0, (q * sum_p2 - 1.0) / (q - 1.0)))

    # Structure factor via 2D FFT
    g00 = float(N * (m_val**2))
    gk_sum = 0.0

    if q == 2:
        # Ising spin representation s in {-1, +1}
        spin = np.where(arr == 0, 1.0, -1.0)
        ft = np.fft.fft2(spin)
        abs_sq = np.abs(ft) ** 2
        gk = float(0.5 * (abs_sq[1, 0] + abs_sq[0, 1]) / N)
    else:
        for s in range(q):
            mask = (arr == s).astype(float) - (1.0 / q)
            ft = np.fft.fft2(mask)
            abs_sq = np.abs(ft) ** 2
            gk_sum += float(0.5 * (abs_sq[1, 0] + abs_sq[0, 1]))
        gk = float((q / ((q - 1.0) * N)) * gk_sum)

    return m_val, g00, gk


def simulate_potts_point(
    size: int = 32,
    q: int = 2,
    beta: float | None = None,
    tau: float | None = None,
    steps: int = 2000,
    burnin: int = 500,
    sample_interval: int = 5,
    J: float = 1.0,
    cold_start: bool = False,
    seed: int | None = None,
) -> dict[str, Any]:
    """Simulate the 2D Potts model at a single inverse temperature / tau."""
    beta_c = critical_beta(q, J)

    if beta is None:
        if tau is not None:
            # tau = (beta_c - beta) / beta_c => beta = beta_c * (1 - tau)
            beta = beta_c * (1.0 - tau)
        else:
            beta = beta_c

    # Reduced temperature tau_T = (T - Tc) / T = (beta_c - beta) / beta_c
    tau_T = (beta_c - beta) / beta_c if beta_c > 0 else 0.0

    model = PottsModel(
        size=size,
        q=q,
        beta=beta,
        J=J,
        cold_start=cold_start,
        seed=seed,
    )

    # Burn-in
    model.run(burnin)

    m_samples: list[float] = []
    g00_sum = 0.0
    gk_sum = 0.0
    n_samples = 0

    remaining = steps
    while remaining > 0:
        chunk = min(remaining, sample_interval)
        model.run(chunk)
        remaining -= chunk

        m_val, g00, gk = compute_potts_order_and_structure(model.lattice, q)
        m_samples.append(m_val)
        g00_sum += g00
        gk_sum += gk
        n_samples += 1

    import numpy as np

    m_arr = np.array(m_samples)
    m_L = float(np.mean(m_arr))
    m2_mean = float(np.mean(m_arr**2))
    m4_mean = float(np.mean(m_arr**4))

    N = size * size
    chi_L = float(N * (m2_mean - m_L**2))
    binder_u = float(1.0 - m4_mean / (3.0 * (m2_mean**2))) if m2_mean > 0 else 0.0

    mean_g00 = g00_sum / n_samples if n_samples > 0 else 0.0
    mean_gk = gk_sum / n_samples if n_samples > 0 else 0.0

    if mean_gk > 0 and mean_g00 > mean_gk:
        xi_L = float((size / (2.0 * math.pi)) * math.sqrt(mean_g00 / mean_gk - 1.0))
    else:
        xi_L = 0.0

    return {
        "size": size,
        "N": N,
        "q": q,
        "beta": beta,
        "beta_c": beta_c,
        "tau": tau_T,
        "m_L": m_L,
        "chi_L": max(0.0, chi_L),
        "xi_L": xi_L,
        "binder_u": binder_u,
        "n_samples": n_samples,
    }


def scan_potts(
    size: int = 32,
    q: int = 2,
    taus: list[float] | None = None,
    tau_range: tuple[float, float] = (-0.15, 0.15),
    n_points: int = 15,
    steps: int = 2000,
    burnin: int = 500,
    sample_interval: int = 5,
    J: float = 1.0,
    seed: int | None = None,
) -> list[dict[str, Any]]:
    """Scan a range of reduced temperatures for the 2D Potts model."""
    import numpy as np

    if taus is None:
        taus = [float(t) for t in np.linspace(tau_range[0], tau_range[1], n_points)]

    results: list[dict[str, Any]] = []
    base_seed = seed if seed is not None else 42
    for idx, tau_val in enumerate(taus):
        pt = simulate_potts_point(
            size=size,
            q=q,
            tau=tau_val,
            steps=steps,
            burnin=burnin,
            sample_interval=sample_interval,
            J=J,
            seed=base_seed + idx * 1000,
        )
        pt["model_name"] = "Ising" if q == 2 else f"Potts(q={q})"
        results.append(pt)

    return results
