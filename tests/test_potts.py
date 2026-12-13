"""Tests for the Potts model Wolff cluster algorithm simulation."""

import math
import random

import pytest

from cline_gemini_dev import (
    PottsModel,
    create_lattice,
    critical_beta,
    energy,
    magnetization,
    main,
    run_simulation,
    wolff_step,
)


def test_critical_beta() -> None:
    # Ising limit (q=2): beta_c = ln(1 + sqrt(2))
    assert math.isclose(critical_beta(2), math.log(1.0 + math.sqrt(2)), rel_tol=1e-6)
    # q=4 limit: beta_c = ln(1 + sqrt(4)) = ln(3)
    assert math.isclose(critical_beta(4), math.log(3.0), rel_tol=1e-6)

    with pytest.raises(ValueError, match="Number of states"):
        critical_beta(1)
    with pytest.raises(ValueError, match="Coupling J"):
        critical_beta(3, J=0.0)


def test_create_lattice() -> None:
    size, q = 6, 4
    # Cold start: all spins identical (0)
    cold = create_lattice(size=size, q=q, cold_start=True)
    assert len(cold) == size
    assert all(len(row) == size for row in cold)
    assert all(val == 0 for row in cold for val in row)

    # Random start: all spins in range [0, q - 1]
    rng = random.Random(42)
    warm = create_lattice(size=size, q=q, cold_start=False, rng=rng)
    assert len(warm) == size
    assert all(0 <= val < q for row in warm for val in row)

    with pytest.raises(ValueError, match="Lattice size"):
        create_lattice(size=0, q=q)
    with pytest.raises(ValueError, match="Number of states"):
        create_lattice(size=size, q=1)


def test_magnetization() -> None:
    # Completely ordered lattice has M = 1.0
    ordered = [[2, 2], [2, 2]]
    assert math.isclose(magnetization(ordered, q=3), 1.0)

    # Balanced lattice has M = 0.0
    # 4 spins: two 0s and two 1s with q=2 -> max_count / total = 2 / 4 = 0.5
    # M = (2 * 0.5 - 1) / (2 - 1) = 0.0
    balanced = [[0, 1], [1, 0]]
    assert math.isclose(magnetization(balanced, q=2), 0.0)


def test_energy() -> None:
    # On 2x2 with periodic boundary conditions, each site has 2 unique bonds (right, bottom)
    # Total bonds = 2 * 2 * 2 = 8 bonds
    # If all spins match, energy = -8 * J
    ordered = [[1, 1], [1, 1]]
    assert energy(ordered, J=1.0) == -8.0

    # Alternating checkerboard spins on 2x2:
    # [[0, 1],
    #  [1, 0]]


def test_wolff_step_invalid_inputs() -> None:
    with pytest.raises(ValueError, match="Number of states"):
        wolff_step([[0]], q=1, beta=1.0)
    with pytest.raises(ValueError, match="must not be empty"):
        wolff_step([], q=2, beta=1.0)
    with pytest.raises(ValueError, match="must not be empty"):
        wolff_step([[]], q=2, beta=1.0)


def test_magnetization_invalid_inputs() -> None:
    with pytest.raises(ValueError, match="Number of states"):
        magnetization([[0]], q=1)
    assert magnetization([[]], q=2) == 0.0

    # Horizontal: (0,0)-(0,1): 0!=1; (0,1)-(0,0): 1!=0; (1,0)-(1,1): 1!=0; (1,1)-(1,0): 0!=1
    # Vertical: all unequal
    # Total matching bonds = 0 -> energy = 0
    checkerboard = [[0, 1], [1, 0]]
    assert energy(checkerboard, J=1.0) == 0.0


def test_wolff_step_beta_zero() -> None:
    # When beta = 0, p_add = 0, so cluster only flips the seed spin (size == 1)
    lattice = [[0, 0], [0, 0]]
    rng = random.Random(123)
    c_size = wolff_step(lattice, q=3, beta=0.0, J=1.0, rng=rng)
    assert c_size == 1

    # Exactly one spin should have changed from 0 to a new state
    non_zeros = [v for row in lattice for v in row if v != 0]
    assert len(non_zeros) == 1


def test_wolff_step_beta_infinite() -> None:
    # When beta -> inf (p_add = 1.0), on a uniform lattice all sites flip together
    size = 4
    lattice = [[1 for _ in range(size)] for _ in range(size)]
    rng = random.Random(99)
    c_size = wolff_step(lattice, q=3, beta=100.0, J=1.0, rng=rng)

    # All size*size sites should have flipped into the cluster
    assert c_size == size * size
    new_spin = lattice[0][0]
    assert new_spin != 1
    assert all(v == new_spin for row in lattice for v in row)


def test_potts_model_class() -> None:
    model = PottsModel(size=6, q=3, beta=1.5, J=1.0, cold_start=True, seed=42)
    assert "PottsModel" in repr(model)
    assert math.isclose(model.magnetization(), 1.0)

    # Perform single step
    size1 = model.step()
    assert 1 <= size1 <= 36

    # Perform multiple steps
    sizes = model.run(10)
    assert len(sizes) == 10
    assert all(1 <= s <= 36 for s in sizes)

    # Reset
    model.reset(cold_start=True)
    assert math.isclose(model.magnetization(), 1.0)

    with pytest.raises(ValueError, match="steps must be non-negative"):
        model.run(-1)


def test_run_simulation() -> None:
    results = run_simulation(size=8, q=3, beta=1.2, steps=20, seed=7)
    assert results["size"] == 8
    assert results["q"] == 3
    assert results["steps"] == 20
    assert 0.0 <= results["final_magnetization"] <= 1.0
    assert results["mean_cluster_size"] >= 1.0
    assert "critical_beta" in results


def test_cli_main(capsys: pytest.CaptureFixture[str]) -> None:
    main(["--size", "4", "--steps", "10", "--seed", "42"])
    captured = capsys.readouterr()
    assert "2D Potts Model" in captured.out
    assert "Final Magnetization" in captured.out


def test_potts_critical_exponents() -> None:
    from cline_gemini_dev import potts_critical_exponents

    exp2 = potts_critical_exponents(2)
    assert exp2["nu"] == 1.0
    assert exp2["beta"] == 0.125
    assert exp2["gamma"] == 1.75

    exp3 = potts_critical_exponents(3)
    assert math.isclose(exp3["nu"], 5.0 / 6.0)
    assert math.isclose(exp3["beta"], 1.0 / 9.0)
    assert math.isclose(exp3["gamma"], 13.0 / 9.0)

    exp4 = potts_critical_exponents(4)
    assert math.isclose(exp4["nu"], 2.0 / 3.0)
    assert math.isclose(exp4["beta"], 1.0 / 12.0)
    assert math.isclose(exp4["gamma"], 7.0 / 6.0)


def test_simulate_potts_point_and_scan() -> None:
    from cline_gemini_dev import scan_potts, simulate_potts_point

    # Test point simulation for q=2
    pt = simulate_potts_point(size=8, q=2, tau=0.0, steps=50, burnin=10, seed=42)
    assert pt["size"] == 8
    assert pt["q"] == 2
    assert "m_L" in pt
    assert "chi_L" in pt
    assert "xi_L" in pt
    assert 0.0 <= pt["m_L"] <= 1.0
    assert pt["chi_L"] >= 0.0
    assert pt["xi_L"] >= 0.0

    # Test scan for q=3
    pts = scan_potts(
        size=8, q=3, tau_range=(-0.1, 0.1), n_points=3, steps=30, burnin=5, seed=1
    )
    assert len(pts) == 3
    assert pts[0]["model_name"] == "Potts(q=3)"
