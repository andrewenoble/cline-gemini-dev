Appendix: Agentic Coding Case Studies
======================================

This appendix documents turn-by-turn sessions between domain researchers and an AI coding agent
(Cline with Gemini Flash). Its goal is to provide practical training examples for statistical physics
professors and computational scientists who are new to agentic workflows.

What is an Agentic Coding Environment?
---------------------------------------

Unlike standard chatbots that only generate text snippets, an **AI coding agent**:

1. **Has Direct Tools**: It executes terminal commands (`uv`, `pytest`, `git`), reads repository files, edits code, and builds documentation.
2. **Operates in an Action-Observation Loop**:
   - *Plan*: Understands the physics requirement (e.g., Hamiltonian, coupling $J$, cluster percolation).
   - *Act*: Creates code or tests.
   - *Observe*: Runs compilers, linters (`ruff`), type checkers (`mypy`), and test suites (`pytest`).
   - *Self-Correct*: Fixes errors autonomously when a test or build fails before presenting the final result.
3. **Maintains Reproducibility**: Adheres to strict environment isolation (e.g., using `uv` environments).

Session Case Studies
--------------------

.. toctree::
   :maxdepth: 2

   session_01_potts_wolff

Extending This Appendix
-----------------------

When completing a milestone or development session, a new session document (e.g., ``session_02_<topic>.rst``)
can be added here to record:

1. User prompts and steering choices.
2. Agent tool interactions and error recoveries.
3. Physics principles implemented and verified.
4. Key pedagogical takeaways for computational physicists.
