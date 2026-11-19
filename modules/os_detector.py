
import platform
import os


def detect_os():
    """
    Detect the operating system and return its details.
    """

    system = platform.system()

    if system == "Linux":
        # Read Linux distribution information
        if os.path.exists("/etc/os-release"):
            with open("/etc/os-release", "r") as file:
                details = file.readlines()

            for line in details:
                if line.startswith("PRETTY_NAME="):
                    distribution = line.split("=", 1)[1]
                    distribution = distribution.strip().strip('"')
                    return {
                        "system": "Linux",
                        "distribution": distribution,
                        "architecture": platform.machine()
                    }

        return {
            "system": "Linux",
            "distribution": "Unknown Linux",
            "architecture": platform.machine()
        }

    elif system == "Darwin":
        return {
            "system": "macOS",
            "distribution": "macOS",
            "architecture": platform.machine()
        }

    elif system == "Windows":
        return {
            "system": "Windows",
            "distribution": platform.version(),
            "architecture": platform.machine()
        }

    else:
        return {
            "system": system,
            "distribution": "Unknown",
            "architecture": platform.machine()
        }


from modules.os_detector import detect_os

os_info = detect_os()

print("Operating System Information:")
print("-----------------------------")

for key, value in os_info.items():
    print(f"{key}: {value}")
