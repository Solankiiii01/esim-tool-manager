
import subprocess
from types import SimpleNamespace


def make_tool():
    return {
        "id": "verilator",
        "name": "Verilator",
        "package_managers": {
            "apt": "verilator",
            "brew": "verilator"
        }
    }


def mock_apt_policy(monkeypatch, output, returncode=0):
    import modules.update_checker as checker

    mock_result = SimpleNamespace(
        stdout=output,
        stderr="",
        returncode=returncode
    )

    monkeypatch.setattr(
        checker.subprocess,
        "run",
        lambda *args, **kwargs: mock_result
    )


def test_update_available(monkeypatch):
    mock_apt_policy(
        monkeypatch,
        "Installed: 4.228\nCandidate: 5.006\n"
    )

    from modules.update_checker import check_for_update

    result = check_for_update(make_tool(), "apt")

    assert result["supported"] is True
    assert result["update_available"] is True


def test_tool_up_to_date(monkeypatch):
    mock_apt_policy(
        monkeypatch,
        "Installed: 5.006\nCandidate: 5.006\n"
    )

    from modules.update_checker import check_for_update

    result = check_for_update(make_tool(), "apt")

    assert result["supported"] is True
    assert result["update_available"] is False


def test_tool_not_installed(monkeypatch):
    mock_apt_policy(
        monkeypatch,
        "Installed: (none)\nCandidate: 5.006\n"
    )

    from modules.update_checker import check_for_update

    result = check_for_update(make_tool(), "apt")

    assert result["supported"] is True
    assert result["update_available"] is None
    assert result["installed_version"] is None


def test_package_mapping_unavailable():
    from modules.update_checker import check_for_update

    tool = {
        "id": "unknown",
        "name": "Unknown Tool",
        "package_managers": {}
    }

    result = check_for_update(tool, "apt")

    assert result["supported"] is False
    assert result["message"] == "Package mapping unavailable."


def test_non_apt_update_check():
    from modules.update_checker import check_for_update

    result = check_for_update(make_tool(), "brew")

    assert result["supported"] is False
    assert result["message"] == "Update checking not implemented."


def test_update_check_timeout(monkeypatch):
    import modules.update_checker as checker

    def mock_run(*args, **kwargs):
        raise subprocess.TimeoutExpired("apt-cache", 15)

    monkeypatch.setattr(checker.subprocess, "run", mock_run)

    result = checker.check_for_update(make_tool(), "apt")

    assert result["supported"] is False
    assert "timed out" in result["message"].lower()
