
import shutil


def detect_package_manager(os_info):
    """
    Detect the package manager available for the operating system.
    """

    system = os_info["system"]

    if system == "Linux":
        if shutil.which("apt-get"):
            return "apt"

        return None

    elif system == "macOS":
        if shutil.which("brew"):
            return "brew"

        return None

    elif system == "Windows":
        if shutil.which("winget"):
            return "winget"

        return None

    return None
