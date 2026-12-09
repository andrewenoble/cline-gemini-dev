"""Sphinx configuration for cline-gemini-dev."""

from __future__ import annotations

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
    "sphinx_design",
]

templates_path = ["_templates"]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

html_theme = "pydata_sphinx_theme"
html_static_path = ["_static"]

html_theme_options = {
    "github_url": "https://github.com/andrewenoble/cline-gemini-dev",
    "use_edit_page_button": False,
    "show_toc_level": 2,
    "navigation_with_keys": False,
    "icon_links": [
        {
            "name": "GitHub Source Repository",
            "url": "https://github.com/andrewenoble/cline-gemini-dev",
            "icon": "fa-brands fa-github",
            "type": "fontawesome",
        },
    ],
    "header_links_before_dropdown": 4,
}

html_context = {
    "github_user": "andrewenoble",
    "github_repo": "cline-gemini-dev",
    "github_version": "main",
    "doc_path": "docsrc",
}
