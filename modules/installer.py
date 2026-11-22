import os
import subprocess

from modules.version_checker import check_tool, check_ghdl_backend


def install_tool(tool, package_manager):
    """Install a tool using the detected package manager."""

    tool_id = tool["id"]

    # eSim d_cosim requires a source-built Icarus Verilog with libvvp.
    if tool_id == "iverilog":
        return {
            "success": False,
            "message": (
                "Generic package installation is not sufficient for "
                "eSim d_cosim. Install Icarus Verilog through the "
                "official NGHDL installer, which builds it with libvvp."
            )
        }

    # Use the official source installer for the eSim NGHDL simulator.
    if tool_id == "ngspice":
        from pathlib import Path
        from modules.dependency_checker import check_nghdl_simulator

        script_path = os.environ.get("ESIM_NGHDL_INSTALLER")

        if not script_path:
            return {
                "success": False,
                "message": (
                    "Set ESIM_NGHDL_INSTALLER to the location of "
                    "the official install-nghdl.sh script."
                )
            }

        script = Path(script_path).expanduser()

        if not script.is_file():
            return {
                "success": False,
                "message": f"NGHDL installer script not found: {script}"
            }

        if script.name != "install-nghdl.sh":
            return {
                "success": False,
                "message": "Expected the official install-nghdl.sh script."
            }

        if package_manager != "apt":
            return {
                "success": False,
                "message": "The official NGHDL installer currently targets Ubuntu/Debian."
            }

        print("\\nOfficial NGHDL installer:", script)
        confirmation = input(
            "This will build and install the eSim NGHDL simulator. Continue? (yes/no): "
        )

        if confirmation.lower() not in ["yes", "y"]:
            return {
                "success": False,
                "message": "Installation cancelled by user."
            }

        try:
            result = subprocess.run(
                ["bash", str(script)],
                timeout=3600
            )

            if result.returncode != 0:
                return {
                    "success": False,
                    "message": "The official NGHDL installer failed.",
                    "return_code": result.returncode
                }

            status = check_nghdl_simulator()

            if status["compatible"]:
                return {
                    "success": True,
                    "message": "NGHDL simulator installed and verified.",
                    "details": status
                }

            return {
                "success": False,
                "message": (
                    "The installer finished, but NGHDL verification "
                    "did not pass."
                ),
                "details": status
            }

        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "message": "NGHDL installation timed out."
            }

        except OSError as error:
            return {
                "success": False,
                "message": f"Could not launch NGHDL installer: {error}"
            }

    # Check whether the tool is already installed.
    if tool_id == "ghdl":
        current_status = check_ghdl_backend()

        if current_status["usable"]:
            return {
                "success": True,
                "message": "GHDL is already installed with a usable backend.",
                "backend": current_status["backend"]
            }
    else:
        current_status = check_tool(tool)

        if current_status["installed"]:
            return {
                "success": True,
                "message": f"{tool['name']} is already installed."
            }

    package = tool["package_managers"].get(package_manager)

    if not package:
        return {
            "success": False,
            "message": f"No package mapping available for {package_manager}."
        }

    # GHDL APT installation: LLVM first, GCC fallback.
    if tool_id == "ghdl" and package_manager == "apt":
        packages = package if isinstance(package, list) else [package]

        print("\nTool selected: GHDL")
        print("Installation order:", " -> ".join(packages))

        confirmation = input(
            "Do you want to install GHDL? (yes/no): "
        )

        if confirmation.lower() not in ["yes", "y"]:
            return {
                "success": False,
                "message": "Installation cancelled by user."
            }

        prefix = [] if os.geteuid() == 0 else ["sudo"]

        print("\nUpdating APT package information...")

        try:
            update_result = subprocess.run(
                prefix + ["apt-get", "update"],
                capture_output=True,
                text=True,
                timeout=300
            )

            if update_result.returncode != 0:
                return {
                    "success": False,
                    "message": "Failed to update APT package information.",
                    "error": update_result.stderr[-2000:]
                }

            errors = []

            for candidate in packages:
                print(f"\nTrying GHDL backend package: {candidate}")

                try:
                    result = subprocess.run(
                        prefix + ["apt-get", "install", "-y", candidate],
                        capture_output=True,
                        text=True,
                        timeout=600
                    )

                    if result.returncode != 0:
                        errors.append(
                            f"{candidate}: {result.stderr[-1000:]}"
                        )
                        print(f"{candidate} installation failed.")
                        continue

                    # Verify that the installed backend actually works.
                    status = check_ghdl_backend()

                    if status["usable"]:
                        return {
                            "success": True,
                            "message": "GHDL installed and backend verification passed.",
                            "backend": status["backend"]
                        }

                    errors.append(
                        f"{candidate}: {status['message']}"
                    )
                    print(
                        f"{candidate} did not pass backend verification. "
                        "Trying the next option..."
                    )

                except subprocess.TimeoutExpired:
                    errors.append(f"{candidate}: Installation timed out.")

            return {
                "success": False,
                "message": "Neither GHDL backend passed verification.",
                "errors": errors
            }

        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "message": "APT update timed out."
            }

        except OSError as error:
            return {
                "success": False,
                "message": f"Installation error: {error}"
            }

    # Existing installation flow for other tools.
    if isinstance(package, list):
        return {
            "success": False,
            "message": "Multiple package options are currently supported only for GHDL on APT."
        }

    print(f"\nTool selected: {tool['name']}")
    print(f"Package manager: {package_manager}")
    print(f"Package name: {package}")

    confirmation = input("Do you want to install this tool? (yes/no): ")

    if confirmation.lower() not in ["yes", "y"]:
        return {
            "success": False,
            "message": "Installation cancelled by user."
        }

    if package_manager == "apt":
        prefix = [] if os.geteuid() == 0 else ["sudo"]

        update_command = prefix + ["apt-get", "update"]
        install_command = prefix + [
            "apt-get", "install", "-y", package
        ]

        print("\nUpdating package information...")

        try:
            update_result = subprocess.run(
                update_command,
                capture_output=True,
                text=True,
                timeout=300
            )

            if update_result.returncode != 0:
                return {
                    "success": False,
                    "message": "Failed to update APT package information.",
                    "error": update_result.stderr[-2000:]
                }

        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "message": "APT update timed out."
            }

    elif package_manager == "brew":
        install_command = ["brew", "install", package]

    elif package_manager == "winget":
        install_command = [
            "winget", "install",
            "--id", package,
            "--exact",
            "--silent",
            "--accept-package-agreements",
            "--accept-source-agreements"
        ]

    else:
        return {
            "success": False,
            "message": "Unsupported package manager."
        }

    print("\nInstalling", tool["name"], "...")

    try:
        result = subprocess.run(
            install_command,
            capture_output=True,
            text=True,
            timeout=600
        )

        if result.returncode != 0:
            return {
                "success": False,
                "message": "Installation command failed.",
                "error": result.stderr[-2000:]
            }

        final_status = check_tool(tool)

        if final_status["installed"] and final_status["version"]:
            return {
                "success": True,
                "message": f"{tool['name']} installed successfully.",
                "version": final_status["version"]
            }

        return {
            "success": False,
            "message": "Installation command completed, but verification failed."
        }

    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "message": "Installation timed out."
        }

    except OSError as error:
        return {
            "success": False,
            "message": f"Installation error: {error}"
        }
