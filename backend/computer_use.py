
import base64
import io
import platform
import subprocess
import threading
import time

from pathlib import Path

import mss
import pyautogui

from PIL import Image


pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.3

SYSTEM = platform.system()

CONTROL_LOCK = threading.RLock()
STOP_EVENT = threading.Event()


def result(success, message, data=None):
    return {
        "success": success,
        "message": message,
        "data": data
    }


def stop_execution():
    STOP_EVENT.set()


def reset_execution():
    STOP_EVENT.clear()


def check_execution():

    if STOP_EVENT.is_set():
        raise RuntimeError("Execution stopped.")

    pyautogui.failSafeCheck()


def screen_size():

    width, height = pyautogui.size()

    return result(
        True,
        "Screen dimensions retrieved.",
        {
            "width": width,
            "height": height
        }
    )


def observe_screen():

    with CONTROL_LOCK:

        check_execution()

        try:

            with mss.mss() as capture:

                monitor = capture.monitors[1]

                screenshot = capture.grab(monitor)

                image = Image.frombytes(
                    "RGB",
                    screenshot.size,
                    screenshot.rgb
                )

            original_width, original_height = image.size

            image.thumbnail((1600, 1200))

            buffer = io.BytesIO()

            image.save(
                buffer,
                format="JPEG",
                quality=80
            )

            encoded = base64.b64encode(
                buffer.getvalue()
            ).decode("ascii")

            return result(
                True,
                "Screen captured.",
                {
                    "image": encoded,
                    "mime_type": "image/jpeg",
                    "width": image.width,
                    "height": image.height,
                    "original_width": original_width,
                    "original_height": original_height
                }
            )

        except Exception:

            return result(
                False,
                "Screen capture failed. Check permissions."
            )


def validate_coordinates(x, y):

    if type(x) is not int or type(y) is not int:
        raise ValueError("Coordinates must be integers.")

    width, height = pyautogui.size()

    if not (0 <= x < width and 0 <= y < height):
        raise ValueError("Coordinates outside screen.")

    if x < 5 and y < 5:
        raise ValueError("Failsafe corner reserved.")


def move_mouse(x, y):

    with CONTROL_LOCK:

        check_execution()

        validate_coordinates(x, y)

        pyautogui.moveTo(
            x,
            y,
            duration=0.3
        )

        return result(
            True,
            "Mouse moved."
        )


def click(x, y, button="left"):

    with CONTROL_LOCK:

        check_execution()

        validate_coordinates(x, y)

        if button not in ("left", "right"):
            raise ValueError("Invalid mouse button.")

        pyautogui.click(
            x=x,
            y=y,
            button=button
        )

        return result(
            True,
            "Click performed."
        )


def double_click(x, y):

    with CONTROL_LOCK:

        check_execution()

        validate_coordinates(x, y)

        pyautogui.doubleClick(
            x=x,
            y=y,
            interval=0.15
        )

        return result(
            True,
            "Double click performed."
        )


def type_text(text):

    with CONTROL_LOCK:

        check_execution()

        if not isinstance(text, str):
            raise ValueError("Text must be a string.")

        if len(text) > 2000:
            raise ValueError("Text is too long.")

        if not text.isascii():
            return result(
                False,
                "Unicode typing is not supported yet."
            )

        if any(ord(char) < 32 for char in text):
            return result(
                False,
                "Control characters are not allowed."
            )

        for char in text:

            check_execution()

            pyautogui.write(
                char,
                interval=0.02
            )

        return result(
            True,
            "Text typed."
        )


def press_key(key):

    with CONTROL_LOCK:

        check_execution()

        if key not in pyautogui.KEYBOARD_KEYS:
            raise ValueError("Unsupported key.")

        pyautogui.press(key)

        return result(
            True,
            "Key pressed."
        )


def keyboard_shortcut(keys):

    with CONTROL_LOCK:

        check_execution()

        if not isinstance(keys, list):
            raise ValueError("Keys must be a list.")

        if not 1 <= len(keys) <= 3:
            raise ValueError("Invalid shortcut length.")

        if any(
            key not in pyautogui.KEYBOARD_KEYS
            for key in keys
        ):
            raise ValueError("Unsupported shortcut.")

        pyautogui.hotkey(*keys)

        return result(
            True,
            "Keyboard shortcut performed."
        )


def scroll(amount):

    with CONTROL_LOCK:

        check_execution()

        if type(amount) is not int:
            raise ValueError("Scroll must be an integer.")

        if not -15 <= amount <= 15:
            raise ValueError("Scroll limit exceeded.")

        pyautogui.scroll(amount)

        return result(
            True,
            "Screen scrolled."
        )


def discover_applications():

    applications = []

    if SYSTEM == "Darwin":

        directories = [
            Path("/Applications"),
            Path("/System/Applications"),
            Path("/System/Applications/Utilities"),
            Path.home() / "Applications"
        ]

        for directory in directories:

            if not directory.is_dir():
                continue

            for app in directory.glob("*.app"):

                applications.append({
                    "name": app.stem,
                    "path": str(app)
                })

    return applications


def launch_application(name):

    with CONTROL_LOCK:

        check_execution()

        applications = discover_applications()

        matches = [
            app for app in applications
            if app["name"].casefold()
            == name.strip().casefold()
        ]

        if len(matches) != 1:

            return result(
                False,
                "Application not found or ambiguous."
            )

        try:

            subprocess.run(
                [
                    "/usr/bin/open",
                    "-a",
                    matches[0]["path"]
                ],
                check=True,
                timeout=10,
                capture_output=True
            )

            return result(
                True,
                "Application launch requested."
            )

        except (
            OSError,
            subprocess.SubprocessError
        ):

            return result(
                False,
                "Application launch failed."
            )


def wait(seconds=1):

    if not 0 <= seconds <= 5:
        raise ValueError("Invalid wait duration.")

    if STOP_EVENT.wait(seconds):
        return result(False, "Execution stopped.")

    return result(True, "Wait completed.")
