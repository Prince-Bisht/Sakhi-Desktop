
import platform
import shutil
import subprocess
import webbrowser

from pathlib import Path
from urllib.parse import urlencode, urlparse

from computer_tools import (
    open_application,
    open_folder,
    get_system_info
)


def result(success, message, data=None):
    return {
        "success": success,
        "message": message,
        "data": data
    }


def open_app(target):
    response = open_application(target)

    return result(
        response["success"],
        response.get("answer")
        or response.get("error")
    )


def open_directory(target):
    response = open_folder(target)

    return result(
        response["success"],
        response.get("answer")
        or response.get("error")
    )


def open_url(url, browser="default"):

    try:
        parsed = urlparse(url)

        if (
            parsed.scheme not in ("http", "https")
            or not parsed.hostname
            or parsed.username
            or parsed.password
        ):
            return result(False, "Invalid website URL.")

        if browser.lower() == "safari":

            if platform.system() != "Darwin":
                return result(
                    False,
                    "Safari is not supported on this OS."
                )

            subprocess.run(
                ["/usr/bin/open", "-a", "Safari", url],
                check=True,
                timeout=10,
                capture_output=True
            )

            opened = True

        elif browser == "default":

            opened = webbrowser.open(url)

        else:

            return result(
                False,
                "Unsupported browser."
            )

        return result(
            opened,
            "Browser launch requested."
            if opened
            else "Browser launch failed.",
            {"url": url}
        )

    except (ValueError, OSError, subprocess.SubprocessError):
        return result(False, "Unable to open website.")


def search_web(query, browser="default"):

    url = (
        "https://www.google.com/search?"
        + urlencode({"q": query})
    )

    return open_url(url, browser)


def search_youtube(query, browser="default"):

    url = (
        "https://www.youtube.com/results?"
        + urlencode({"search_query": query})
    )

    return open_url(url, browser)


def system_information():

    info = get_system_info()

    return result(
        True,
        "System information retrieved.",
        info
    )


def storage_information():

    disk = shutil.disk_usage(Path.home())

    return result(
        True,
        "Storage information retrieved.",
        {
            "total_gb": round(disk.total / 10**9, 2),
            "used_gb": round(disk.used / 10**9, 2),
            "free_gb": round(disk.free / 10**9, 2)
        }
    )


def open_settings(section="general"):

    mac_sections = {
        "general": (
            "x-apple.systempreferences:"
            "com.apple.systempreferences.GeneralSettings"
        ),
        "about": (
            "x-apple.systempreferences:"
            "com.apple.SystemProfiler.AboutExtension"
        ),
        "software_update": (
            "x-apple.systempreferences:"
            "com.apple.Software-Update-Settings.extension"
        ),
        "battery": (
            "x-apple.systempreferences:"
            "com.apple.Battery-Settings.extension"
        )
    }

    windows_sections = {
        "general": "ms-settings:",
        "about": "ms-settings:about",
        "software_update": "ms-settings:windowsupdate",
        "battery": "ms-settings:batterysaver"
    }

    system = platform.system()

    try:

        if system == "Darwin":

            target = mac_sections.get(section)

            if not target:
                return result(
                    False,
                    "Unsupported settings section."
                )

            subprocess.run(
                ["/usr/bin/open", target],
                check=True,
                timeout=10,
                capture_output=True
            )

        elif system == "Windows":

            import os

            target = windows_sections.get(section)

            if not target:
                return result(
                    False,
                    "Unsupported settings section."
                )

            os.startfile(target)

        else:

            return result(
                False,
                "Unsupported operating system."
            )

        return result(
            True,
            f"Settings launch requested: {section}."
        )

    except (OSError, subprocess.SubprocessError):

        return result(
            False,
            "Unable to open settings."
        )
