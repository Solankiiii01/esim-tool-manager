import subprocess
import importlib.metadata


def check_apt_package(package_name):
    """Check whether an Ubuntu APT package is installed."""

    try:
        result = subprocess.run(
            ["dpkg-query", "-W", "-f=${Status}", package_name],
            capture_output=True,
            text=True,
            timeout=10
        )

        installed = result.returncode == 0 and "install ok installed" in result.stdout

        return {
            "name": package_name,
            "installed": installed,
            "message": "Installed" if installed else "Not installed"
        }

    except (subprocess.TimeoutExpired, OSError) as error:
        return {
            "name": package_name,
            "installed": False,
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
    """Check all configured APT and Python dependencies."""

    results = {
        "apt": [],
        "python": []
    }

    for package in apt_packages:
        results["apt"].append(check_apt_package(package))

    for package in python_packages:
        results["python"].append(check_python_package(package))

    return results
