
from unittest.mock import patch, mock_open
from modules.os_detector import detect_os
from modules.package_manager import detect_package_manager


# ---------- OS DETECTION TESTS ----------

@patch("modules.os_detector.platform.machine", return_value="x86_64")
@patch("modules.os_detector.platform.system", return_value="Linux")
@patch("modules.os_detector.os.path.exists", return_value=True)
@patch(
    "builtins.open",
    mock_open(read_data='NAME="Ubuntu"\nPRETTY_NAME="Ubuntu 24.04 LTS"\n')
)
def test_detect_linux_distribution(*args):
    result = detect_os()

    assert result["system"] == "Linux"
    assert result["distribution"] == "Ubuntu 24.04 LTS"
    assert result["architecture"] == "x86_64"


@patch("modules.os_detector.platform.machine", return_value="arm64")
@patch("modules.os_detector.platform.system", return_value="Darwin")
def test_detect_macos(*args):
    result = detect_os()

    assert result["system"] == "macOS"
    assert result["distribution"] == "macOS"
    assert result["architecture"] == "arm64"


@patch("modules.os_detector.platform.machine", return_value="AMD64")
@patch("modules.os_detector.platform.version", return_value="Windows Version")
@patch("modules.os_detector.platform.system", return_value="Windows")
def test_detect_windows(*args):
    result = detect_os()

    assert result["system"] == "Windows"
    assert result["distribution"] == "Windows Version"
    assert result["architecture"] == "AMD64"


@patch("modules.os_detector.platform.machine", return_value="x86_64")
@patch("modules.os_detector.platform.system", return_value="FreeBSD")
def test_detect_unknown_os(*args):
    result = detect_os()

    assert result["system"] == "FreeBSD"
    assert result["distribution"] == "Unknown"


# ---------- PACKAGE MANAGER TESTS ----------

@patch("modules.package_manager.shutil.which", return_value="/usr/bin/apt-get")
def test_detect_apt(*args):
    assert detect_package_manager({"system": "Linux"}) == "apt"


@patch("modules.package_manager.shutil.which", return_value=None)
def test_detect_missing_linux_package_manager(*args):
    assert detect_package_manager({"system": "Linux"}) is None


@patch("modules.package_manager.shutil.which", return_value="/opt/homebrew/bin/brew")
def test_detect_brew(*args):
    assert detect_package_manager({"system": "macOS"}) == "brew"


@patch("modules.package_manager.shutil.which", return_value="/usr/bin/winget")
def test_detect_winget(*args):
    assert detect_package_manager({"system": "Windows"}) == "winget"


def test_detect_unsupported_package_manager():
    assert detect_package_manager({"system": "FreeBSD"}) is None
