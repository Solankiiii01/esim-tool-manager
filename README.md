
readme = """# Automated Tool Manager for eSim

## Overview

The Automated Tool Manager for eSim is a Python-based utility designed to manage and verify external tools and dependencies required by eSim.

It helps users identify installed tools, check version compatibility, install supported packages, inspect dependencies, and check for available updates.

## Features

- Operating system and package manager detection.
- External tool installation management.
- Tool version and compatibility checks.
- Dependency status checking.
- Update availability checks.
- Special validation for GHDL backend and eSim NGHDL components.
- Automated unit tests using pytest.

## Managed Tools

- KiCad
- Verilator
- GHDL
- Icarus Verilog
- eSim NGHDL Simulator

## Project Structure

```text
esim-tool-manager/
├── config/
│   ├── tools.json
│   └── dependencies.json
├── modules/
│   ├── dependency_checker.py
│   ├── installer.py
│   ├── os_detector.py
│   ├── package_manager.py
│   ├── update_checker.py
│   └── version_checker.py
├── tests/
├── main.py
└── README.md """
