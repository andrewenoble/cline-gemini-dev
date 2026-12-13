Critical Synchronization & Ising Universality in Spatial Populations
=====================================================================

.. note::

   **Source Code & Scientific Context**: This repository reproduces and extends the computational results of
   **Noble, Machta & Hastings** (*Nature Communications* 6:6664, 2015:
   `Emergent long-range synchronization of oscillating ecological populations without external forcing described by Ising universality <https://doi.org/10.1038/ncomms7664>`_).
   Full source code, tests, and CI/CD pipelines are available on GitHub at
   `andrewenoble/cline-gemini-dev <https://github.com/andrewenoble/cline-gemini-dev>`_.

Overview & Scientific Scope
---------------------------

Synchrony of oscillating populations across geographic space has profound consequences for extinction risk,
epidemic dynamics, and conservation ecology. The prevailing assumption in theoretical ecology has long been that
synchronization across distances larger than the individual dispersal scale can only occur through spatially correlated
environmental noise (the *Moran effect*).

In contrast, **Noble et al. (2015)** demonstrated that long-range collective synchronization can emerge directly
from local dispersal in the presence of strong, completely uncorrelated environmental noise. Near the onset of
synchrony, the system undergoes a continuous phase transition governed by the **two-dimensional Ising universality class**
of statistical physics.

.. grid:: 1 1 3 3
   :gutter: 2

   .. grid-item-card:: 🌿 Coupled Map Lattices
      :class-card: sd-border-primary

      Simulate 2D landscapes of local populations regulated by non-linear maps (Ricker, Logistic, or user-defined callables) with multiplicative noise and local dispersal.

   .. grid-item-card:: ⚛️ Potts & Ising Simulations
      :class-card: sd-border-info

      Simulate the 2D :math:`q`-state Potts model using the Wolff cluster Monte Carlo algorithm, avoiding critical slowing down near the exact critical temperature :math:`\beta_c`.

   .. grid-item-card:: 📐 Universal Scaling Collapse
      :class-card: sd-border-success

      Perform finite-size scaling collapse across system sizes :math:`N = L^2` and collapse disparate non-equilibrium ecological models directly onto equilibrium Ising curves (Fig 2).

Quickstart: The Three Core Commands
-----------------------------------

The workflow is organized into three dedicated command-line tools that feed into each other:

.. grid:: 1 1 3 3
   :gutter: 2

   .. grid-item-card:: 1. Simulate Potts Model
      :class-card: sd-border-primary

      .. code-block:: bash

         # 2D Ising (q=2) or Potts (q>=2)
         uv run potts-stats -q 2 -L 64 \
           --steps 2000 -o potts_stats.json

   .. grid-item-card:: 2. Simulate Coupled Maps
      :class-card: sd-border-info

      .. code-block:: bash

         # Spatial Ricker or Logistic map
         uv run map-stats --map ricker \
           -L 16 32 64 --steps 1000 -o map_stats.json

   .. grid-item-card:: 3. Generate Scaling Collapse
      :class-card: sd-border-success

      .. code-block:: bash

         # Output 6-panel Figure 2 plot
         uv run plot-scaling \
           --map-data map_stats.json \
           --potts-data potts_stats.json \
           -o fig2_scaling_collapse.png


Figure 2: Scaling Collapse in Ecological Models & Potts Universality
--------------------------------------------------------------------

Near the critical transition, spatial fluctuations exhibit universal power-law scaling relationships.
Finite-size measurements of the order parameter :math:`m_L`, susceptibility :math:`\chi_L`, and second-moment
fluctuation correlation length :math:`\xi_L` collapse onto universal curves governed by the 2D Ising universality class:

.. math::

   m_L = b_{\mathrm{model}}^{-1} L^{-\beta/\nu} F_m\left(a_{\mathrm{model}} L^{1/\nu} \tau\right)

   \chi_L = b_{\mathrm{model}}^{-2} L^{\gamma/\nu} F_\chi\left(a_{\mathrm{model}} L^{1/\nu} \tau\right)

   \xi_L = L F_\xi\left(a_{\mathrm{model}} L^{1/\nu} \tau\right)

where :math:`\tau` is the reduced control parameter:
* In coupled map lattices: reduced noise level :math:`\tau_\lambda = (\lambda - \lambda_c)/\lambda`
* In Potts/Ising models: reduced temperature :math:`\tau_T = (T - T_c)/T = (\beta_c - \beta)/\beta_c`

.. figure:: _static/fig2_scaling_collapse.png
   :align: center
   :alt: Figure 2 Scaling Collapse (Noble et al., 2015)
   :width: 95%

   **Figure 2 Scaling Collapse Reproduction**:
   **(a–c) Finite-size scaling collapse in the spatial Ricker model**: Measurements of :math:`L^{\beta/\nu} m_L`, :math:`L^{-\gamma/\nu} \chi_L`, and :math:`L^{-1} \xi_L` collapse across landscape sizes :math:`N = 256, 1024, 4096` (:math:`L = 16, 32, 64`) with 2D Ising exponents (:math:`\nu = 1, \beta = 1/8, \gamma = 7/4`).
   **(d–f) Ising behaviour of ecological models (:math:`N = 4096`)**: Scaled statistics for the Ricker model collapse onto the 2D Ising model using model-dependent scaling prefactors :math:`a_{\mathrm{model}}` and :math:`b_{\mathrm{model}}` (:math:`a_{\mathrm{Ising}} = b_{\mathrm{Ising}} = 1; a_{\mathrm{Ricker}} = 2.60, b_{\mathrm{Ricker}} = 2.028`).

Coupled Map Lattices & First-Class Functions
--------------------------------------------

Spatial populations are simulated on 2D square lattices with periodic boundary conditions, multiplicative white noise :math:`\lambda`, and dispersal fraction :math:`\epsilon`:

.. math::

   X_{j, t+1} = (1 - \epsilon) X_{j, t} f(X_{j, t}) (1 + \lambda \xi_{j, t}) + \frac{\epsilon}{z} \sum_{k \in \mathcal{N}_j} X_{k, t} f(X_{k, t}) (1 + \lambda \xi_{k, t})

The local per-capita growth function :math:`f(x, r)` is passed as a first-class Python callable. Built-in models include:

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

Users may also bring their own custom order parameter callable via ``order_param_func`` to ``simulate_map_point`` and ``scan_map``.

2D Potts Model & Wolff Algorithm
--------------------------------

The 2D Potts model Hamiltonian generalizes the Ising model to :math:`q` discrete states:

.. math::

   H = -J \sum_{\langle i, j \rangle} \delta_{\sigma_i, \sigma_j}, \quad \sigma_i \in \{0, 1, \dots, q-1\}

The Wolff cluster algorithm flips clusters of aligned spins with bond probability :math:`p = 1 - e^{-\beta J}`, suppressing critical slowing down.

Exact Analytical Benchmarks
~~~~~~~~~~~~~~~~~~~~~~~~~~~

On a 2D square lattice:

.. math::

   e^{\beta_c J} = 1 + \sqrt{q} \implies \beta_c = \frac{\ln(1 + \sqrt{q})}{J}

* :math:`q = 2` (Ising limit): :math:`\beta_c = \ln(1 + \sqrt{2}) \approx 0.8814`, with critical exponents :math:`\nu = 1, \beta = 1/8, \gamma = 7/4`.
* :math:`q = 3`: :math:`\beta_c = \ln(1 + \sqrt{3}) \approx 1.0051`, with :math:`\nu = 5/6, \beta = 1/9, \gamma = 13/9`.
* :math:`q = 4`: :math:`\beta_c = \ln(3) \approx 1.0986`, with :math:`\nu = 2/3, \beta = 1/12, \gamma = 7/6`.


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

