
import tempfile
import os
import shutil
import subprocess
import re


def extract_major_version(version_output):
    """
    Extract the major version number from version output.
    Example: 'Verilator 5.006' returns 5.
    """

    match = re.search(r"\b(\d+)(?:\.\d+)*\b", version_output)

    if match:
        return int(match.group(1))

    return None
####################

def check_ghdl_backend():
    """
    Check whether GHDL uses a supported backend
    and can compile and elaborate a simple VHDL program.
    """

    executable_path = shutil.which("ghdl")

    if executable_path is None:
        return {
            "installed": False,
            "backend": None,
            "usable": False,
            "message": "GHDL is not installed."
        }

    try:
        result = subprocess.run(
            ["ghdl", "--version"],
            capture_output=True,
            text=True,
            timeout=10
        )

        output = result.stdout + result.stderr

        if result.returncode != 0:
            return {
                "installed": True,
                "backend": None,
                "usable": False,
                "message": "Could not determine GHDL backend."
            }

        if "mcode" in output.lower():
            return {
                "installed": True,
                "backend": "mcode",
                "usable": False,
                "message": "Unsupported backend. eSim requires LLVM or GCC."
            }

        # Create a temporary VHDL file
        with tempfile.TemporaryDirectory() as temp_dir:

            vhdl_code = (
                "entity t is end t;\n"
                "architecture a of t is begin end a;\n"
            )

            file_path = os.path.join(temp_dir, "t.vhdl")

            with open(file_path, "w") as file:
                file.write(vhdl_code)

            # Compile the VHDL file
            compile_result = subprocess.run(
                ["ghdl", "-a", "t.vhdl"],
                cwd=temp_dir,
                capture_output=True,
                text=True,
                timeout=15
            )

            if compile_result.returncode != 0:
                return {
                    "installed": True,
                    "backend": "non-mcode",
                    "usable": False,
                    "message": "GHDL compilation failed."
                }

            # Elaborate the design
            elaborate_result = subprocess.run(
                ["ghdl", "-e", "t"],
                cwd=temp_dir,
                capture_output=True,
                text=True,
                timeout=15
            )

            if elaborate_result.returncode != 0:
                return {
                    "installed": True,
                    "backend": "non-mcode",
                    "usable": False,
                    "message": "GHDL elaboration failed."
                }

        return {
            "installed": True,
            "backend": "non-mcode",
            "usable": True,
            "message": "GHDL passed the compile and elaboration tests."
        }

    except subprocess.TimeoutExpired:
        return {
            "installed": True,
            "backend": None,
            "usable": False,
            "message": "GHDL validation timed out."
        }

    except OSError as error:
        return {
            "installed": True,
            "backend": None,
            "usable": False,
            "message": f"GHDL validation failed: {error}"
        }
#############################

def check_tool(tool):
    """
    Check whether a tool is installed and whether it meets
    its configured minimum major version requirement.
    """

    tool_id = tool["id"]
    version_command = tool["version_command"]
    minimum_major = tool.get("minimum_major_version")

    # Check whether the executable exists
    executable_path = shutil.which(version_command[0])

    if executable_path is None:
        return {
            "tool": tool_id,
            "installed": False,
            "version": None,
            "path": None,
            "compatible": False,
            "message": "Tool is not installed."
        }

    # Execute the version command
    try:
        result = subprocess.run(
            version_command,
            capture_output=True,
            text=True,
            timeout=10,
            check=False
        )

        output = result.stdout.strip() or result.stderr.strip()

        if result.returncode != 0 or not output:
            return {
                "tool": tool_id,
                "installed": True,
                "version": None,
                "path": executable_path,
                "compatible": None,
                "message": "Installed, but version could not be determined."
            }

        # Check minimum major version if configured
        if minimum_major is not None:
            detected_major = extract_major_version(output)

            if detected_major is None:
                return {
                    "tool": tool_id,
                    "installed": True,
                    "version": output,
                    "path": executable_path,
                    "compatible": None,
                    "message": "Version detected, but compatibility could not be verified."
                }

            if detected_major < minimum_major:
                return {
                    "tool": tool_id,
                    "installed": True,
                    "version": output,
                    "path": executable_path,
                    "compatible": False,
                    "message": f"Version too old. Requires major version {minimum_major} or newer."
                }

        return {
            "tool": tool_id,
            "installed": True,
            "version": output,
            "path": executable_path,
            "compatible": True,
            "message": "Tool is installed and meets the configured version requirement."
        }

    except subprocess.TimeoutExpired:
        return {
            "tool": tool_id,
            "installed": True,
            "version": None,
            "path": executable_path,
            "compatible": None,
            "message": "Version command timed out."
        }

    except OSError as error:
        return {
            "tool": tool_id,
            "installed": True,
            "version": None,
            "path": executable_path,
            "compatible": None,
            "message": f"Could not execute version command: {error}"
        }
