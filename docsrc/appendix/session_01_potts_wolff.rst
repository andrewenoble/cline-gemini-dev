Session 1: 2D Potts Model & Wolff Algorithm
=============================================

This case study reviews the initial development session constructing a 2D Potts model
simulation with the Wolff cluster algorithm, automated tests, and Sphinx documentation.

.. grid:: 1 1 2 2
   :gutter: 2

   .. grid-item-card:: 📋 Session Metadata
      :class-card: sd-border-primary

      * **Model**: Gemini Flash (agentic mode)
      * **Domain**: Statistical Mechanics & Computational Physics
      * **Core Deliverables**: ``potts.py``, pytest suite, Sphinx docs

   .. grid-item-card:: 🎯 Key Focus
      :class-card: sd-border-info

      * Translating statistical physics Hamiltonians into minimal Python algorithms
      * In-place cluster tracking without extra memory allocations
      * Autonomous closed-loop tool execution and unit test verification

Overview for Physics Faculty
----------------------------

Working with an agentic AI coding environment is fundamentally different from using a chat assistant:

.. dropdown:: 💡 Why Agentic Coding Differs from Conversational AI
   :open:

   * **Autonomous Tool Execution**: The agent does not merely suggest Python code. It directly reads project files, installs dependencies into a virtual environment, writes source files, runs test suites, and fixes linter or compiler warnings.
   * **Closed-Loop Verification**: Physics correctness can be enforced by defining physical limits (e.g. :math:`\beta \to 0` and :math:`\beta \to \infty`) as unit tests that the agent runs and verifies against.
   * **Minimal Human Steering**: Concise prompts such as ``"continue"`` allow the agent to progress through multi-step plans without micro-management.


Turn-by-Turn Breakdown
----------------------

.. card:: Turn 1: Initial Discovery & Environment Survey
   :class-card: sd-mb-3

   **User Prompt**:

   .. code-block:: text

      add the simplest possible wolff algorithm simulation of the potts model.
      add a simple pytest file under tests/.
      add simple sphinx docs on how to run the simulation under docsrc/

   **Agent Actions**:

   1. Examined project files (``pyproject.toml``, ``.clinerules``, ``src/``).
   2. Checked for installed tools via ``uv run`` (``pytest``, ``ruff``, ``sphinx-build``).
   3. Identified that the virtual environment lacked dev dependencies and mapped out an implementation plan.

   .. tip::
      **Takeaway**: Rather than immediately outputting code that might fail to import or run, an agent first inspects the repository, dependencies, and environment constraints.

.. card:: Turn 2: Dependency Setup & Physics Implementation
   :class-card: sd-mb-3

   **User Prompt**:

   .. code-block:: text

      continue

   **Agent Actions**:

   1. **Dependency Management**: Installed required dev tools via ``uv add --dev pytest sphinx ruff`` in accordance with repository rules.
   2. **Physics Formulation**: Designed a pure-Python 2D Potts model implementation with zero external runtime dependencies.
      - Lattice: :math:`L \times L` 2D list with periodic boundary conditions.
      - Wolff Cluster Update: Selected seed site :math:`(x_0, y_0)` with spin :math:`s`, chose new state :math:`s_{\text{new}} \ne s`, and added matching neighbors with bond probability :math:`p_{\text{add}} = 1 - e^{-\beta J}`.
      - Memory Optimization: In-place spin flipping during DFS cluster growth eliminated the need for a separate `visited` tracking set.
   3. **CLI Integration**: Built a command-line interface in ``src/cline_gemini_dev/__init__.py`` and verified it with ``uv run cline-gemini-dev --size 8 --steps 50``.
   4. **Test Suite Formulation**: Drafted ``tests/test_potts.py`` covering boundary conditions.

   .. tip::
      **Takeaway**: Minimal prompting ("continue") allows the autonomous agent to execute multiple coordinated steps while checking in at meaningful boundaries.

.. card:: Turn 3: Verification, Documentation & Autonomous Self-Correction
   :class-card: sd-mb-3

   **User Prompt**:

   .. code-block:: text

      continue. i setup paid tier billing on https://ai.dev/rate-limit

   **Agent Actions**:

   1. **Test Execution**: Ran ``uv run pytest``; all 9 tests passed in 0.01s.
   2. **Sphinx Setup**: Initialized ``docsrc/conf.py``, ``docsrc/index.rst``, and ``docsrc/Makefile``.
   3. **Docs Build**: Ran ``uv run sphinx-build -W -b html docsrc docsrc/_build/html``. The ``-W`` flag enforces zero warnings.
   4. **Code Quality & Self-Correction**:
      - Ran ``uv run ruff format`` and ``uv run ruff check``.
      - Ruff detected a nested ``if`` condition in the Wolff neighbor loop (SIM102) and an unsorted import block.
      - The agent edited the code to combine the conditional statements and re-ran ``ruff check --fix``.
   5. **Project Hygiene**: Added a clean ``.gitignore`` to exclude virtual environments and build directories, and documented usage in ``README.md``.

   .. tip::
      **Takeaway**: The agent doesn't require human debugging for syntax or style. Its action-observation loop lets it detect lint and typing issues and refactor code independently.

Summary of Verification Against Physics
---------------------------------------

The automated test suite (``tests/test_potts.py``) validates physical consistency:

.. grid:: 1 1 3 3
   :gutter: 3

   .. grid-item-card:: 🌡️ Infinite Temperature
      :class-card: sd-border-warning

      :math:`\beta = 0 \implies p_{\text{add}} = 0`.
      Clusters cannot propagate beyond the seed site; cluster size is identically 1.

   .. grid-item-card:: ❄️ Zero Temperature
      :class-card: sd-border-info

      :math:`\beta \to \infty \implies p_{\text{add}} = 1.0`.
      For a uniform lattice, all :math:`L^2` spins flip simultaneously into the new state.

   .. grid-item-card:: ⚖️ Critical Coupling
      :class-card: sd-border-success

      Exact 2D square lattice Kramers-Wannier duality:
      :math:`e^{\beta_c J} = 1 + \sqrt{q}`.
      Matches exact values: :math:`\beta_c(q=2) \approx 0.8814`, :math:`\beta_c(q=3) \approx 1.0051`.

