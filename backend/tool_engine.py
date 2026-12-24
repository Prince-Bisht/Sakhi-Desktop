
import re

from computer_tools import (
    SYSTEM,
    try_computer_action
)


APP_ALIASES = {
    "browser": (
        "safari"
        if SYSTEM == "Darwin"
        else "explorer"
    ),
    "calc": "calculator",
    "google chrome": "chrome",
    "visual studio code": "vs code",
    "file manager": (
        "finder"
        if SYSTEM == "Darwin"
        else "explorer"
    )
}


def normalize_command(message):

    text = message.lower().strip()

    text = re.sub(
        r"^(?:hey\s+)?sakhi[,\s]+",
        "",
        text
    )

    text = re.sub(
        r"^(?:bhai|please|yaar)[,\s]+",
        "",
        text
    )

    text = re.sub(r"[!?.,]+$", "", text)

    text = re.sub(
        r"\s+(?:please|yaar|bhai)$",
        "",
        text
    )

    text = re.sub(
        r"\b(?:khol de|khol do|kholdo|kholde|"
        r"chala de|chala do|open kar de|"
        r"open kar do|open kr|open kar|"
        r"kholna)\b",
        "kholo",
        text
    )

    text = re.sub(
        r"^(?:mera|mere)\s+",
        "",
        text
    )

    text = re.sub(
        r"\bwala folder\b",
        "folder",
        text
    )

    return " ".join(text.split())


def execute_tool(message):

    text = normalize_command(message)

    # Avoid treating explanations as commands.
    if re.search(
        r"\b(?:kaise|why|how|explain|agar|if)\b",
        text
    ):
        return None

    # Resolve application aliases.
    for alias, target in APP_ALIASES.items():

        if text == f"{alias} kholo":

            text = f"{target} kholo"
            break

        if text == f"open {alias}":

            text = f"open {target}"
            break

    result = try_computer_action(text)

    if result is None:
        return None

    result["tool_executed"] = True

    result["execution_mode"] = "local"

    return result
