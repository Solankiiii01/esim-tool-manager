import json

from modules.os_detector import detect_os
from modules.package_manager import detect_package_manager
from modules.version_checker import check_tool, check_ghdl_backend
from modules.dependency_checker import (
    check_iverilog,
    check_nghdl_simulator
)
from modules.installer import install_tool
from modules.update_checker import check_for_update


def load_tools():
    with open("config/tools.json", "r") as file:
        return json.load(file)["tools"]


def display_tools(tools):
    print("\\nAvailable tools:")

    for index, tool in enumerate(tools, start=1):
        print(f"{index}. {tool['name']} - {tool['description']}")


def get_tool_status(tool):
    """Run the appropriate compatibility check for each tool."""

    tool_id = tool["id"]

    if tool_id == "ghdl":
        result = check_ghdl_backend()

        if result["usable"]:
            status = "Compatible"
        elif result["installed"]:
            status = "Incompatible"
        else:
            status = "Not installed"

        return {
            "installed": result["installed"],
            "version": result.get("version"),
            "status": status,
            "message": result["message"]
        }

    if tool_id == "iverilog":
        result = check_iverilog()

        if result["compatible"]:
            status = "Compatible"
        elif result["installed"]:
            status = "Incomplete"
        else:
            status = "Not installed"

        return {
            "installed": result["installed"],
            "version": result.get("version"),
            "status": status,
            "message": result["message"]
        }

    if tool_id == "ngspice":
        result = check_nghdl_simulator()

        if result["compatible"]:
            status = "Compatible"
        elif result["installed"]:
            status = "Incomplete"
        else:
            status = "Not installed"

        return {
            "installed": result["installed"],
            "version": result.get("version"),
            "status": status,
            "message": result["message"]
        }

    result = check_tool(tool)

    if not result["installed"]:
        status = "Not installed"
    elif result.get("compatible") is False:
        status = "Incompatible"
    else:
        status = "Installed"

    return {
        "installed": result["installed"],
        "version": result.get("version"),
        "status": status,
        "message": result["message"]
    }


def check_all_tools(tools):
    print("\\nChecking installed tools...")

    for tool in tools:
        result = get_tool_status(tool)

        print(f"\\n{tool['name']}")
        print(f"Installed: {result['installed']}")
        print(f"Version: {result['version']}")
        print(f"Status: {result['status']}")
        print(f"Details: {result['message']}")


def install_selected_tool(tools, package_manager):
    display_tools(tools)

    try:
        choice = int(input("\\nEnter tool number to install: "))

        if choice < 1 or choice > len(tools):
            print("Invalid tool selection.")
            return

        tool = tools[choice - 1]

        # install_tool accepts exactly two arguments.
        result = install_tool(tool, package_manager)

        print("\\nInstallation result:")
        print(f"Success: {result['success']}")
        print(f"Message: {result['message']}")

        if "backend" in result:
            print(f"Backend: {result['backend']}")

        if "version" in result:
            print(f"Version: {result['version']}")

    except ValueError:
        print("Invalid selection.")


def check_all_updates(tools, package_manager):
    print("\\nChecking for tool updates...")

    for tool in tools:
        result = check_for_update(tool, package_manager)

        print(f"\\n{tool['name']}")
        print(f"Supported: {result['supported']}")
        print(f"Installed version: {result['installed_version']}")
        print(f"Available version: {result['available_version']}")
        print(f"Update available: {result['update_available']}")
        print(f"Message: {result['message']}")


def main():
    tools = load_tools()
    os_info = detect_os()
    package_manager = detect_package_manager(os_info)

    print("================================")
    print("       eSim Tool Manager")
    print("================================")

    print(f"Operating system: {os_info}")

    while True:
        print("\\n1. View available tools")
        print("2. Check installed tools")
        print("3. Install a tool")
        print("4. Check for tool updates")
        print("5. Exit")

        choice = input("\\nEnter your choice: ")

        if choice == "1":
            display_tools(tools)

        elif choice == "2":
            check_all_tools(tools)

        elif choice == "3":
            install_selected_tool(tools, package_manager)

        elif choice == "4":
            check_all_updates(tools, package_manager)

        elif choice == "5":
            print("Exiting eSim Tool Manager.")
            break

        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
