
import builtins


def test_iverilog_generic_installation_blocked():
    from modules.installer import install_tool

    tool = {
        "id": "iverilog",
        "name": "Icarus Verilog",
        "package_managers": {"apt": None}
    }

    result = install_tool(tool, "apt")

    assert result["success"] is False
    assert "libvvp" in result["message"]


def test_nghdl_missing_installer_script(monkeypatch):
    from modules.installer import install_tool

    monkeypatch.setenv(
        "ESIM_NGHDL_INSTALLER",
        "/tmp/nonexistent/install-nghdl.sh"
    )

    tool = {
        "id": "ngspice",
        "name": "NGHDL Simulator",
        "package_managers": {"apt": None}
    }

    result = install_tool(tool, "apt")

    assert result["success"] is False
    assert "not found" in result["message"]


def test_installation_cancelled_by_user(monkeypatch):
    import modules.installer as installer

    monkeypatch.setattr(
        installer,
        "check_tool",
        lambda tool: {"installed": False}
    )

    monkeypatch.setattr(
        builtins,
        "input",
        lambda prompt: "no"
    )

    tool = {
        "id": "verilator",
        "name": "Verilator",
        "package_managers": {"apt": "verilator"}
    }

    result = installer.install_tool(tool, "apt")

    assert result["success"] is False
    assert "cancelled" in result["message"].lower()


def test_unsupported_package_manager(monkeypatch):
    import modules.installer as installer

    monkeypatch.setattr(
        installer,
        "check_tool",
        lambda tool: {"installed": False}
    )

    monkeypatch.setattr(
        builtins,
        "input",
        lambda prompt: "yes"
    )

    tool = {
        "id": "verilator",
        "name": "Verilator",
        "package_managers": {"snap": "verilator"}
    }

    result = installer.install_tool(tool, "snap")

    assert result["success"] is False
    assert "unsupported package manager" in result["message"].lower()
