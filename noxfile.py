#!/usr/bin/env -S uv run --script --quiet
# Copyright (c) 2023 - 2026 Chair for Design Automation, TUM
# Copyright (c) 2025 - 2026 Munich Quantum Software Company GmbH
# All rights reserved.
#
# SPDX-License-Identifier: MIT
#
# Licensed under the MIT License

# /// script
# dependencies = [
#   "nox>=2026.10.20",
#   "mqt-nox~=1.0.2",
# ]
# ///

"""Nox sessions."""

from __future__ import annotations

import re
import shutil
from pathlib import Path

import mqt.nox
import nox
from mqt.nox import utils

nox.needs_version = ">=2026.10.20"
nox.options.default_venv_backend = "uv"

PYTHON_ALL_VERSIONS = ["3.11", "3.12", "3.13", "3.14", "3.15"]


@nox.session(reuse_venv=True, default=True)
def lint(session: nox.Session) -> None:
    """Run the linter."""
    mqt.nox.lint(session)


@nox.session(name="cpp-lint", reuse_venv=True)
def cpp_lint(session: nox.Session) -> None:
    """Reproduce the CI cpp-linter check for changed or all C++ files."""
    all_files = session.posargs == ["--all"]
    if not all_files and (len(session.posargs) > 1 or (session.posargs and session.posargs[0].startswith("-"))):
        session.error("pass --all or at most one diff base")
    diff_base = session.posargs[0] if session.posargs else "origin/main"

    utils.prepare_build_env(session)
    # Keep this group aligned with cpp-linter-action v2.21.0 and its inputs.
    session.install("--group", "cpp-lint")

    clang_tidy = shutil.which("clang-tidy-23") or shutil.which("clang-tidy")
    if clang_tidy is None:
        session.error("clang-tidy 23 is required")
    llvm_bin = Path(clang_tidy).resolve().parent
    version = session.run(llvm_bin / "clang-tidy", "--version", external=True, silent=True)
    if "version 23." not in (version or ""):
        session.error("clang-tidy 23 is required")

    compiler_env = {
        "CC": str(llvm_bin / "clang"),
        "CXX": str(llvm_bin / "clang++"),
    }
    session.run(
        "cmake",
        "-B",
        "build/cpp-lint",
        "--preset",
        "lint",
        env=compiler_env,
        external=True,
    )

    output = session.run(
        "cpp-linter",
        "--style=",
        "--tidy-checks=",
        f"--version={llvm_bin}",
        "--ignore=build|**/include|include",
        "--thread-comments=false",
        "--step-summary=false",
        "--database=build/cpp-lint",
        "--extra-arg=-std=c++20",
        "--extra-arg=-Wunused-template",
        f"--files-changed-only={'false' if all_files else 'true'}",
        "--lines-changed-only=false",
        *(() if all_files else (f"--diff-base={diff_base}",)),
        "--jobs=0",
        "--verbosity=info",
        silent=True,
    )
    session.log(output or "")
    # cpp-linter's local backend logs its result but exits zero even on findings.
    result = re.search(r"^INFO:CPP Linter:(\d+) checks-failed\r?$", output or "", re.MULTILINE)
    if result is None:
        session.error("cpp-linter did not report a check result")
    if int(result[1]) != 0:
        session.error(f"cpp-linter reported {result[1]} finding(s)")


@nox.session(python=PYTHON_ALL_VERSIONS, reuse_venv=True, default=True)
def tests(session: nox.Session) -> None:
    """Run the test suite."""
    mqt.nox.tests(session, build_isolation=False)


@nox.session(python=PYTHON_ALL_VERSIONS, reuse_venv=True, default=True)
def minimums(session: nox.Session) -> None:
    """Test the minimum versions of dependencies."""
    mqt.nox.minimums(session, build_isolation=False)


@nox.session(reuse_venv=True, python=PYTHON_ALL_VERSIONS)
def qiskit(session: nox.Session) -> None:
    """Test against Qiskit's main branch."""
    mqt.nox.qiskit(session, build_isolation=False)


@nox.session(python="3.14", reuse_venv=True)
def docs(session: nox.Session) -> None:
    """Build the docs.

    Use "--non-interactive" to avoid serving. Pass "-b linkcheck" to check links.
    """
    mqt.nox.docs(session, build_isolation=False)


@nox.session(reuse_venv=True)
def stubs(session: nox.Session) -> None:
    """Generate type stubs for Python bindings using nanobind."""
    mqt.nox.stubs(
        session,
        modules=["mqt.core.ir", "mqt.core.dd", "mqt.core.qdmi"],
        stubgen_args=["--pattern-file", "bindings/qdmi/patterns.txt"],
    )


if __name__ == "__main__":
    nox.main()
