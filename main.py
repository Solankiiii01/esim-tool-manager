
import json

from modules.os_detector import detect_os
from modules.package_manager import detect_package_manager
from modules.version_checker import check_tool
from modules.installer import install_tool


def load_tools():
    """Load available tools from the JSON registry."""

    with open("config/tools.json", "r") as file:
        data = json.load(file)

    return data["tools"]


def display_tools(tools):
    """Display all registered tools."""

    print("\nAvailable Tools")
    print("-" * 40)

    for index, tool in enumerate(tools, start=1):
        print(f"{index}. {tool['name']}")
        print(f"   Description: {tool['description']}")


def check_all_tools(tools):
    """Check installation status of all registered tools."""

    print("\nInstalled Tool Status")
    print("-" * 40)

    for tool in tools:
        result = check_tool(tool)

        print(f"\nTool: {tool['name']}")
        print("Installed:", result["installed"])
        print("Version:", result["version"])
        print("Location:", result["path"])
        print("Status:", result["message"])


def install_selected_tool(tools, package_manager):
    """Allow the user to select and install a tool."""

    display_tools(tools)

    try:
        choice = int(input("\nEnter tool number: "))

        if choice < 1 or choice > len(tools):
            print("Invalid tool selection.")
            return

        selected_tool = tools[choice - 1]

        if package_manager is None:
            print("No supported package manager detected.")
            return

        result = install_tool(selected_tool, package_manager)

        print("\nInstallation Result")
        print("-" * 40)

        for key, value in result.items():
            print(f"{key}: {value}")

    except ValueError:
        print("Please enter a valid number.")


def main():
    """Main application controller."""

    os_info = detect_os()
    package_manager = detect_package_manager(os_info)
    tools = load_tools()

    while True:

        print("\n" + "=" * 45)
        print("       eSim AUTOMATED TOOL MANAGER")
        print("=" * 45)

        print("Operating System:", os_info["distribution"])
        print("Package Manager:", package_manager)

        print("\n--------------- MAIN MENU ---------------")
        print("1. View available tools")
        print("2. Check installed tools")
        print("3. Install a tool")
        print("4. Exit")

        choice = input("\nChoose an option: ")

        if choice == "1":
            display_tools(tools)

        elif choice == "2":
            check_all_tools(tools)

        elif choice == "3":
            install_selected_tool(tools, package_manager)

        elif choice == "4":
            print("\nThank you for using eSim Tool Manager!")
            break

        else:
            print("\nInvalid choice. Please try again.")


if __name__ == "__main__":
    main()
