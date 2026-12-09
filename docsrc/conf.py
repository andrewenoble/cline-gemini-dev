"""Sphinx configuration for cline-gemini-dev."""

import os
import sys

sys.path.insert(0, os.path.abspath("../src"))

project = "cline-gemini-dev"
copyright = "2026, cline-gemini-dev contributors"
author = "cline-gemini-dev contributors"
release = "0.1.0"

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
]

templates_path = ["_templates"]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

html_theme = "alabaster"
html_static_path = ["_static"]
