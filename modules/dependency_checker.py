import subprocess
import importlib.metadata
from modules.version_checker import check_tool, check_ghdl_backend


def check_apt_package(package_name):
    """Check whether an Ubuntu APT package is installed."""

    try:
        result = subprocess.run(
            ["dpkg-query", "-W", "-f=${Status}", package_name],
            capture_output=True,
            text=True,
            timeout=10
        )

        installed = (
            result.returncode == 0
            and "install ok installed" in result.stdout
        )

        return {
            "name": package_name,
            "installed": installed,
            "version": None,
            "message": "Installed" if installed else "Not installed"
        }

    except (subprocess.TimeoutExpired, OSError) as error:
        return {
            "name": package_name,
            "installed": False,
            "version": None,
            "message": str(error)
        }


def check_python_package(package_name):
    """Check whether a Python package is installed."""

    try:
        version = importlib.metadata.version(package_name)

        return {
            "name": package_name,
            "installed": True,
            "version": version,
            "message": "Installed"
        }

    except importlib.metadata.PackageNotFoundError:
        return {
            "name": package_name,
            "installed": False,
            "version": None,
            "message": "Not installed"
        }


def check_dependencies(apt_packages, python_packages):
    """Check dependencies and identify the environment being checked."""

    import platform
    import shutil
    from pathlib import Path

    environment = {
        "system": platform.system(),
        "python_version": platform.python_version(),
        "distribution": "Unknown",
        "distribution_version": "Unknown",
        "package_manager": "Unknown"
    }

    os_release = Path("/etc/os-release")

    if os_release.exists():
        for line in os_release.read_text().splitlines():
            if line.startswith("PRETTY_NAME="):
                environment["distribution"] = line.split("=", 1)[1].strip('"')
            elif line.startswith("VERSION_ID="):
                environment["distribution_version"] = line.split("=", 1)[1].strip('"')

    for manager in ["apt-get", "brew", "winget"]:
        if shutil.which(manager):
            environment["package_manager"] = manager
            break

    results = {
        "environment": environment,
        "apt": [],
        "python": [],
        "summary": {
            "required_missing": 0,
            "optional_missing": 0,
            "installed": 0
        }
    }

    categories = [
        ("apt", apt_packages, check_apt_package),
        ("python", python_packages, check_python_package)
    ]

    for category, packages, checker in categories:
        for package in packages:
            name = package["name"]
            importance = package.get("importance", "required")

            result = checker(name)
            result["importance"] = importance

            results[category].append(result)

            if result["installed"]:
                results["summary"]["installed"] += 1
            elif importance == "required":
                results["summary"]["required_missing"] += 1
            else:
                results["summary"]["optional_missing"] += 1

    return results

def check_special_tools(tools):
    """Check installation and compatibility of special eSim tools."""

    results = []

    for tool in tools:
        if tool["id"] in ["verilator", "kicad"]:
            result = check_tool(tool)

            results.append({
                "name": tool["name"],
                "installed": result["installed"],
                "version": result["version"],
                "compatible": result["compatible"],
                "message": result["message"]
            })

        elif tool["id"] == "ghdl":
            result = check_ghdl_backend()

            results.append({
                "name": tool["name"],
                "installed": result["installed"],
                "version": None,
                "compatible": result["usable"],
                "backend": result["backend"],
                "message": result["message"]
            })

        elif tool["id"] == "iverilog":
            result = check_iverilog()

            results.append({
                "name": tool["name"],
                "installed": result["installed"],
                "version": result.get("version"),
                "compatible": result["compatible"],
                "libvvp_available": result["libvvp_available"],
                "message": result["message"]
            })

        elif tool["id"] == "ngspice":
            result = check_nghdl_simulator()

            results.append({
                "name": "NGHDL Simulator",
                "installed": result["ngspice_installed"],
                "version": None,
                "compatible": result["compatible"],
                "ghdl_model_available": result["ghdl_model_available"],
                "icarus_model_available": result["icarus_model_available"],
                "message": result["message"]
            })

    return results

def check_iverilog():
    """Check Icarus Verilog and eSim's required libvvp library."""

    import os
    import shutil
    import subprocess
    from pathlib import Path

    # eSim installer uses this dedicated installation directory.
    icarus_prefix = Path.home() / "nghdl-simulator" / "iverilog"

    custom_executable = icarus_prefix / "bin" / "iverilog"
    custom_libraries = list((icarus_prefix / "lib").glob("libvvp*"))

    # Prefer eSim's custom build when it exists.
    executable = (
        str(custom_executable)
        if custom_executable.is_file() and os.access(custom_executable, os.X_OK)
        else shutil.which("iverilog")
    )

    if executable is None:
        return {
            "installed": False,
            "libvvp_available": False,
            "compatible": False,
            "message": "Icarus Verilog is not installed."
        }

    try:
        result = subprocess.run(
            [executable, "-V"],
            capture_output=True,
            text=True,
            timeout=10
        )

        version_output = result.stdout.strip() or result.stderr.strip()

        # Check the eSim-specific libvvp location first.
        libvvp_available = bool(custom_libraries)

        # Fall back to the system linker cache.
        if not libvvp_available:
            library_result = subprocess.run(
                ["ldconfig", "-p"],
                capture_output=True,
                text=True,
                timeout=10
            )

            libvvp_available = (
                library_result.returncode == 0
                and "libvvp" in library_result.stdout
            )

        installed = result.returncode == 0

        return {
            "installed": installed,
            "version": version_output,
            "libvvp_available": libvvp_available,
            "compatible": installed and libvvp_available,
            "message": (
                "Icarus Verilog and libvvp are available."
                if installed and libvvp_available
                else "Icarus Verilog is installed, but libvvp is missing or unavailable."
            )
        }

    except (subprocess.TimeoutExpired, OSError) as error:
        return {
            "installed": True,
            "version": None,
            "libvvp_available": False,
            "compatible": False,
            "message": str(error)
        }


def check_nghdl_simulator():
    """Check the custom NGHDL simulator and its code models."""

    from pathlib import Path
    import os

    install_dir = (
        Path.home() / "nghdl-simulator" / "install_dir"
    )

    ngspice = install_dir / "bin" / "ngspice"
    code_model_dir = install_dir / "lib" / "ngspice"

    ngspice_installed = (
        ngspice.is_file() and os.access(ngspice, os.X_OK)
    )

    ghdl_model = list(code_model_dir.glob("ghdl.cm*"))
    icarus_model = list(code_model_dir.glob("ivlng*"))

    ghdl_model_available = bool(ghdl_model)
    icarus_model_available = bool(icarus_model)

    compatible = (
        ngspice_installed
        and ghdl_model_available
        and icarus_model_available
    )

    return {
        "ngspice_installed": ngspice_installed,
        "ghdl_model_available": ghdl_model_available,
        "icarus_model_available": icarus_model_available,
        "compatible": compatible,
        "message": (
            "Custom NGHDL simulator and both code models are available."
            if compatible
            else "NGHDL simulator is incomplete or not installed."
        )
    }
