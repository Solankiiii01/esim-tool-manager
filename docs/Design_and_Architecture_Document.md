# Design and Architecture Document
## Automated Tool Manager for eSim

**Internship:** eSim Winter Internship 2026 — Task 5  
**Document version:** 1.0  
**Project type:** Python-based command-line prototype

---

## 1. Executive Summary

The Automated Tool Manager is a Python-based command-line prototype for identifying, installing, and checking the external tools and dependencies used by eSim. It addresses a practical setup problem: eSim depends on several external applications, simulators, libraries, and development tools, and users need to determine whether these are present and whether selected tools meet the versions or functional conditions eSim expects.

The prototype provides an interactive menu, operating-system and package-manager detection, configurable tool definitions, package installation for supported package-manager mappings, version and compatibility checks, dependency inspection, and package-update checks. It also includes special validation paths for GHDL, Icarus Verilog, and the custom NGHDL simulator, because a simple executable-presence check is insufficient for those tools.

The implementation was exercised in Google Colab on Ubuntu 24.04.5 LTS. In that environment, it installed Verilator 5.020 through APT and verified its compatibility. It also attempted GHDL's LLVM package, detected that it did not pass the project's backend verification, installed the GCC alternative, and passed a VHDL compilation and elaboration smoke test. The automated test suite contains 33 passing tests.

The prototype is not a complete, end-to-end installer for every eSim dependency. A complete NGHDL source build and integration test, an Icarus Verilog source build with `libvvp`, and installation of a KiCad version meeting the configured minimum were not completed in the test environment. Native macOS and Windows installation workflows were not tested. These boundaries are stated throughout this document so that implemented functionality is distinguishable from unverified or incomplete work.

## 2. Background and Problem Statement

An eSim installation relies on external tools that serve different purposes. Examples in this project include KiCad for electronic design automation, Verilator and Icarus Verilog for Verilog-related workflows, GHDL for VHDL simulation, and the custom NGHDL simulator environment used by eSim.

Manual setup requires users to:
- identify which tools are required;
- determine whether a tool is already installed;
- identify the package manager and package name for the current environment;
- check whether the installed version is sufficiently recent;
- distinguish a generic package from an eSim-specific build or configuration; and
- diagnose missing dependencies or an unusable simulator backend.

A tool being present on the system does not necessarily mean it is suitable for eSim. The project therefore combines package and executable checks with selected compatibility checks. Examples include verifying that GHDL does not use the mcode backend (by compiling and elaborating a small VHDL design) and checking for the custom NGHDL simulator's code-model files rather than treating generic ngspice as a complete substitute.

## 3. Purpose, Objectives, and Scope

### 3.1 Purpose

To provide a single command-line entry point for inspecting and managing selected external tools and dependencies associated with eSim.

### 3.2 Objectives

The implemented prototype aims to:

1. Detect the host operating system and Linux distribution information where available.
2. Detect a supported package manager.
3. Present configured tools through an interactive command-line menu.
4. Check whether configured tools are installed and retrieve version information where supported.
5. Compare detected versions with configured minimum-version requirements.
6. Install tools through configured package-manager mappings where an installation path is implemented.
7. Ask for user confirmation before performing supported package installations.
8. Check configured APT and Python dependencies and distinguish required from optional dependencies.
9. Check package update availability for supported package-manager paths.
10. Apply additional validation to tools whose eSim compatibility depends on more than executable presence.

### 3.3 In Scope

- a Python command-line interface;
- JSON-based tool and dependency configuration;
- operating-system and package-manager detection;
- APT, Homebrew, and Winget detection logic;
- package-manager installation branches in the installer;
- tool version and minimum-version checks;
- dependency status checks for APT and Python packages;
- update checking for supported package-manager mappings;
- GHDL backend and VHDL smoke-test validation;
- checks for the eSim-specific Icarus Verilog `libvvp` requirement;
- checks for the custom NGHDL simulator executable and code-model files; and
- automated unit tests.

### 3.4 Out of Scope or Not Demonstrated

The following are not established as completed capabilities:

- installing or replacing the eSim application itself;
- completing and validating a full NGHDL source build in the current test environment;
- building Icarus Verilog from source with `libvvp` as a completed, verified installation workflow;
- installing KiCad 9 in the Ubuntu test environment;
- native installation verification on macOS or Windows;
- a graphical user interface;
- independent verification of upstream publisher identity or cryptographic authenticity of downloaded sources; and
- a guarantee that every configured dependency set is sufficient for every eSim release or platform.

## 4. Requirements and Design Approach

The task calls for a tool manager that supports installation management, version checking, dependency checking, update checking, and a user-facing interaction mechanism. The prototype addresses these through a modular Python application and a command-line menu.

The design follows these principles:

- **Configuration-driven definitions:** tool and dependency metadata are kept in JSON files rather than embedded in the command-line interface.
- **Separation of responsibilities:** detection, installation, version checking, dependency checking, and update checking are handled by separate modules.
- **User confirmation:** the installer requests confirmation before supported package installations.
- **Post-installation verification:** a successful package-manager command is followed by a tool-specific check where implemented.
- **Compatibility-aware validation:** special requirements such as GHDL's backend and Icarus Verilog's `libvvp` are checked explicitly.
- **Explicit limitations:** where a tool's complete installation path is not implemented or was not validated, the application and documentation do not represent it as complete.

## 5. System Architecture

### 5.1 High-Level Architecture

`main.py` coordinates the command-line interaction and calls the relevant modules. Configuration is read from the `config` directory. The modules use operating-system information and external commands to inspect or manage tools and dependencies. The `tests` directory contains automated tests for the main logic.

```mermaid
flowchart TD
    U[User] --> CLI[main.py<br/>Command-line interface]
    CLI --> CFG[Configuration files]
    CFG --> T[config/tools.json]
    CFG --> D[config/dependencies.json]

    CLI --> OS[os_detector.py]
    CLI --> PM[package_manager.py]
    CLI --> INS[installer.py]
    CLI --> VER[version_checker.py]
    CLI --> DEP[dependency_checker.py]
    CLI --> UPD[update_checker.py]

    OS --> ENV[Operating-system information]
    PM --> PKG[Detected package manager]
    INS --> PKG
    INS --> EXT[External package manager / installer commands]
    VER --> BIN[Installed executables and version commands]
    DEP --> SYS[System and Python package metadata]
    UPD --> PKG

    EXT --> RESULT[Installation and verification result]
    BIN --> RESULT
    SYS --> RESULT
    RESULT --> CLI
    TESTS[tests/] -. tests module behaviour .-> CLI
```

The diagram represents logical responsibilities and interactions. It does not imply that every tool has a completed installation path on every operating system.

### 5.2 Repository Structure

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
├── .gitignore
├── main.py
├── requirements.txt
└── README.md
```

The `docs` files and README are documentation artifacts. The runtime implementation is in `main.py`, `modules/`, and `config/`. The `tests/` directory validates selected module behaviour.

### 5.3 Component Responsibilities and Interactions

| Component | Responsibility in the prototype | Interaction |
|---|---|---|
| `main.py` | Loads tool configuration, displays the menu, dispatches user selections, and displays results. | Calls detection, installation, version, dependency, and update functions. |
| `os_detector.py` | Detects the operating system and, on Linux, reads distribution information from `/etc/os-release`. | Supplies environment information used by the application. |
| `package_manager.py` | Detects available package-manager commands such as APT, Homebrew, and Winget. | Supplies the detected manager to installation and update logic. |
| `installer.py` | Handles supported package installations, confirmation, command execution, and post-installation checks. | Uses tool configuration, package-manager information, and verification functions. |
| `version_checker.py` | Checks executable presence, version output, configured minimum versions, and GHDL backend usability. | Used by the CLI and installer verification paths. |
| `dependency_checker.py` | Checks APT and Python package presence, summarizes missing dependencies, reports environment information, and performs special Icarus/NGHDL checks. | Used for dependency and special-tool status reporting. |
| `update_checker.py` | Checks update availability through supported package-manager information. | Invoked by the CLI update-menu operation. |
| `config/tools.json` | Defines managed tools, version commands, installation types, version constraints, special requirements, and package-manager mappings. | Read by the CLI and installer/checking logic. |
| `config/dependencies.json` | Defines APT and Python dependency entries and their importance. | Read by dependency-checking logic. |

The module boundaries reduce coupling between the menu and system operations. For example, the CLI does not itself parse Verilator's version output; it calls the version-checking logic. Similarly, the dependency checker owns the checks for package presence and the environment summary.

## 6. Configuration Design

### 6.1 Tool Configuration

`config/tools.json` contains a top-level `tools` collection. Each tool entry supplies metadata used by the application, including fields such as:

- `id` and `name`;
- a description;
- `version_command`;
- `installation_type`;
- package-manager mappings;
- `minimum_major_version` for tools with a minimum version;
- `required_backend` for GHDL; and
- special requirement flags such as `requires_libvvp`.

The configured tools are KiCad, Verilator, GHDL, Icarus Verilog, and the eSim NGHDL simulator. The NGHDL simulator entry is distinct from generic ngspice: its purpose and installation type identify the custom eSim simulator environment rather than an ordinary APT ngspice package.

The GHDL APT mapping is an ordered list, with `ghdl-llvm` preferred and `ghdl-gcc` as the fallback. This ordering is used by the GHDL-specific installation path.

### 6.2 Dependency Configuration

`config/dependencies.json` contains `apt_packages` and `python_packages` collections. Entries include package identifiers and an importance classification, such as `required` or `optional`.

The dependency checker uses these classifications to calculate counts for required missing dependencies, optional missing dependencies, and installed dependencies. The configured lists reflect the eSim dependency information incorporated during development. The presence of an entry in the configuration does not, by itself, establish that every eSim feature requires it on every platform.

### 6.3 Configuration Validation

During project verification, both JSON files were successfully parsed with Python's `json` module. Their top-level keys were confirmed as:

- `tools` in `config/tools.json`;
- `apt_packages` and `python_packages` in `config/dependencies.json`.

This confirms valid JSON syntax and the expected top-level structure. It is not a complete semantic validation of every possible configuration value.

## 7. Application Entry Point and User Workflow

`main.py` provides the command-line entry point. The menu presented during testing contains:

1. View available tools.
2. Check installed tools.
3. Install a tool.
4. Check for tool updates.
5. Exit.

The application loads configured tools and routes each operation to the relevant module. For general tools, status checking uses the version checker. Special handling routes GHDL, Icarus Verilog, and NGHDL through their dedicated checks so that their additional requirements are not reduced to a simple executable lookup.

### 7.1 Main Interaction Flow

```mermaid
flowchart TD
    A[Start main.py] --> B[Detect OS and package manager]
    B --> C[Load configured tools]
    C --> D[Display command-line menu]
    D --> E{User selection}
    E -->|View tools| F[Display configured tools]
    E -->|Check tools| G[Run general or special tool checks]
    E -->|Install tool| H[Select tool and call installer]
    E -->|Check updates| I[Run update checker]
    E -->|Exit| J[Terminate]
    F --> D
    G --> K[Display status]
    H --> K
    I --> K
    K --> D
```

The flow describes the menu and dispatch behaviour implemented in the CLI. It does not represent a separate background service or graphical interface.

## 8. Installation Architecture and Package-Manager Handling

### 8.1 General Installation Process

For supported package-based installations, the installer follows this sequence:

1. Receive the selected tool configuration and detected package manager.
2. Resolve the package name or configured package alternative.
3. Display the selected tool, package manager, and package name.
4. Ask the user to confirm the installation.
5. If confirmed, update APT package information where the APT path requires it.
6. Execute the package-manager installation command.
7. Run the relevant verification check and return a structured result.

The installer uses system commands through Python's subprocess facilities. It uses elevated privileges when required by the environment; in the Colab root environment, the command does not need an additional `sudo` prefix. The user-confirmation step is an installation safeguard, but it is not a sandbox or a security review of the package.

### 8.2 Package-Manager Support

The project contains detection and installation branches for APT, Homebrew, and Winget. The actual package mapping is tool-specific and is stored in `tools.json`. A detected package manager does not imply that every tool has a valid package mapping for that manager.

The real installation tests described in this document were performed through APT on Ubuntu 24.04.5 LTS. Homebrew and Winget detection have unit-test coverage, but native installation through those managers was not demonstrated.

### 8.3 Package Sources and Trust Boundaries

For package-based installation, the prototype delegates package retrieval and installation to the configured operating-system package manager and its repositories. In the Ubuntu tests, APT reported packages from Ubuntu's Noble repositories.

The project does not independently authenticate upstream publishers, verify publisher identity, or provide a general cryptographic provenance system. It relies on the configured package manager and its repository trust mechanisms for package-based operations.

The NGHDL source-installation branch accepts a local installer script path through the `ESIM_NGHDL_INSTALLER` environment variable and checks that the file exists and has the expected `install-nghdl.sh` name before invoking it. This local path check does not independently prove the script's origin or authenticity. The project therefore does not claim that it independently verifies the upstream source publisher.

### 8.4 APT Installation Behaviour

APT is the only package manager for which real installation was demonstrated in the project environment. The installer updates package information and invokes the configured package installation. Package availability and version depend on the enabled repositories and the operating-system release.

The test environment offered Verilator 5.020 and GHDL 4.1.0 packages. It offered KiCad 7.0.11, which did not meet the project's configured KiCad 9 minimum.

## 9. Tool-Specific Compatibility and Installation Decisions

### 9.1 Verilator

Verilator is configured as a package-based tool with an APT package mapping. The project sets a minimum major version of 5. The version checker obtains the version through the configured version command and marks the tool compatible when the detected major version meets the configured minimum.

**Observed test:** the manager installed Verilator 5.020 through APT. The installer returned success and reported the installed version. A separate call to `check_tool()` reported the executable at `/usr/bin/verilator`, `installed: True`, and `compatible: True`.

### 9.2 GHDL

GHDL is not validated solely by checking `ghdl --version`. The project requires a non-mcode backend and runs a small VHDL smoke test that analyses and elaborates a simple design.

The APT installation configuration tries `ghdl-llvm` first and `ghdl-gcc` second. After each package attempt, the installer calls the backend verification logic. If the LLVM package does not pass verification, the installer proceeds to the GCC alternative. The final compatibility result is based on the smoke test, not just on the package-manager command completing.

**Observed test:** the LLVM package attempt did not pass backend verification. The installer then tried `ghdl-gcc`, which passed. An independent call to `check_ghdl_backend()` reported that GHDL was installed and had passed compilation and elaboration. The checker reported the backend as `non-mcode`; the recorded output did not identify the exact backend string beyond that classification.

### 9.3 Icarus Verilog

The project distinguishes generic Icarus Verilog from the eSim co-simulation requirement. The NGHDL/eSim integration requires Icarus Verilog to be built with `libvvp`, which is needed by the integration's runtime loading of the VVP library.

The configured tool is marked as a source-installation case, and the generic package-installation path is deliberately blocked. The installer does not treat an ordinary APT `iverilog` package as sufficient for the `libvvp` requirement.

The dependency checker looks for the project's expected custom Icarus installation and library, with additional system-level lookup logic. It reports installation and `libvvp` availability separately.

**Observed test:** the checker reported Icarus Verilog not installed, `libvvp_available: False`, and `compatible: False`. A completed source build with `libvvp` was not demonstrated. The NGHDL installer script is the intended route referenced by the current implementation; the project does not claim that its own Icarus source-build procedure was independently completed and validated.

### 9.4 NGHDL Simulator and ngspice

The project deliberately distinguishes the custom eSim NGHDL simulator from generic ngspice. The configured NGHDL entry is a source-installation type, not a normal APT package. The special checker looks for:

- the custom ngspice executable under the expected NGHDL installation directory;
- the GHDL code model files; and
- the Icarus/Verilog code model files.

The installer has a special branch that reads `ESIM_NGHDL_INSTALLER`, validates the local script path and expected filename, asks for confirmation, runs the script with a timeout, and then invokes the NGHDL component checker. The installation is reported as successful only if the post-installation compatibility check passes.

The checker is based on expected executable and code-model file presence. It does not perform a full end-to-end circuit simulation of both code models. A successful presence check should therefore not be interpreted as proof of complete simulator integration.

**Observed test:** the checker reported the custom ngspice executable and both code-model groups as unavailable. A complete NGHDL source installation was not run or verified in Colab.

### 9.5 KiCad

KiCad is configured as a package-based tool with a minimum major version of 9. Its configured version command is `kicad-cli version`.

**Observed test:** Ubuntu 24.04.5's default APT candidate was KiCad 7.0.11. Because that is below the configured minimum, KiCad was not installed. A status check correctly reported that KiCad was not installed. The project did not demonstrate installing KiCad 9 from an alternative source.

## 10. Version Checking

The general version-checking path uses the executable lookup and configured version command for a tool. It returns a structured status including the tool identifier, whether it is installed, detected version, executable path, compatibility flag, and a message.

For tools with a configured minimum major version, the checker extracts the major version and compares it with the configuration. Missing executables and invalid or insufficient version output are handled as non-compatible states rather than being treated as successful installations.

GHDL uses a dedicated checker because the version string alone does not establish whether the backend is suitable. The checker rejects mcode and performs the VHDL compile-and-elaborate smoke test.

The checks are specific to the configured commands and compatibility rules. They are not a universal semantic compatibility test for every feature of every external tool.

## 11. Dependency Checking

The dependency checker covers two configured dependency groups:

- **APT packages:** checked using Debian package metadata through `dpkg-query`.
- **Python packages:** checked using `importlib.metadata`.

For each configured dependency, the checker determines whether it is installed and uses its `importance` classification to update the summary counts. The returned result includes APT and Python result collections, a summary of required missing, optional missing, and installed dependencies, and environment information.

The environment information observed in Colab was:

| Field | Observed value |
|---|---|
| Operating system family | Linux |
| Distribution | Ubuntu 24.04.5 LTS |
| Distribution version | 24.04 |
| Python version | 3.13.18 |
| Package manager | APT (`apt-get`) |

The checker also includes dedicated functions for Icarus Verilog and NGHDL because their eSim-specific requirements are not represented by ordinary Python package metadata or a simple APT package-presence test.

Dependency results reflect the entries in the current JSON configuration. They should not be read as a guarantee that all listed packages are mandatory for every platform or every eSim feature.

## 12. Update Checking

The update checker is exposed through the command-line menu. It uses the configured tool/package mapping and package-manager information to determine whether a supported package has an update available.

The implementation handles:
- a tool that is not installed;
- a tool without a usable package mapping;
- an unsupported package-manager update path; and
- command timeouts.

For an uninstalled tool, the checker reports that installation is available rather than presenting an update as available. Update-checking support depends on the package-manager branch and mapping. The project does not claim equivalent update functionality for every tool on every operating system.

## 13. Error Handling and Installation Safety

The prototype handles common operational failures, including missing executables, unavailable package managers, unsupported mappings, command timeouts, unsuccessful installation commands, and failed compatibility checks.

Key safeguards and decisions:

- asking the user to approve a supported installation before running it;
- refusing to treat generic Icarus Verilog installation as satisfying the `libvvp` requirement;
- trying GHDL's GCC package when the LLVM package fails the functional backend check;
- checking the installed tool after package installation; and
- requiring the NGHDL component check to pass before reporting the special installation path as successful.

These mechanisms improve correctness but do not make installation risk-free. The installer executes external package-manager or installer commands with the permissions available to the process. It does not independently audit packages or scripts.

## 14. Testing and Verification

### 14.1 Automated Unit Tests

The project contains five test files:

- `test_dependency_checker.py`
- `test_detection.py`
- `test_installer.py`
- `test_update_checker.py`
- `test_version_checker.py`

The tests cover dependency presence and missing-package cases, timeout handling, environment information, operating-system and package-manager detection, installer safeguards and cancellation, update-check outcomes, and version parsing and compatibility.

The latest complete test run collected 33 tests and reported:

| Measure | Result |
|---|---:|
| Tests collected | 33 |
| Passed | 33 |
| Failed | 0 |
| Reported duration | 0.09 seconds |

Many unit tests use mocks to isolate command execution and system state. Passing these tests validates the tested logic under the test conditions; it does not prove that every external package can be installed or that every supported operating system has been tested.

### 14.2 Real Ubuntu Installation and Functional Checks

The following checks were performed in Google Colab running Ubuntu 24.04.5 LTS:

| Tool or check | Observed result | Interpretation |
|---|---|---|
| Verilator | APT installation succeeded; version 5.020 detected and compatible | Real package installation and version verification passed in the Colab Ubuntu environment. |
| GHDL LLVM | Package attempt did not pass backend verification | The installer correctly did not accept the first package attempt as usable. |
| GHDL GCC | Fallback installation succeeded; smoke test passed | GCC alternative passed the implemented VHDL compilation and elaboration check. |
| KiCad | APT candidate 7.0.11; configured minimum 9 | Installation was not attempted because the available version did not meet the configured minimum. |
| Icarus Verilog | Not installed; `libvvp` unavailable | Special requirement detection returned the expected incompatible state. |
| NGHDL | Custom executable and code models absent | The checker reported the simulator as incomplete or not installed. |

### 14.3 Test Environment Boundary

The APT installation tests were genuine package installations in a hosted Ubuntu environment, not mocked installation tests. However, Google Colab is not the user's native Mac environment. Consequently:

- Linux APT behaviour was exercised in Colab.
- Native macOS installation through Homebrew was not demonstrated.
- Native Windows installation through Winget was not demonstrated.
- The full NGHDL build and integration were not demonstrated.
- KiCad 9 installation was not demonstrated.

## 15. Known Limitations

1. **Platform validation:** macOS and Windows installation paths have detection and code branches, but native installation was not tested.
2. **NGHDL build:** the complete custom simulator source build and integration were not performed in the test environment.
3. **Icarus source build:** the required `libvvp`-enabled build was not completed and verified.
4. **KiCad version availability:** the default Ubuntu 24.04 repository offered version 7.0.11, below the configured minimum of 9; an alternative installation source was not validated.
5. **Special-tool depth:** the NGHDL checker checks expected files and executable presence; it does not run a full circuit co-simulation.
6. **Source authenticity:** the project does not independently authenticate upstream publishers or installer-script provenance.
7. **Configuration coverage:** compatibility and dependency checks are limited to the tools, commands, mappings, and dependency entries currently configured.
8. **User interface:** the delivered interaction is a command-line menu; a graphical interface is not part of the demonstrated implementation.

## 16. Potential Future Work

The following are possible future extensions, not claims about current functionality:

- complete and validate the NGHDL build and its code-model integration;
- implement and verify a reproducible Icarus Verilog source build with `libvvp`;
- validate a supported route to KiCad 9 on the target Ubuntu releases;
- perform native installation testing on macOS and Windows;
- extend integration tests beyond mocked unit tests;
- add stronger configuration validation and clearer per-platform compatibility reporting;
- add end-to-end simulator smoke tests using representative eSim workflows; and
- consider a graphical interface if required by future project scope.

## 17. Conclusion

The Automated Tool Manager prototype provides a modular command-line foundation for checking and managing selected external tools and dependencies used by eSim. Its architecture separates operating-system and package-manager detection, installation, version checking, dependency checking, and update checking, while JSON configuration keeps tool and dependency metadata separate from the application logic.

The implementation demonstrates compatibility-aware behaviour rather than relying only on package presence. In the Ubuntu test environment, it installed and verified Verilator 5.020, recovered from an unsuccessful GHDL LLVM verification attempt by using the GCC package, and passed a VHDL compilation and elaboration test. Its checks also correctly identified the KiCad version limitation and the missing Icarus Verilog and NGHDL components.

The project passed all 33 automated unit tests. At the same time, the full NGHDL build, `libvvp`-enabled Icarus build, KiCad 9 installation, and native macOS and Windows installation paths remain unverified. These boundaries define the current prototype accurately and provide a clear basis for further engineering work.
