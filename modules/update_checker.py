
import subprocess


def check_for_update(tool, package_manager):

    package = tool["package_managers"].get(package_manager)

    if not package:
        return {
            "supported": False,
            "message": "Package mapping unavailable."
        }

    if package_manager != "apt":
        return {
            "supported": False,
            "message": "Update checking not implemented."
        }

    try:
        result = subprocess.run(
            ["apt-cache", "policy", package],
            capture_output=True,
            text=True,
            timeout=15
        )

        if result.returncode != 0:
            return {
                "supported": False,
                "message": "Could not retrieve package information."
            }

        installed = None
        candidate = None

        for line in result.stdout.splitlines():

            line = line.strip()

            if line.startswith("Installed:"):
                installed = line.split(":", 1)[1].strip()

            elif line.startswith("Candidate:"):
                candidate = line.split(":", 1)[1].strip()

        if not candidate or candidate == "(none)":
            return {
                "supported": False,
                "message": "No available package version."
            }

        if not installed or installed == "(none)":
            return {
                "supported": True,
                "installed_version": None,
                "available_version": candidate,
                "update_available": None,
                "message": "Tool not installed. Installation is available."
            }

        update_available = installed != candidate

        return {
            "supported": True,
            "installed_version": installed,
            "available_version": candidate,
            "update_available": update_available,
            "message": (
                "Update available."
                if update_available
                else "Tool is up to date."
            )
        }

    except subprocess.TimeoutExpired:
        return {
            "supported": False,
            "message": "Update check timed out."
        }

    except OSError as error:
        return {
            "supported": False,
            "message": str(error)
        }
