# Copyright (c) 2023 - 2026 Chair for Design Automation, TUM
# Copyright (c) 2025 - 2026 Munich Quantum Software Company GmbH
# All rights reserved.
#
# SPDX-License-Identifier: MIT
#
# Licensed under the MIT License

# Declare all external dependencies and make sure that they are available.

include(FetchContent)
include(CMakeDependentOption)
set(FETCH_PACKAGES "")

if(BUILD_MQT_CORE_BINDINGS)
  # Detect the installed nanobind package and import it into CMake
  execute_process(
    COMMAND "${Python_EXECUTABLE}" -m nanobind --cmake_dir OUTPUT_STRIP_TRAILING_WHITESPACE
    OUTPUT_VARIABLE nanobind_ROOT)
  find_package(nanobind CONFIG REQUIRED)
endif()

# cmake-format: off
# renovate: datasource=github-releases depName=nlohmann/json
set(JSON_TAG v3.12.0)
string(REGEX REPLACE "^v" "" JSON_VERSION "${JSON_TAG}")
FetchContent_Declare(
  nlohmann_json
  URL https://github.com/nlohmann/json/releases/download/${JSON_TAG}/json.tar.xz
      FIND_PACKAGE_ARGS ${JSON_VERSION})
set(JSON_SystemInclude
    ON
    CACHE INTERNAL "Treat JSON headers as system headers")
list(APPEND FETCH_PACKAGES nlohmann_json)
# cmake-format: on

if(BUILD_MQT_CORE_TESTS)
  set(gtest_force_shared_crt ON CACHE BOOL "" FORCE)
  # Disable the install instructions for GTest, as we do not need them.
  set(INSTALL_GTEST OFF CACHE BOOL "" FORCE)
  set(GTEST_VERSION 1.18.0 CACHE STRING "Minimum installed GoogleTest version")
  # renovate: datasource=github-tags depName=google/googletest
  set(GTEST_REV
      "063de7e9578f82b369302001269680b4b1553359" # tag=v1.18.0
      CACHE STRING "GoogleTest source revision")
  fetchcontent_declare(
    googletest
    URL https://github.com/google/googletest/archive/${GTEST_REV}.tar.gz
    EXCLUDE_FROM_ALL
    FIND_PACKAGE_ARGS ${GTEST_VERSION} NAMES GTest)
  list(APPEND FETCH_PACKAGES googletest)
endif()

set(QDMI_MINIMUM_VERSION 1.4.0 CACHE STRING "Minimum QDMI version")
set(QDMI_VERSION 1.4.0 CACHE STRING "QDMI version")
# renovate: datasource=github-tags depName=Munich-Quantum-Software-Stack/QDMI
set(QDMI_REV
    "6db03d83ad602aaa9fe928b5c3fc5cce84b10061" # tag=v1.4.0
    CACHE STRING "QDMI identifier (tag, branch or commit hash)")
set(QDMI_REPO_OWNER "Munich-Quantum-Software-Stack"
    CACHE STRING "QDMI repository owner (change when using a fork)")
cmake_dependent_option(INSTALL_QDMI "Install QDMI library" ON "MQT_CORE_INSTALL" OFF)
fetchcontent_declare(
  qdmi
  GIT_REPOSITORY https://github.com/${QDMI_REPO_OWNER}/qdmi.git
  GIT_TAG ${QDMI_REV}
  FIND_PACKAGE_ARGS ${QDMI_MINIMUM_VERSION})
list(APPEND FETCH_PACKAGES qdmi)

# Make all declared dependencies available.
fetchcontent_makeavailable(${FETCH_PACKAGES})
