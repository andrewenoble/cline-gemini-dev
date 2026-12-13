# 2D Potts Model & Coupled Map Lattice: Critical Scaling Collapse

[![Docs](https://img.shields.io/badge/docs-GitHub_Pages-blue.svg)](https://andrewenoble.github.io/cline-gemini-dev/)
[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![Coverage](https://img.shields.io/badge/coverage-100%25-brightgreen.svg)](#running-tests)
[![CI](https://github.com/andrewenoble/cline-gemini-dev/actions/workflows/ci.yml/badge.svg)](https://github.com/andrewenoble/cline-gemini-dev/actions/workflows/ci.yml)

A lightweight, scientific Python implementation reproducing and extending the critical scaling collapse results of **Noble, Machta & Hastings (Nature Communications 6:6664, 2015)**.

## Features

- **2D Potts & Ising Wolff Simulation**: Simulates the 2D $q$-state Potts model with Wolff cluster flips, measuring magnetization $m_L$, susceptibility $\chi_L$, and second-moment fluctuation correlation length $\xi_L$. Generalizes to any $q \ge 2$.
- **Noisy Coupled Map Lattice (CML)**: High-performance 2D spatial population dynamics with multiplicative uncorrelated environmental noise and spatial dispersal (nearest-neighbor and Moore kernels).
- **First-Class Map Functions**: Accepts built-in maps (Ricker, Logistic) or any user-defined Python callable $f(x, r)$ as a first-class function.
- **Cycle Periodicity & Custom Order Parameters**: Supports canonical 2-cycles ($q=2$), generalized $q$-cycles ($q \ge 2$) via discrete Fourier phase weighting, and user-defined "bring-your-own" order parameter callables.
- **Scaling Collapse & Fig 2 Reproduction**: Automates finite-size scaling collapse across system sizes ($N = L^2$) and universal cross-model collapse onto the 2D Ising universality class, generating 6-panel publication-grade plots.

## The Three Core Commands

### 1. Generate Potts / Ising Model Statistics (`potts-stats`)
Simulate the 2D Potts/Ising model across reduced temperatures $\tau$:
```bash
# Ising model (q=2) on 64x64 lattice
uv run potts-stats -q 2 -L 64 --steps 2000 -o potts_stats.json

# Potts model with q=3 or q=4
uv run potts-stats -q 3 -L 64 --steps 2000 -o potts_q3_stats.json
```

### 2. Generate Coupled Map Statistics (`map-stats`)
Simulate spatial population models across noise levels $\lambda$ and reduced noise parameter $\tau_\lambda$:
```bash
# Ricker model across multiple landscape sizes L = 16, 32, 64 (N = 256, 1024, 4096)
uv run map-stats --map ricker -L 16 32 64 --steps 1000 -o map_stats.json

# Logistic map with Moore dispersal
uv run map-stats --map logistic --neighborhood moore -L 64 -o map_logistic.json

# Generalized 3-cycle map simulation
uv run map-stats --map ricker --q-cycle 3 -L 32 -o map_q3.json
```

### 3. Generate Scaling Collapse Plot (`plot-scaling`)
Gather simulation outputs and generate the 6-panel Figure 2 scaling collapse plot:
```bash
# Plot from saved simulation outputs
uv run plot-scaling --map-data map_stats.json --potts-data potts_stats.json -o fig2_scaling_collapse.png

# Generate publication-grade benchmark plot directly
uv run plot-scaling --demo -o fig2_benchmark.png
```

## Python API

### First-Class Maps & Custom Order Parameters

```python
import numpy as np
from cline_gemini_dev import (
    CoupledMapLattice,
    scan_map,
    scan_potts,
    plot_fig2,
    ricker_map,
)


# 1. Custom first-class map function
def my_custom_map(x: np.ndarray, r: float) -> np.ndarray:
    return np.exp(r * (1.0 - x))


# 2. Custom bring-your-own order parameter
def my_order_param(history: list[np.ndarray]) -> np.ndarray:
    stacked = np.stack(history, axis=0)
    return 0.5 * (np.max(stacked, axis=0) - np.min(stacked, axis=0))


# 3. Scan coupled map lattice
map_results = scan_map(
    map_func=my_custom_map,
    size=16,
    q_cycle=2,
    order_param_func=my_order_param,
    n_points=5,
    sweeps=100,
)

# 4. Scan Potts model
potts_results = scan_potts(size=16, q=2, n_points=5, steps=100)
```

## Running Tests

Run the test suite with pytest:

```bash
uv run pytest
```

## Type Checking and Linting

Check static types with `ty`:

```bash
uv run ty check
```

Lint and format code with `ruff`:

```bash
uv run ruff check
uv run ruff format
```

## Building Sphinx Documentation

Build the HTML documentation in `docsrc/`:

```bash
uv run sphinx-build -b html docsrc docsrc/_build/html
```



