
import os
import subprocess

from modules.version_checker import check_tool


def install_tool(tool, package_manager):
    """
    Install a tool using the detected package manager.
    """

    tool_id = tool["id"]

    # First check whether the tool is already installed
    current_status = check_tool(tool)

    if current_status["installed"]:
        return {
            "success": True,
            "message": f"{tool['name']} is already installed."
        }

    # Find the package name for the selected package manager
    package = tool["package_managers"].get(package_manager)

    if not package:
        return {
            "success": False,
            "message": f"No package mapping available for {package_manager}."
        }

    # Ask for user confirmation
    print(f"\nTool selected: {tool['name']}")
    print(f"Package manager: {package_manager}")
    print(f"Package name: {package}")

    confirmation = input("Do you want to install this tool? (yes/no): ")

    if confirmation.lower() not in ["yes", "y"]:
        return {
            "success": False,
            "message": "Installation cancelled by user."
        }

    # Prepare installation command
    if package_manager == "apt":
        prefix = [] if os.geteuid() == 0 else ["sudo"]

        update_command = prefix + ["apt-get", "update"]
        install_command = prefix + [
            "apt-get", "install", "-y", package
        ]

        # Refresh package information
        print("\nUpdating package information...")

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

    # Execute installation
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

        # Verify installation after completion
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
