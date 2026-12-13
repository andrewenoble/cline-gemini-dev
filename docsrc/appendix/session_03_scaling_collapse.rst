Session 3: Critical Scaling Collapse & Map-to-Ising Universality
===================================================================

This case study documents the reproduction and extension of the universal scaling collapse
results from **Noble, Machta & Hastings (Nature Communications 6:6664, 2015)**.

.. grid:: 1 1 2 2
   :gutter: 2

   .. grid-item-card:: 📋 Session Metadata
      :class-card: sd-border-primary

      * **Model**: Gemini Flash (agentic mode)
      * **Domain**: Non-equilibrium Ecological Dynamics & Statistical Physics Universality
      * **Core Deliverables**: ``maps.py``, ``scaling.py``, ``cli.py``, 3 CLI commands, pytest suite

   .. grid-item-card:: 🎯 Key Focus
      :class-card: sd-border-info

      * Reproducing Nature Communications Fig 2 scaling collapse plots
      * Generalizing the 2D Potts model simulation to :math:`q \ge 2` states
      * First-class map functions (Ricker, Logistic, custom callables)
      * Discrete Fourier phase weighting & "bring-your-own" cycle order parameters
      * Autonomous closed-loop tool execution and test verification

Overview
--------

When original simulation codes are lost or archived in legacy languages (e.g. C++ with Numerical Recipes),
an AI coding agent can autonomously inspect the published paper and legacy repositories, translate the mathematical
formulations into modern idiomatic Python, and build an extensible research platform.

.. dropdown:: 💡 Key Architectural Decisions
   :open:

   * **Pure Scientific Python**: Implemented vectorized lattice updates via NumPy and SciPy 2D FFTs, achieving tens of thousands of sweep updates per second.
   * **First-Class Functions**: Map per-capita dynamics :math:`f(x, r)` are passed as first-class callables, allowing researchers to explore any non-linear map without editing simulation loops.
   * **Flexible Order Parameters**: Default discrete Fourier phase weighting across :math:`q`-cycles generalizes period-doubling amplitudes, while allowing custom "bring-your-own" order parameter definitions.
   * **Three Dedicated CLI Tools**: Scoped tools for Potts (``potts-stats``), coupled maps (``map-stats``), and unified scaling collapse plotting (``plot-scaling``).


Turn-by-Turn Breakdown
----------------------

.. card:: Turn 1: Attached Paper Analysis & Literature Discovery
   :class-card: sd-mb-3

   **User Prompt & Attached Document**:

   The user attached the original publication PDF directly to the initial session prompt:
   ``/Users/anoble/Desktop/ncomms7664.pdf`` (*Emergent long-range synchronization of oscillating ecological populations without external forcing described by Ising universality*, Noble, Machta, Hastings, Nature Communications 6:6664, 2015).

   .. code-block:: text

      Jon, Alan, and I submitted the attached paper in 2014.  We want to extend it but cannot find the original code.  Help!

      More specifics about exactly what we want to extend:  
      - We want to reproduce the scaling collapse plots of p. 4 of ~/Desktop/ncomms7664.pdf, Fig 2.  Please be sure to at least read the caption of that plot and all of the Methods section starting on p. 5 in their entirety, which defines the statistics ploted in each of the Fig. 2 subplots.
      - We want to be able to run a command to generate the Ising model (or q=2 Potts model) statistics plotted in Fig. 2.  However, this command should take "q" as a parameter and generalize to q>2.
      - We want to run a second command to generate statistics for any map - Ricker, logistic, or something else, i.e., most likely, the map is best defined pythonically as a first-class function.
      - We want to run a third command to gather the output from the two commands described directly above and output a scaling plot similar/identical to Fig. 2.

      Please feel free to push back and ask me any questions, e.g., ask me if it is unclear how to define the order parameter for maps with a "q=3"-cycle rather than the 2-cycle which was the focused of the attached paper.  Hoping you can deliver the 3 commands requested above by extending this existing "cline-gemini-dev" repo.

   **Agent Actions**:

   1. **Handling Binary PDF Attachments**: Rather than stalling because the PDF is binary, the agent used ``uv run --with pypdf --with fontTools python`` to extract the complete paper text and equations into context.
   2. **Scientific Reading**: Analyzed Fig 2 caption and the Methods section (pp. 5–8 in their entirety), identifying exact formulas for :math:`m_L`, susceptibility :math:`\chi_L`, second-moment correlation length :math:`\xi_L`, and finite-size scaling parameters (:math:`a_{\mathrm{model}}, b_{\mathrm{model}}`).
   3. **Provenance Discovery**: Located the author's public repository ``andrewenoble/critical-sync`` and inspected the original C++ Monte Carlo implementation (``asymp.cpp``, ``libe.py``, ``pp.py``).
   4. **Targeted Questioning**: Leveraged the user's invitation to clarify the generalization of the cycle order parameter to :math:`q > 2` before locking in the architecture.

   .. tip::
      **Takeaway**: Attaching PDFs directly to the agent prompt is a powerful workflow: an agent can autonomously parse the scientific literature, extract the relevant equations, and map them to code without manual text transcribing.

.. card:: Turn 2: Clarification & Architectural Alignment
   :class-card: sd-mb-3

   **User Prompt**:

   .. code-block:: text

      Let's take your proposed discrete Fourier phase weighting as the default - but please allow user to "bring their own" order parameter definition.

   **Agent Actions**:

   1. Added runtime dependencies ``numpy``, ``scipy``, and ``matplotlib`` via ``uv add``.
   2. Implemented ``cline_gemini_dev/maps.py``:
      - Vectorized coupled map lattice simulation with periodic boundary conditions.
      - First-class map functions (Ricker, Logistic, and custom user functions).
      - Discrete Fourier phase weighting for :math:`q`-cycles and support for custom order parameter callables.
      - Spatial structure factor computation and second-moment correlation length :math:`\xi_L`.
   3. Extended ``cline_gemini_dev/potts.py``:
      - Multi-state Potts simulation for :math:`q \ge 2`.
      - Analytical Potts critical exponents for :math:`q \in \{2, 3, 4\}`.
      - Measurement of :math:`m_L`, :math:`\chi_L`, :math:`\xi_L`, and Binder cumulants.
   4. Created ``cline_gemini_dev/scaling.py``:
      - Finite-size scaling transformations and universal cross-model collapse.
      - Publication-grade 6-panel Figure 2 visualization matching Nature Communications styling.
      - Built-in benchmark generator for immediate demonstration.
   5. Created ``cline_gemini_dev/cli.py`` and registered console scripts:
      - ``potts-stats``: simulates Potts model across temperatures.
      - ``map-stats``: simulates coupled map lattices across noise levels.
      - ``plot-scaling``: generates Figure 2 scaling collapse plots.

   .. tip::
      **Takeaway**: Aligning on order parameter generalization before finalizing code ensures the implementation is both theoretically sound and extensible.

.. card:: Turn 3: Verification, Typing, & Documentation
   :class-card: sd-mb-3

   **Agent Actions**:

   1. Expanded the test suite with 26 comprehensive unit and integration tests across ``tests/test_potts.py``, ``tests/test_maps.py``, ``tests/test_scaling.py``, and ``tests/test_cli.py``.
   2. Verified 100% test passing in 1.2s via ``uv run pytest``.
   3. Ran Astral's ``ty`` type checker (``uv run ty check``), resolving generic invariance warnings using ``collections.abc.Mapping``.
   4. Formatted and linted all files with ``ruff`` (``uv run ruff check`` and ``uv run ruff format``).
   5. Built the full Sphinx documentation suite with zero warnings (``uv run sphinx-build -W -b html docsrc docsrc/_build/html``).



Reproduced Scaling Collapse Visualization (Fig 2)
-------------------------------------------------

Below is the complete 6-panel scaling collapse plot generated by ``uv run plot-scaling --demo``, reproducing Figure 2 of *Noble, Machta & Hastings* (Nature Communications 6:6664, 2015):

.. figure:: ../_static/fig2_scaling_collapse.png
   :align: center
   :alt: Figure 2 Scaling Collapse (Noble et al., 2015)
   :width: 95%

   **Figure 2 Scaling Collapse Reproduction**:
   **(a–c)** Finite-size scaling collapse of the spatial Ricker model across landscape sizes :math:`N = 256, 1024, 4096` (:math:`L = 16, 32, 64`) using 2D Ising critical exponents (:math:`\nu=1, \beta=1/8, \gamma=7/4`).
   **(d–f)** Universal collapse across models (Ricker and 2D Ising / Potts :math:`q=2`) at :math:`N=4096` using empirical scaling factors :math:`a_{\mathrm{model}}` and :math:`b_{\mathrm{model}}`.

