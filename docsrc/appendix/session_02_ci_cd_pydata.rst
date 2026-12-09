Session 2: CI/CD, Static Typing (`ty`), & PyData Theme
=========================================================

This case study documents the modernization of the testing, typing, CI/CD, and documentation
infrastructure to match state-of-the-art standards in the scientific Python ecosystem.

.. grid:: 1 1 2 2
   :gutter: 2

   .. grid-item-card:: 📋 Session Metadata
      :class-card: sd-border-primary

      * **Model**: Gemini Flash (agentic mode)
      * **Topics**: Static Typing (`ty`), CI/CD, GitHub Pages API, PyData Theme
      * **Key Milestone**: 100% test coverage and zero-touch automated deployment

   .. grid-item-card:: 🎯 Key Focus
      :class-card: sd-border-info

      * Transitioning from ``mypy`` to Astral's ``ty`` type checker
      * Achieving 100% test coverage with ``pytest-cov``
      * Deploying Sphinx docs via GitHub Actions and the ``gh`` REST API
      * Styling documentation with ``pydata-sphinx-theme`` and ``sphinx-design``

Overview for Physics Faculty
----------------------------

Computational physics codes frequently suffer from software rot when not tied to continuous integration.
This session illustrates how an agent can set up professional-grade software engineering practices
without requiring the researcher to manually write YAML or configure web dashboards.

Turn-by-Turn Breakdown
----------------------

.. card:: Turn 1: Migrating from `mypy` to `ty`
   :class-card: sd-mb-3

   **User Prompt**:

   .. code-block:: text

      switch from mypy to ty for static typing. when done, be sure to uninstall mypy

   **Agent Actions**:

   1. Added ``ty`` to development dependencies using ``uv add --dev ty``.
   2. Validated type checking across all files with ``uv run ty check``.
   3. Uninstalled ``mypy`` and its transitive dependencies cleanly using ``uv remove --dev mypy``.
   4. Added ``.ty_cache/`` to ``.gitignore`` and updated ``README.md`` instructions.

   .. tip::
      **Takeaway**: The agent cleanly replaces tooling while pruning obsolete dependencies from lockfiles.

.. card:: Turn 2: CI/CD Pipelines & Pytest Coverage Badges
   :class-card: sd-mb-3

   **User Prompt**:

   .. code-block:: text

      please give me a step by step list of instructions to re-deploy sphinx docs to github pages
      with every merge to main. be sure to help me add a badge linked to deployed github pages docs
      at the top of README. also add a badge for python 3.12 requirement and for pytest coverage.

   **Agent Actions**:

   1. Added ``pytest-cov`` to measure code coverage; identified untested edge cases and expanded ``tests/test_potts.py`` to reach **100% test coverage**.
   2. Created ``.github/workflows/ci.yml`` running linting, formatting, ``ty`` type checking, and coverage.
   3. Created ``.github/workflows/deploy-docs.yml`` with GitHub Pages actions.
   4. Added live status badges to ``README.md``.

.. card:: Turn 3: Automating GitHub Pages via `gh` API
   :class-card: sd-mb-3

   **User Prompt**:

   .. code-block:: text

      oh, and feel free to use the github gh api to setup the github pages deployment if you are able.

   **Agent Actions**:

   1. Installed GitHub CLI (``gh``) via Homebrew.
   2. Guided the user through device web authorization (``gh auth login --web``).
   3. Refreshed token scopes to include ``workflow`` permissions.
   4. Created public remote repository ``andrewenoble/cline-gemini-dev`` and pushed ``main``.
   5. Enabled GitHub Pages with workflow deployment directly via REST API:

      .. code-block:: bash

         gh api repos/andrewenoble/cline-gemini-dev/pages -X POST -F "build_type=workflow"

   6. Observed live deployment and verified HTTP response from ``https://andrewenoble.github.io/cline-gemini-dev/``.

.. card:: Turn 4: Scientific Ecosystem Layout (PyData Theme)
   :class-card: sd-mb-3

   **User Prompt**:

   .. code-block:: text

      switch to the pydata sphinx theme - allow for wider format on docs pages - and consistent
      with standard scientific packages in the python ecosystem. also add a clear link for the user
      from sphinx main page or index column back to the source code

   **Agent Actions**:

   1. Installed ``pydata-sphinx-theme`` and ``sphinx-design`` via ``uv add --dev``.
   2. Configured ``docsrc/conf.py`` with header icon links, light/dark switcher, and wide layout.
   3. Added prominent source code callouts linking directly to GitHub repository files.
   4. Refactored the GitHub Actions deployment into separate ``build`` and ``deploy`` jobs to prevent artifact race conditions.
