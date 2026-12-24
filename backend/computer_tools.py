
import os
import platform
import subprocess
import re

from pathlib import Path


SYSTEM = platform.system()

MAC_APPS = {
    "safari": "Safari",
    "chrome": "Google Chrome",
    "calculator": "Calculator",
    "notes": "Notes",
    "finder": "Finder",
    "music": "Music",
    "vs code": "Visual Studio Code",
    "vscode": "Visual Studio Code"
}

WINDOWS_APPS = {
    "calculator": "calc.exe",
    "notepad": "notepad.exe",
    "explorer": "explorer.exe",
    "file explorer": "explorer.exe",
    "paint": "mspaint.exe"
}


def get_system_info():

    return {
        "system": platform.system(),
        "version": platform.release(),
        "architecture": platform.machine(),
        "processor": platform.processor(),
        "python_version": platform.python_version()
    }


def action_result(success, message):

    return {
        "success": success,
        "answer": message if success else None,
        "error": None if success else message,
        "provider": "Sakhi Local",
        "model": "native-computer-tools",
        "category": "computer_control",
        "execution_mode": "local",
        "local_execution": True,
        "council_bypassed": True,
        "usage": {
            "input_tokens": 0,
            "output_tokens": 0,
            "total_tokens": 0
        }
    }


def open_application(name):

    name = name.strip().lower()

    try:

        if SYSTEM == "Darwin":

            app = MAC_APPS.get(name)

            if not app:
                return action_result(
                    False,
                    "Application is not supported yet."
                )

            subprocess.run(
                ["/usr/bin/open", "-a", app],
                check=True,
                timeout=10,
                capture_output=True
            )

        elif SYSTEM == "Windows":

            app = WINDOWS_APPS.get(name)

            if not app:
                return action_result(
                    False,
                    "Application is not supported yet."
                )

            executable = (
                Path(os.environ["SystemRoot"])
                / "System32"
                / app
            )

            subprocess.Popen(
                [str(executable)],
                shell=False
            )

        else:

            return action_result(
                False,
                "Operating system not supported."
            )

        return action_result(
            True,
            f"{name.title()} kholne ki request bhej di hai."
        )

    except (
        OSError,
        KeyError,
        subprocess.SubprocessError
    ):

        return action_result(
            False,
            f"{name.title()} open nahi ho paya."
        )


def find_folder(name):

    name = name.strip().lower()

    home = Path.home()

    standard_folders = {
        "desktop": home / "Desktop",
        "downloads": home / "Downloads",
        "documents": home / "Documents",
        "pictures": home / "Pictures",
        "music": home / "Music"
    }

    if name in standard_folders:

        folder = standard_folders[name]

        return folder if folder.is_dir() else None

    desktop = home / "Desktop"

    if not desktop.is_dir():
        return None

    try:

        for folder in desktop.iterdir():

            if (
                folder.is_dir()
                and not folder.is_symlink()
                and folder.name.lower() == name
            ):
                return folder

    except OSError:

        return None

    return None


def open_folder(name):

    folder = find_folder(name)

    if folder is None:

        return action_result(
            False,
            f"Folder '{name}' nahi mila."
        )

    try:

        if SYSTEM == "Darwin":

            subprocess.run(
                ["/usr/bin/open", str(folder)],
                check=True,
                timeout=10,
                capture_output=True
            )

        elif SYSTEM == "Windows":

            os.startfile(str(folder))

        else:

            return action_result(
                False,
                "Operating system not supported."
            )

        return action_result(
            True,
            f"{folder.name} folder kholne ki request bhej di hai."
        )

    except (
        OSError,
        subprocess.SubprocessError
    ):

        return action_result(
            False,
            "Folder open nahi ho paya."
        )


def detect_computer_intent(message):

    text = message.lower().strip()

    text = re.sub(r"[!?.,]+$", "", text)

    text = re.sub(
        r"^sakhi[,\s]+",
        "",
        text
    ).strip()

    if text in (
        "system info",
        "system information",
        "which os am i using",
        "mera os konsa hai",
        "mera system bata"
    ):

        return {
            "action": "system_info"
        }

    patterns = [
        r"open (?:the )?(.+?) folder",
        r"(.+?) folder (?:kholo|khol|open karo)",
        r"desktop ka (.+?) folder kholo"
    ]

    for pattern in patterns:

        match = re.fullmatch(pattern, text)

        if match:

            name = match.group(1)

            name = re.sub(
                r"^desktop ka ",
                "",
                name
            )

            return {
                "action": "open_folder",
                "target": name
            }

    patterns = [
        r"open (.+)",
        r"launch (.+)",
        r"(.+?) (?:kholo|khol|open karo|chalao)"
    ]

    for pattern in patterns:

        match = re.fullmatch(pattern, text)

        if match:

            target = match.group(1)

            if target in (
                "desktop",
                "downloads",
                "documents",
                "pictures"
            ):

                return {
                    "action": "open_folder",
                    "target": target
                }

            if (
                target in MAC_APPS
                or target in WINDOWS_APPS
            ):

                return {
                    "action": "open_application",
                    "target": target
                }

    return None


def try_computer_action(message):

    intent = detect_computer_intent(message)

    if intent is None:
        return None

    action = intent["action"]

    if action == "system_info":

        info = get_system_info()

        system_name = (
            "macOS"
            if info["system"] == "Darwin"
            else info["system"]
        )

        answer = (
            f"Tum **{system_name}** use kar rahe ho.\n\n"
            f"- Architecture: {info['architecture']}\n"
            f"- Kernel release: {info['version']}\n"
            f"- Python: {info['python_version']}"
        )

        return action_result(True, answer)

    if action == "open_application":

        return open_application(
            intent["target"]
        )

    if action == "open_folder":

        return open_folder(
            intent["target"]
        )

    return None
