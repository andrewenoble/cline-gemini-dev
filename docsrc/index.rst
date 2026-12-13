Potts Model Simulation (Wolff Algorithm)
=========================================

.. note::

   **Source Code**: The complete source code, issue tracker, and CI/CD pipelines are available on GitHub at
   `andrewenoble/cline-gemini-dev <https://github.com/andrewenoble/cline-gemini-dev>`_.
   View the core simulation algorithm in `src/cline_gemini_dev/potts.py <https://github.com/andrewenoble/cline-gemini-dev/blob/main/src/cline_gemini_dev/potts.py>`_.


This package provides a simulation of the 2D `Potts model <https://en.wikipedia.org/wiki/Potts_model>`_
on a square lattice with periodic boundary conditions using the **Wolff cluster algorithm**.

The Potts model generalizes the Ising model to :math:`q` discrete spin states:

.. math::

   H = -J \sum_{\langle i, j \rangle} \delta_{\sigma_i, \sigma_j}, \quad \sigma_i \in \{0, 1, \dots, q-1\}

The Wolff algorithm suppresses critical slowing down near phase transitions by flipping entire clusters
of aligned spins at each Monte Carlo step with bond probability :math:`p = 1 - e^{-\beta J}`.

How to Run the Simulation
-------------------------

Command Line Interface (CLI)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Run a simulation directly with default parameters:

.. code-block:: bash

   uv run cline-gemini-dev

Or customize lattice size :math:`L`, number of states :math:`q`, inverse temperature :math:`\beta`, and number of steps:

.. code-block:: bash

   # Run a 32x32 lattice with q=3 for 500 steps
   uv run cline-gemini-dev --size 32 -q 3 --steps 500

   # Run at specific inverse temperature beta with a fixed random seed
   uv run cline-gemini-dev --size 16 -q 3 --beta 1.0051 --steps 200 --seed 42

Output shows the summary statistics including final magnetization, total energy, and average cluster size:

.. code-block:: text

   === 2D Potts Model (Wolff Algorithm) ===
   Lattice size: 16x16
   States (q):   3
   Beta:         1.0051 (beta_c = 1.0051)
   Steps:        200
   -----------------------------------------
   Final Magnetization: 0.8125
   Final Energy:        -392.0
   Mean Cluster Size:   48.3 spins

Python API
~~~~~~~~~~

Quick Run Function
^^^^^^^^^^^^^^^^^^

Use ``run_simulation`` to run a complete simulation and obtain a summary dictionary:

.. code-block:: python

   from cline_gemini_dev import run_simulation

   results = run_simulation(
       size=24,
       q=3,
       beta=1.0051,
       steps=300,
       seed=42,
   )

   print("Final magnetization:", results["final_magnetization"])
   print("Mean cluster size:", results["mean_cluster_size"])

Object-Oriented API
^^^^^^^^^^^^^^^^^^^

Use the ``PottsModel`` class for step-by-step control or custom measurements:

.. code-block:: python

   from cline_gemini_dev import PottsModel, critical_beta

   # Exact critical inverse temperature for q=3
   beta_c = critical_beta(q=3)

   # Initialize a 16x16 lattice at the critical point
   model = PottsModel(size=16, q=3, beta=beta_c, seed=42)

   print("Initial magnetization:", model.magnetization())

   # Run 50 Wolff steps and inspect cluster sizes
   cluster_sizes = model.run(steps=50)
   print("Flipped cluster sizes:", cluster_sizes[:5])
   print("Final energy:", model.energy())
   print("Final magnetization:", model.magnetization())

Theoretical Reference
---------------------

On a 2D square lattice, the exact critical inverse temperature is given by:

.. math::

   e^{\beta_c J} = 1 + \sqrt{q} \implies \beta_c = \frac{\ln(1 + \sqrt{q})}{J}

* For :math:`q = 2` (Ising model): :math:`\beta_c = \ln(1 + \sqrt{2}) \approx 0.8814`
* For :math:`q = 3`: :math:`\beta_c = \ln(1 + \sqrt{3}) \approx 1.0051`
* For :math:`q = 4`: :math:`\beta_c = \ln(3) \approx 1.0986`

At :math:`\beta < \beta_c` (high temperature), the system is disordered and magnetization :math:`M \approx 0`.
At :math:`\beta > \beta_c` (low temperature), ordered domains form and :math:`M \to 1`.

API Reference

Critical Scaling Collapse & Fig 2 Reproduction
----------------------------------------------

This repository reproduces and extends the universal scaling collapse of **Noble, Machta & Hastings (Nature Communications 6:6664, 2015)**:

.. math::

   m_L = b_{\mathrm{model}}^{-1} L^{-\beta/\nu} F_m\left(a_{\mathrm{model}} L^{1/\nu} \tau\right)

   \chi_L = b_{\mathrm{model}}^{-2} L^{\gamma/\nu} F_\chi\left(a_{\mathrm{model}} L^{1/\nu} \tau\right)

   \xi_L = L F_\xi\left(a_{\mathrm{model}} L^{1/\nu} \tau\right)

The three command-line tools generate simulation outputs and publication-grade plots:

1. ``uv run potts-stats -q 2 -L 64 -o potts_stats.json``
2. ``uv run map-stats --map ricker -L 16 32 64 -o map_stats.json``
3. ``uv run plot-scaling --map-data map_stats.json --potts-data potts_stats.json -o fig2_scaling_collapse.png``

.. figure:: _static/fig2_scaling_collapse.png
   :align: center
   :alt: Figure 2 Scaling Collapse (Noble et al., 2015)
   :width: 90%

   **Figure 2 Scaling Collapse**: 6-panel reproduction of Noble et al. (Nature Communications 6:6664, 2015).


Coupled Map Lattices & First-Class Functions
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Spatial population dynamics are modeled on 2D square lattices with periodic boundary conditions, multiplicative white noise :math:`\lambda`, and dispersal fraction :math:`\epsilon`:

.. math::

   X_{j, t+1} = (1 - \epsilon) X_{j, t} f(X_{j, t}) (1 + \lambda \xi_{j, t}) + \frac{\epsilon}{z} \sum_{k \in \mathcal{N}_j} X_{k, t} f(X_{k, t}) (1 + \lambda \xi_{k, t})

Any Python callable ``f(x, r)`` can be provided as a first-class function. Built-in models include:

* **Ricker Map**: :math:`f(x) = e^{r(1 - x)}` (:math:`r=2.3, \epsilon=0.1, \lambda_c=0.14131`)
* **Logistic Map**: :math:`f(x) = r(1 - x)` (:math:`r=3.3, \epsilon=0.1, \lambda_c=0.05074`)

Order Parameters for :math:`q`-Cycles
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

For 2-cycles (:math:`q=2`), the canonical local amplitude is:

.. math::

   m_{j, t} = \frac{1}{2} (-1)^{t+1} (X_{j, t+1} - X_{j, t})

For generalized :math:`q`-cycles (:math:`q \ge 2`), the default order parameter uses discrete Fourier phase weighting across the :math:`q` states:

.. math::

   \Phi_j = \frac{1}{q} \sum_{k=0}^{q-1} e^{i 2\pi k / q} X_{k, j}

Users may also supply their own custom order parameter callable via ``order_param_func`` to ``simulate_map_point`` and ``scan_map``.

API Reference
-------------

Potts Model
~~~~~~~~~~~
.. automodule:: cline_gemini_dev.potts
   :members:
   :undoc-members:
   :show-inheritance:

Coupled Map Lattice
~~~~~~~~~~~~~~~~~~~
.. automodule:: cline_gemini_dev.maps
   :members:
   :undoc-members:
   :show-inheritance:

Scaling Collapse & Plotting
~~~~~~~~~~~~~~~~~~~~~~~~~~~
.. automodule:: cline_gemini_dev.scaling
   :members:
   :undoc-members:
   :show-inheritance:

Command-Line Interface
~~~~~~~~~~~~~~~~~~~~~~
.. automodule:: cline_gemini_dev.cli
   :members:
   :undoc-members:
   :show-inheritance:


.. toctree::
   :maxdepth: 2
   :caption: Appendix & Training:

   appendix/index

