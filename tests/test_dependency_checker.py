
import subprocess
from importlib.metadata import PackageNotFoundError


def test_apt_package_installed(monkeypatch):
    import modules.dependency_checker as checker

    class MockResult:
        returncode = 0
        stdout = "install ok installed"

    monkeypatch.setattr(
        checker.subprocess,
        "run",
        lambda *args, **kwargs: MockResult()
    )

    result = checker.check_apt_package("git")

    assert result["installed"] is True
    assert result["message"] == "Installed"


def test_apt_package_missing(monkeypatch):
    import modules.dependency_checker as checker

    class MockResult:
        returncode = 1
        stdout = ""

    monkeypatch.setattr(
        checker.subprocess,
        "run",
        lambda *args, **kwargs: MockResult()
    )

    result = checker.check_apt_package("unknown-package")

    assert result["installed"] is False
    assert result["message"] == "Not installed"


def test_apt_package_timeout(monkeypatch):
    import modules.dependency_checker as checker

    def mock_run(*args, **kwargs):
        raise subprocess.TimeoutExpired("dpkg-query", 10)

    monkeypatch.setattr(checker.subprocess, "run", mock_run)

    result = checker.check_apt_package("git")

    assert result["installed"] is False
    assert result["message"]


def test_python_package_installed(monkeypatch):
    import modules.dependency_checker as checker

    monkeypatch.setattr(
        checker.importlib.metadata,
        "version",
        lambda name: "1.2.3"
    )

    result = checker.check_python_package("numpy")

    assert result["installed"] is True
    assert result["version"] == "1.2.3"


def test_python_package_missing(monkeypatch):
    import modules.dependency_checker as checker

    def mock_version(name):
        raise PackageNotFoundError(name)

    monkeypatch.setattr(
        checker.importlib.metadata,
        "version",
        mock_version
    )

    result = checker.check_python_package("unknown-package")

    assert result["installed"] is False
    assert result["version"] is None


def test_dependency_summary(monkeypatch):
    import modules.dependency_checker as checker

    def mock_apt(name):
        return {
            "name": name,
            "installed": name == "git",
            "version": None,
            "message": "Installed" if name == "git" else "Not installed"
        }

    def mock_python(name):
        return {
            "name": name,
            "installed": name == "numpy",
            "version": "1.0" if name == "numpy" else None,
            "message": "Installed" if name == "numpy" else "Not installed"
        }

    monkeypatch.setattr(checker, "check_apt_package", mock_apt)
    monkeypatch.setattr(checker, "check_python_package", mock_python)

    apt_packages = [
        {"name": "git", "importance": "required"},
        {"name": "missing-tool", "importance": "required"}
    ]

    python_packages = [
        {"name": "numpy", "importance": "required"},
        {"name": "optional-package", "importance": "optional"}
    ]

    result = checker.check_dependencies(apt_packages, python_packages)

    assert result["summary"]["installed"] == 2
    assert result["summary"]["required_missing"] == 1
    assert result["summary"]["optional_missing"] == 1

    assert len(result["apt"]) == 2
    assert len(result["python"]) == 2


def test_environment_information():
    import modules.dependency_checker as checker

    result = checker.check_dependencies([], [])

    environment = result["environment"]

    assert "system" in environment
    assert "python_version" in environment
    assert "distribution" in environment
    assert "distribution_version" in environment
    assert "package_manager" in environment
