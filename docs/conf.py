# Copyright (c) 2023 - 2026 Chair for Design Automation, TUM
# Copyright (c) 2025 - 2026 Munich Quantum Software Company GmbH
# All rights reserved.
#
# SPDX-License-Identifier: MIT
#
# Licensed under the MIT License

"""Sphinx configuration file."""

from __future__ import annotations

import shutil
import subprocess
import sys
from importlib import metadata
from pathlib import Path
from typing import TYPE_CHECKING

import pybtex.plugin
from pybtex.style.formatting.unsrt import Style as UnsrtStyle
from pybtex.style.template import field, href

if TYPE_CHECKING:
    from pybtex.database import Entry
    from pybtex.richtext import HRef
    from sphinx.application import Sphinx


try:
    version = metadata.version("mqt.core")
except ModuleNotFoundError:
    msg = "mqt.core must be installed to build the documentation"
    raise ModuleNotFoundError(msg) from None

# Filter git details from version
release = version.split("+")[0]

project = "MQT Core"
author = "Chair for Design Automation, TUM & Munich Quantum Software Company GmbH"
language = "en"
project_copyright = "2023 - 2026 Chair for Design Automation, TUM & 2025 - 2026 Munich Quantum Software Company GmbH"

master_doc = "index"

templates_path = ["_templates"]

extensions = [
    "autoapi.extension",
    "breathe",
    "myst_nb",
    "sphinx_copybutton",
    "sphinx_design",
    "sphinx_llm.txt",
    "sphinx.ext.autodoc",
    "sphinx.ext.intersphinx",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
    "sphinxcontrib.bibtex",
    "sphinxext.opengraph",
]

# Both builders execute notebooks that write to the same source directory.
llms_txt_build_parallel = False

source_suffix = [".rst", ".md"]

exclude_patterns = [
    "_build",
    ".ipynb_checkpoints",
    "**/.ipynb_checkpoints",
    "**.jupyter_cache",
    "**jupyter_execute",
    "Thumbs.db",
    ".DS_Store",
    ".env",
    ".venv",
]

pygments_style = "colorful"

intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
    "numpy": ("https://numpy.org/doc/stable/", None),
    "qiskit": ("https://quantum.cloud.ibm.com/docs/api/qiskit", None),
    "pennylane": ("https://docs.pennylane.ai/en/stable/", None),
    "mqt": ("https://mqt.readthedocs.io/stable", None),
    "ddsim": ("https://mqt.readthedocs.io/projects/ddsim/stable", None),
    "qmap": ("https://mqt.readthedocs.io/projects/qmap/stable", None),
    "qcec": ("https://mqt.readthedocs.io/projects/qcec/stable", None),
    "syrec": ("https://mqt.readthedocs.io/projects/syrec/stable", None),
}

myst_enable_extensions = [
    "amsmath",
    "colon_fence",
    "substitution",
    "deflist",
    "dollarmath",
]
myst_substitutions = {
    "version": version,
}
myst_heading_anchors = 3

# -- Options for {MyST}NB ----------------------------------------------------

nb_execution_mode = "cache"
nb_execution_raise_on_error = True


class CDAStyle(UnsrtStyle):
    """Custom style for including PDF links."""

    def format_url(self, _e: Entry) -> HRef:  # ruff:ignore[no-self-use]
        """Format URL field as a link to the PDF.

        Returns:
            The formatted URL field.
        """
        url = field("url", raw=True)
        return href()[url, "[PDF]"]


pybtex.plugin.register_plugin("pybtex.style.formatting", "cda_style", CDAStyle)

bibtex_bibfiles = ["lit_header.bib", "refs.bib"]
bibtex_default_style = "cda_style"

copybutton_prompt_text = r"(?:\(\.?venv\) )?(?:\[.*\] )?\$ "
copybutton_prompt_is_regexp = True
copybutton_line_continuation_character = "\\"

modindex_common_prefix = ["mqt.core."]

autoapi_dirs = ["../python/mqt"]
autoapi_python_use_implicit_namespaces = True
autoapi_root = "api"
autoapi_add_toctree_entry = False
autoapi_options = [
    "members",
    "imported-members",
    "show-inheritance",
    "special-members",
    "undoc-members",
]
autoapi_keep_files = True
add_module_names = False
toc_object_entries_show_parents = "hide"
python_use_unqualified_type_names = True
napoleon_google_docstring = True
napoleon_numpy_docstring = False

# AutoAPI renders these typing expressions as Python cross-references although
# they are not documented objects.
nitpick_ignore_regex = [
    ("py:class", r"Ellipsis"),
    ("py:class", r"ParametersType"),
    ("py:class", r"pennylane\.tape\.QuantumScriptOrBatch"),
    ("py:class", r"pennylane\.transforms\.core\.CompilePipeline"),
    ("py:class", r"pennylane\.typing\.(Result|ResultBatch)"),
]

breathe_projects = {"mqt.core": "_build/doxygen/xml"}
breathe_default_project = "mqt.core"

# -- Options for HTML output -------------------------------------------------

html_theme = "furo"
html_static_path = ["_static"]
html_css_files = [
    "custom.css",
    "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/fontawesome.min.css",
    "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/solid.min.css",
    "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/brands.min.css",
]
html_theme_options = {
    "light_logo": "mqt_dark.png",
    "dark_logo": "mqt_light.png",
    "source_repository": "https://github.com/munich-quantum-toolkit/legacy-core/",
    "source_branch": "main",
    "source_directory": "docs/",
    "navigation_with_keys": True,
    "footer_icons": [
        {
            "name": "GitHub",
            "url": "https://github.com/munich-quantum-toolkit/legacy-core/",
            "html": "",
            "class": "fa-brands fa-solid fa-github fa-2x",
        },
        {
            "name": "PyPI",
            "url": "https://pypi.org/project/mqt-core/",
            "html": "",
            "class": "fa-brands fa-solid fa-python fa-2x",
        },
    ],
}


def build_cpp_api(app: Sphinx) -> None:
    """Generate the Doxygen XML and Breathe pages.

    Raises:
        FileNotFoundError: If Doxygen is missing from PATH.
    """
    if app.tags.has("sphinx_llm_markdown"):
        return

    doxygen = shutil.which("doxygen")
    if doxygen is None:
        msg = "Doxygen is required to build the C++ API reference"
        raise FileNotFoundError(msg)

    source = Path(app.srcdir)
    xml = breathe_projects[breathe_default_project]
    (source / xml).parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([doxygen, "Doxyfile"], cwd=source, check=True)  # ruff: ignore[subprocess-without-shell-equals-true]
    subprocess.run(  # ruff: ignore[subprocess-without-shell-equals-true]
        [sys.executable, "-m", "breathe.apidoc", "-o", "api/cpp", "-m", "-f", "-g", "namespace", xml],
        cwd=source,
        check=True,
    )


def setup(app: Sphinx) -> None:
    """Generate the C++ API alongside the Sphinx site."""
    app.connect("builder-inited", build_cpp_api)
