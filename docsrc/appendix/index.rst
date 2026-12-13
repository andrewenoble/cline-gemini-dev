Appendix: Agentic Coding Case Studies
======================================

This appendix documents turn-by-turn development sessions between domain researchers and an AI coding agent
(Cline with Gemini Flash). Its goal is to provide practical, repeatable training examples for researchers
and computational scientists who are new to agentic development workflows.

.. note::

   **Target Audience**: Computational physicists and research software developers seeking to understand
   how autonomous agents handle tool execution, environment isolation, self-correction, and physics validation.

Core Principles of Agentic Development
--------------------------------------

.. grid:: 1 2 3 3
   :gutter: 3

   .. grid-item-card:: 🛠️ Direct Tool Execution
      :class-card: sd-border-primary

      Unlike conversational LLMs that produce unverified markdown, an agent operates inside the repository:
      running terminal commands, managing isolated ``uv`` virtual environments, and executing test suites.

   .. grid-item-card:: 🔁 Action-Observation Loop
      :class-card: sd-border-info

      The agent works iteratively: formulate a plan $\rightarrow$ edit files $\rightarrow$ observe compiler,
      linter, and test outputs $\rightarrow$ self-correct syntax, type, or runtime errors automatically.

   .. grid-item-card:: ⚛️ Grounded in Physics
      :class-card: sd-border-success

      Physical principles (e.g. infinite/zero temperature limits, exact duality relations, energy conservation)
      are translated directly into executable unit tests that ground the model's outputs in scientific ground truth.

Available Case Studies
----------------------

.. grid:: 1 2 2 2
   :gutter: 3

   .. grid-item-card:: Session 1: Potts Model & Wolff Algorithm
      :link: session_01_potts_wolff
      :link-type: doc

      Initial bootstrap of the pure-Python 2D Potts model simulation using the Wolff cluster algorithm,
      CLI runner, initial unit tests, and baseline Sphinx documentation.

   .. grid-item-card:: Session 2: CI/CD, Static Typing (`ty`), & PyData Theme
      :link: session_02_ci_cd_pydata
      :link-type: doc

      Migration from ``mypy`` to Astral's ``ty`` type checker, 100% pytest test coverage, automated GitHub
      Pages deployment via ``gh`` API, and adoption of the wide scientific PyData Sphinx Theme.

   .. grid-item-card:: Session 3: Scaling Collapse & Map Universality
      :link: session_03_scaling_collapse
      :link-type: doc

      Reproduction of Fig 2 from Noble et al. (2015), C++ port to high-performance Python, 3 CLI tools,
      generalization to :math:`q \ge 2` Potts models, first-class map functions, and custom order parameters.

.. toctree::
   :maxdepth: 2
   :hidden:

   session_01_potts_wolff
   session_02_ci_cd_pydata
   session_03_scaling_collapse

Extending This Appendix
-----------------------

.. tip::

   Whenever a development milestone is reached, a new session document (e.g., ``session_03_<topic>.rst``)
   can be added to this appendix to preserve the pedagogical record.

To add a new session case study:

1. **Create File**: Add ``docsrc/appendix/session_XX_<topic>.rst``.
2. **Document Turns**: Record user prompts, tool calls, and key agent self-corrections.
3. **Include Takeaways**: Explain the pedagogical takeaways for academic colleagues.
4. **Register in Index**: Add the filename to the ``toctree`` above.

