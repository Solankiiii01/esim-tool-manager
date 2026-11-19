
import shutil
import subprocess


def check_tool(tool):
    """
    Check whether a tool is installed and retrieve its version.
    """

    tool_id = tool["id"]
    version_command = tool["version_command"]

    # Check whether the executable exists
    executable_path = shutil.which(version_command[0])

    if executable_path is None:
        return {
            "tool": tool_id,
            "installed": False,
            "version": None,
            "path": None,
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

        if result.returncode == 0 and output:
            return {
                "tool": tool_id,
                "installed": True,
                "version": output,
                "path": executable_path,
                "message": "Tool is installed."
            }

        return {
            "tool": tool_id,
            "installed": True,
            "version": None,
            "path": executable_path,
            "message": "Installed, but version could not be determined."
        }

    except subprocess.TimeoutExpired:
        return {
            "tool": tool_id,
            "installed": True,
            "version": None,
            "path": executable_path,
            "message": "Version command timed out."
        }

    except OSError as error:
        return {
            "tool": tool_id,
            "installed": True,
            "version": None,
            "path": executable_path,
            "message": f"Could not execute version command: {error}"
        }
