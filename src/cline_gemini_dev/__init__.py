"""Potts model simulation using the Wolff cluster algorithm."""

from __future__ import annotations

import argparse
import sys

from cline_gemini_dev.potts import (
    PottsModel,
    create_lattice,
    critical_beta,
    energy,
    magnetization,
    run_simulation,
    wolff_step,
)

__all__ = [
    "PottsModel",
    "create_lattice",
    "critical_beta",
    "energy",
    "magnetization",
    "run_simulation",
    "wolff_step",
]


def main(argv: list[str] | None = None) -> None:
    """Run a Potts model simulation from command-line arguments."""
    parser = argparse.ArgumentParser(
        description="2D Potts model simulation using the Wolff cluster algorithm."
    )
    parser.add_argument(
        "--size",
        type=int,
        default=16,
        help="Lattice linear size L (default: 16)",
    )
    parser.add_argument(
        "-q",
        type=int,
        default=3,
        help="Number of Potts states q (default: 3)",
    )
    parser.add_argument(
        "--beta",
        type=float,
        default=None,
        help="Inverse temperature beta (default: critical beta)",
    )
    parser.add_argument(
        "--steps",
        type=int,
        default=100,
        help="Number of Wolff cluster steps (default: 100)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Random seed for reproducibility",
    )

    args = parser.parse_args(argv if argv is not None else sys.argv[1:])

    beta = args.beta if args.beta is not None else critical_beta(args.q)
    print("=== 2D Potts Model (Wolff Algorithm) ===")
    print(f"Lattice size: {args.size}x{args.size}")
    print(f"States (q):   {args.q}")
    print(f"Beta:         {beta:.4f} (beta_c = {critical_beta(args.q):.4f})")
    print(f"Steps:        {args.steps}")
    print("-----------------------------------------")

    results = run_simulation(
        size=args.size,
        q=args.q,
        beta=beta,
        steps=args.steps,
        seed=args.seed,
    )

    print(f"Final Magnetization: {results['final_magnetization']:.4f}")
    print(f"Final Energy:        {results['final_energy']:.1f}")
    print(f"Mean Cluster Size:   {results['mean_cluster_size']:.1f} spins")
