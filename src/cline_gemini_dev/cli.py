"""Command-line interface commands for Potts model, coupled maps, and scaling plots."""

from __future__ import annotations

import argparse
import sys
from typing import Any

from cline_gemini_dev.maps import (
    DEFAULT_MAP_PARAMS,
    get_map_function,
    scan_map,
)
from cline_gemini_dev.potts import (
    critical_beta,
    run_simulation,
    scan_potts,
)
from cline_gemini_dev.scaling import (
    MODEL_SCALE_FACTORS,
    generate_benchmark_fig2_data,
    load_dataset,
    plot_fig2,
    save_dataset,
)


def potts_stats_cli(argv: list[str] | None = None) -> None:
    """Generate Potts / Ising statistics across temperatures for finite-size scaling."""
    parser = argparse.ArgumentParser(
        description="Generate Potts / Ising model scaling statistics (m_L, chi_L, xi_L)."
    )
    parser.add_argument(
        "-q",
        type=int,
        default=2,
        help="Number of Potts states q (default: 2 for Ising)",
    )
    parser.add_argument(
        "-L",
        "--sizes",
        type=int,
        nargs="+",
        default=[64],
        help="Lattice size(s) L (default: 64)",
    )
    parser.add_argument(
        "--tau-min",
        type=float,
        default=-0.15,
        help="Minimum reduced temperature tau (default: -0.15)",
    )
    parser.add_argument(
        "--tau-max",
        type=float,
        default=0.15,
        help="Maximum reduced temperature tau (default: 0.15)",
    )
    parser.add_argument(
        "-n",
        "--n-points",
        type=int,
        default=15,
        help="Number of temperature points (default: 15)",
    )
    parser.add_argument(
        "--steps",
        type=int,
        default=1000,
        help="Monte Carlo steps per temperature (default: 1000)",
    )
    parser.add_argument(
        "--burnin",
        type=int,
        default=200,
        help="Burn-in steps before measurement (default: 200)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for reproducibility",
    )
    parser.add_argument(
        "-o",
        "--out",
        type=str,
        default="potts_stats.json",
        help="Output JSON file path (default: potts_stats.json)",
    )

    args = parser.parse_args(argv if argv is not None else sys.argv[1:])

    all_data: list[dict[str, Any]] = []
    print(f"=== Potts Statistics Simulation (q={args.q}) ===")
    for L in args.sizes:
        print(f"Scanning L={L} across {args.n_points} temperatures...")
        pts = scan_potts(
            size=L,
            q=args.q,
            tau_range=(args.tau_min, args.tau_max),
            n_points=args.n_points,
            steps=args.steps,
            burnin=args.burnin,
            seed=args.seed,
        )
        all_data.extend(pts)

    save_dataset(all_data, args.out)
    print(f"Saved {len(all_data)} statistics points to '{args.out}'.")


def map_stats_cli(argv: list[str] | None = None) -> None:
    """Generate coupled map lattice scaling statistics (m_L, chi_L, xi_L)."""
    parser = argparse.ArgumentParser(
        description="Generate coupled map lattice statistics for finite-size scaling."
    )
    parser.add_argument(
        "--map",
        type=str,
        default="ricker",
        help="Map model name: 'ricker', 'logistic', or 'ricker-moore' (default: ricker)",
    )
    parser.add_argument(
        "-r",
        "--growth-rate",
        type=float,
        default=None,
        help="Map growth rate r (default: model default)",
    )
    parser.add_argument(
        "-e",
        "--dispersal",
        type=float,
        default=None,
        help="Dispersal fraction eps (default: 0.1)",
    )
    parser.add_argument(
        "--neighborhood",
        type=str,
        default=None,
        choices=["nearest", "moore"],
        help="Dispersal kernel: 'nearest' or 'moore' (default: model default)",
    )
    parser.add_argument(
        "-L",
        "--sizes",
        type=int,
        nargs="+",
        default=[16, 32, 64],
        help="Lattice size(s) L (default: 16 32 64)",
    )
    parser.add_argument(
        "--lambda-c",
        type=float,
        default=None,
        help="Critical noise level lambda_c (default: model default)",
    )
    parser.add_argument(
        "--tau-min",
        type=float,
        default=-0.05,
        help="Minimum reduced noise level tau_lambda (default: -0.05)",
    )
    parser.add_argument(
        "--tau-max",
        type=float,
        default=0.05,
        help="Maximum reduced noise level tau_lambda (default: 0.05)",
    )
    parser.add_argument(
        "-n",
        "--n-points",
        type=int,
        default=15,
        help="Number of noise points (default: 15)",
    )
    parser.add_argument(
        "--steps",
        type=int,
        default=1000,
        help="Sweeps per noise level (default: 1000)",
    )
    parser.add_argument(
        "--burnin",
        type=int,
        default=200,
        help="Burn-in sweeps (default: 200)",
    )
    parser.add_argument(
        "--q-cycle",
        type=int,
        default=2,
        help="Cycle period q (default: 2)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for reproducibility",
    )
    parser.add_argument(
        "-o",
        "--out",
        type=str,
        default="map_stats.json",
        help="Output JSON file path (default: map_stats.json)",
    )

    args = parser.parse_args(argv if argv is not None else sys.argv[1:])

    func, name = get_map_function(args.map)
    cfg = DEFAULT_MAP_PARAMS.get(args.map.lower(), {})
    r = args.growth_rate if args.growth_rate is not None else cfg.get("r", 2.3)
    eps = args.dispersal if args.dispersal is not None else cfg.get("eps", 0.1)
    neigh = (
        args.neighborhood
        if args.neighborhood is not None
        else cfg.get("neighborhood", "nearest")
    )
    lam_c = args.lambda_c if args.lambda_c is not None else cfg.get("lambda_c", 0.14131)

    print(f"=== Coupled Map Statistics Simulation ({name}, q={args.q_cycle}) ===")
    print(f"Parameters: r={r}, eps={eps}, lambda_c={lam_c}, dispersal={neigh}")

    all_data: list[dict[str, Any]] = []
    for L in args.sizes:
        print(f"Scanning L={L} across {args.n_points} noise levels...")
        pts = scan_map(
            map_func=func,
            size=L,
            tau_range=(args.tau_min, args.tau_max),
            n_points=args.n_points,
            r=r,
            eps=eps,
            neighborhood=neigh,
            sweeps=args.steps,
            burnin=args.burnin,
            q_cycle=args.q_cycle,
            lambda_c=lam_c,
            seed=args.seed,
        )
        all_data.extend(pts)

    save_dataset(all_data, args.out)
    print(f"Saved {len(all_data)} statistics points to '{args.out}'.")


def plot_scaling_cli(argv: list[str] | None = None) -> None:
    """Gather map and Potts statistics and generate scaling collapse plots (Fig 2)."""
    parser = argparse.ArgumentParser(
        description="Generate Fig 2 scaling collapse plots from simulation outputs."
    )
    parser.add_argument(
        "--map-data",
        type=str,
        default="map_stats.json",
        help="Path to coupled map statistics JSON file (default: map_stats.json)",
    )
    parser.add_argument(
        "--potts-data",
        type=str,
        default="potts_stats.json",
        help="Path to Potts / Ising statistics JSON file (default: potts_stats.json)",
    )
    parser.add_argument(
        "-o",
        "--out",
        type=str,
        default="fig2_scaling_collapse.png",
        help="Output image path (default: fig2_scaling_collapse.png)",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Use built-in benchmark dataset reproducing Fig 2 directly",
    )
    parser.add_argument(
        "--title",
        type=str,
        default="Fig 2: Scaling Collapse (Noble et al., 2015)",
        help="Plot title",
    )
    parser.add_argument(
        "--a-map",
        type=float,
        default=None,
        help="Empirical scale factor a for map (default: 2.60 for Ricker)",
    )
    parser.add_argument(
        "--b-map",
        type=float,
        default=None,
        help="Empirical scale factor b for map (default: 2.028 for Ricker)",
    )

    args = parser.parse_args(argv if argv is not None else sys.argv[1:])

    if args.demo:
        print("Loading built-in Fig 2 benchmark dataset...")
        map_datasets, potts_data = generate_benchmark_fig2_data()
        a_map = args.a_map if args.a_map is not None else 2.60
        b_map = args.b_map if args.b_map is not None else 2.028
    else:
        # Load from JSON files
        try:
            raw_map_data = load_dataset(args.map_data)
        except FileNotFoundError:
            print(
                f"Note: '{args.map_data}' not found. Falling back to built-in benchmark map data."
            )
            bench_maps, _ = generate_benchmark_fig2_data()
            raw_map_data = [pt for pts in bench_maps.values() for pt in pts]

        # Group map data by size
        map_datasets: dict[Any, list[dict[str, Any]]] = {}
        for pt in raw_map_data:
            L = pt.get("size", 16)
            map_datasets.setdefault(L, []).append(pt)

        # Infer map scale factors if not provided
        first_map = raw_map_data[0].get("map_name", "ricker").lower()
        cfg = MODEL_SCALE_FACTORS.get(first_map, {"a": 2.60, "b": 2.028})
        a_map = args.a_map if args.a_map is not None else cfg["a"]
        b_map = args.b_map if args.b_map is not None else cfg["b"]

        try:
            potts_data = load_dataset(args.potts_data)
        except FileNotFoundError:
            print(
                f"Note: '{args.potts_data}' not found. Falling back to built-in benchmark Potts data."
            )
            _, bench_potts = generate_benchmark_fig2_data()
            potts_data = bench_potts

    print(f"Generating scaling collapse plot -> '{args.out}'...")
    plot_fig2(
        map_datasets=map_datasets,
        potts_dataset=potts_data,
        output_path=args.out,
        a_map=a_map,
        b_map=b_map,
        title=args.title,
    )
    print(f"Plot successfully saved to '{args.out}'.")


def main(argv: list[str] | None = None) -> None:
    """Main CLI entry point with subcommand routing and backward compatibility."""
    args_list = argv if argv is not None else sys.argv[1:]

    if len(args_list) > 0:
        cmd = args_list[0]
        if cmd == "potts-stats":
            potts_stats_cli(args_list[1:])
            return
        elif cmd == "map-stats":
            map_stats_cli(args_list[1:])
            return
        elif cmd == "plot-scaling":
            plot_scaling_cli(args_list[1:])
            return

    # Fallback to single Potts Wolff simulation for backward compatibility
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

    args = parser.parse_args(args_list)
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
