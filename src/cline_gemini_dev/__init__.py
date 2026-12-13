"""2D Potts model and coupled map simulations with finite-size scaling collapse."""

from __future__ import annotations

from cline_gemini_dev.cli import (
    main,
    map_stats_cli,
    plot_scaling_cli,
    potts_stats_cli,
)
from cline_gemini_dev.maps import (
    CoupledMapLattice,
    OrderParameterCallable,
    diffuse_2d,
    fourier_cycle_order_parameter,
    get_map_function,
    logistic_map,
    ricker_map,
    scan_map,
    simulate_map_point,
)
from cline_gemini_dev.potts import (
    PottsModel,
    create_lattice,
    critical_beta,
    energy,
    magnetization,
    potts_critical_exponents,
    run_simulation,
    scan_potts,
    simulate_potts_point,
    wolff_step,
)
from cline_gemini_dev.scaling import (
    generate_benchmark_fig2_data,
    load_dataset,
    plot_fig2,
    save_dataset,
    scale_point,
)

__all__ = [
    "CoupledMapLattice",
    "OrderParameterCallable",
    "PottsModel",
    "create_lattice",
    "critical_beta",
    "diffuse_2d",
    "energy",
    "fourier_cycle_order_parameter",
    "generate_benchmark_fig2_data",
    "get_map_function",
    "load_dataset",
    "logistic_map",
    "magnetization",
    "main",
    "map_stats_cli",
    "plot_fig2",
    "plot_scaling_cli",
    "potts_critical_exponents",
    "potts_stats_cli",
    "ricker_map",
    "run_simulation",
    "save_dataset",
    "scale_point",
    "scan_map",
    "scan_potts",
    "simulate_map_point",
    "simulate_potts_point",
    "wolff_step",
]
