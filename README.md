# 2D Potts Model Wolff Algorithm Simulation

[![Docs](https://img.shields.io/badge/docs-GitHub_Pages-blue.svg)](https://andrewenoble.github.io/cline-gemini-dev/)
[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![Coverage](https://img.shields.io/badge/coverage-100%25-brightgreen.svg)](#running-tests)
[![CI](https://github.com/andrewenoble/cline-gemini-dev/actions/workflows/ci.yml/badge.svg)](https://github.com/andrewenoble/cline-gemini-dev/actions/workflows/ci.yml)

A lightweight, pure-Python implementation of the 2D Potts model simulation using the Wolff cluster Monte Carlo algorithm.

## Features

- **Wolff Cluster Algorithm**: Flips clusters of aligned spins with bond probability $p = 1 - e^{-\beta J}$, avoiding critical slowing down.
- **Pure Python**: Zero external runtime dependencies.
- **Command-line Interface**: Run simulations directly via `uv run cline-gemini-dev`.
- **Measurements**: Calculates magnetization (order parameter), total lattice energy, and cluster sizes.
- **Exact Analytical Benchmarks**: Computes exact critical inverse temperatures $\beta_c = \ln(1 + \sqrt{q}) / J$.

## Quickstart

Run a simulation from the command line:

```bash
uv run cline-gemini-dev --size 16 -q 3 --steps 100
```

Run in Python:

```python
from cline_gemini_dev import run_simulation

results = run_simulation(size=16, q=3, beta=1.0051, steps=200, seed=42)
print("Magnetization:", results["final_magnetization"])
print("Mean cluster size:", results["mean_cluster_size"])
```

## Running Tests

Run the test suite with pytest:

```bash
uv run pytest
```

## Building Sphinx Documentation

Build the HTML documentation in `docsrc/`:

```bash
uv run sphinx-build -b html docsrc docsrc/_build/html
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


