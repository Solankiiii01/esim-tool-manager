# Automated Tool Manager for eSim

A Python-based tool management utility developed for the FOSSEE eSim internship task.

## Overview

The Automated Tool Manager for eSim helps users manage and verify external tools and dependencies required by eSim.

It provides functionality to detect installed tools, check version compatibility, install supported packages, inspect dependencies, and check for available updates.

**Project scope:** This utility manages external tools and dependencies. It does not install or replace the eSim application itself.

## Features

- Operating system and package manager detection.
- External tool installation management.
- Tool version and compatibility checking.
- System and Python dependency checking.
- Update availability checking.
- GHDL backend verification with LLVM-to-GCC fallback.
- Icarus Verilog and libvvp requirement detection.
- NGHDL simulator component verification.
- Automated unit testing.

## Managed Tools

| Tool | Purpose |
|---|---|
| KiCad | Electronic design automation |
| Verilator | Verilog/SystemVerilog simulation |
| GHDL | VHDL simulation |
| Icarus Verilog | Verilog simulation |
| NGHDL Simulator | eSim-specific simulation environment |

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
│   ├── test_dependency_checker.py
│   ├── test_detection.py
│   ├── test_installer.py
│   ├── test_update_checker.py
│   └── test_version_checker.py
├── docs/
│   ├── design_document.md
│   └── installation_test_results.md
├── main.py
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.10 or later.
- A supported operating system and package manager.
- Internet access for package installation and update checks.
- Appropriate permissions for installing system packages.

## Installation and Execution

Clone or download this repository and navigate to its directory.

Install the Python development dependency:

```bash
python -m pip install -r requirements.txt
```

Run the application:

```bash
python main.py
```

The interactive menu provides:

1. View available tools.
2. Check installed tools.
3. Install a tool.
4. Check for tool updates.
5. Exit.

## Testing

Run the automated test suite:

```bash
python -m pytest -v
```

### Latest Unit Test Results

- Total tests: 33
- Passed: 33
- Failed: 0

### Ubuntu Installation Testing

Environment: Google Colab, Ubuntu 24.04.5 LTS, Python 3.13.18.

| Tool | Test result |
|---|---|
| Verilator 5.020 | Installation and version verification passed |
| GHDL | LLVM attempt failed verification; GCC fallback passed |
| GHDL backend | VHDL compilation and elaboration passed |
| KiCad | APT provides 7.0.11; minimum required is 9 |
| Icarus Verilog | Not installed; libvvp unavailable |
| NGHDL Simulator | Custom simulator and code models not installed |

## Important Compatibility Notes

- Generic ngspice is not equivalent to the custom NGHDL simulator required by eSim.
- GHDL requires a compatible LLVM or GCC backend. The mcode backend is not accepted.
- Icarus Verilog requires a source build with libvvp for eSim co-simulation.
- KiCad must meet the configured minimum version requirement.
- Installation availability depends on the operating system and package manager.

## Current Limitations

- Full NGHDL source installation and code-model integration have not been verified.
- Native macOS and Windows installation workflows have not been tested.
- KiCad 9 installation through an alternative source has not been verified.
- Google Colab testing does not establish native desktop compatibility.

## Future Improvements

- Complete NGHDL installation and integration testing.
- Expand cross-platform installation support.
- Add more installation sources for unavailable packages.
- Improve graphical user interface support.
- Expand automated integration testing.

## Project Status

The prototype demonstrates tool installation, version checking, dependency validation, update checking, and fallback handling.

Selected real Ubuntu package installations and functional checks have been completed, alongside 33 passing automated unit tests.
