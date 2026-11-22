
from modules.version_checker import extract_major_version, check_tool


def test_extract_major_version_verilator_4():
    assert extract_major_version("Verilator 4.228") == 4


def test_extract_major_version_verilator_5():
    assert extract_major_version("Verilator 5.006") == 5


def test_extract_major_version_kicad():
    assert extract_major_version("9.0.1") == 9


def test_extract_major_version_invalid():
    assert extract_major_version("unknown version") is None


def test_check_tool_missing(monkeypatch):
    import modules.version_checker as checker

    monkeypatch.setattr(checker.shutil, "which", lambda command: None)

    tool = {
        "id": "verilator",
        "name": "Verilator",
        "version_command": ["verilator", "--version"],
        "minimum_major_version": 5
    }

    result = check_tool(tool)

    assert result["installed"] is False


def test_check_tool_compatible(monkeypatch):
    import modules.version_checker as checker

    monkeypatch.setattr(checker.shutil, "which", lambda command: "/usr/bin/verilator")

    class MockResult:
        stdout = "Verilator 5.006"
        stderr = ""
        returncode = 0

    monkeypatch.setattr(
        checker.subprocess,
        "run",
        lambda *args, **kwargs: MockResult()
    )

    tool = {
        "id": "verilator",
        "name": "Verilator",
        "version_command": ["verilator", "--version"],
        "minimum_major_version": 5
    }

    result = check_tool(tool)

    assert result["installed"] is True
    assert result["compatible"] is True


def test_check_tool_incompatible(monkeypatch):
    import modules.version_checker as checker

    monkeypatch.setattr(checker.shutil, "which", lambda command: "/usr/bin/verilator")

    class MockResult:
        stdout = "Verilator 4.228"
        stderr = ""
        returncode = 0

    monkeypatch.setattr(
        checker.subprocess,
        "run",
        lambda *args, **kwargs: MockResult()
    )

    tool = {
        "id": "verilator",
        "name": "Verilator",
        "version_command": ["verilator", "--version"],
        "minimum_major_version": 5
    }

    result = check_tool(tool)

    assert result["installed"] is True
    assert result["compatible"] is False
