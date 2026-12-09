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
