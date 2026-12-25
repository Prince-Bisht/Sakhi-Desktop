import json
import subprocess
import time

from AppKit import NSWorkspace, NSRunningApplication

from native_agent import run_native_agent
import sys
import threading
from pathlib import Path

from permissions import (
    native_ui_allowed,
    save_native_ui_permission
)


def confirm_dialog(message):

    script = """
    on run argv
        display dialog (item 1 of argv) ¬
            with title "Sakhi Computer Agent" ¬
            buttons {"Cancel", "Allow"} ¬
            default button "Cancel" ¬
            cancel button "Cancel" ¬
            giving up after 30
        return button returned of result
    end run
    """

    try:
        response = subprocess.run(
            [
                "/usr/bin/osascript",
                "-e",
                script,
                message
            ],
            capture_output=True,
            text=True,
            timeout=35
        )

        return (
            response.returncode == 0
            and response.stdout.strip() == "Allow"
        )

    except (OSError, subprocess.SubprocessError):
        return False


def restore_focus(application):

    if not application:
        return False

    try:
        pid = int(application["pid"])

        app = (
            NSRunningApplication
            .runningApplicationWithProcessIdentifier_(pid)
        )

        if app is None:
            return False

        if str(app.bundleIdentifier() or "") != application["bundle_id"]:
            return False

        app.activateWithOptions_(0)

        for _ in range(30):

            current = (
                NSWorkspace.sharedWorkspace()
                .frontmostApplication()
            )

            if (
                current
                and int(current.processIdentifier()) == pid
            ):
                time.sleep(0.3)
                return True

            time.sleep(0.1)

    except Exception:
        return False

    return False


def approve_action(decision):

    if decision.get("status") == "verify_completion":

        return confirm_dialog(
            "Verify task result:\n\n"
            + str(decision.get("message", ""))
        )

    tool = decision.get("tool")

    if tool in ("launch_application", "wait"):
        return True

    application = decision.get("application") or {}
    element = decision.get("element") or {}
    arguments = decision.get("arguments") or {}

    if not application:
        return False

    label = str(
        element.get("title")
        or element.get("description")
        or ""
    ).strip()

    # Locally verified low-risk numeric input.
    # This is an authorization rule, not an AI workflow.

    if (
        tool == "press_element"
        and application.get("bundle_id")
        == "com.apple.calculator"
        and element.get("role") == "AXButton"
        and element.get("enabled") is True
        and label in "0123456789"
        and len(label) == 1
    ):
        return True

    approved = confirm_dialog(
        "Application: "
        + application.get("name", "Unknown")
        + "\n\nAction: "
        + str(tool)
        + "\n\nElement: "
        + label
        + "\n\nArguments: "
        + json.dumps(arguments, ensure_ascii=False)
    )

    if not approved:
        return False

    return restore_focus(application)


def run_chat_agent_local(goal):

    if not native_ui_allowed():

        consent = confirm_dialog(
            "Allow Sakhi to process accessible UI data "
            "using Gemini, NVIDIA and OpenAI?\n\n"
            "Interface labels and visible text may "
            "be transmitted for AI planning.\n\n"
            "This preference will be saved locally "
            "for future computer tasks.\n\n"
            "Close sensitive information before continuing."
        )

        if not consent:
            return {
                "success": True,
                "answer": "Computer task permission denied.",
                "task_completed": False,
                "execution_mode": "agent",
                "council_bypassed": True
            }

        save_native_ui_permission(True)

    result = run_native_agent(
        goal=goal,
        approve_action=approve_action
    )

    completed = result.get("success", False)

    message = (
        result.get("message")
        or "Unknown execution error."
    )

    answer = message

    if not completed:

        answer = (
            f"Task incomplete: {message}\n\n"
            f"Status: {result.get('status', 'unknown')}"
        )

        steps = result.get("steps", [])

        if steps:

            last = steps[-1]

            answer += (
                "\n\nLast action: "
                + str(last.get("tool", "Unknown"))
                + "\nResult: "
                + str(last.get("message", "Unknown"))
            )

    return {
        "success": True,
        "answer": answer,
        "provider": "Sakhi Native Agent",
        "model": "accessibility-first",
        "category": "computer_control",
        "execution_mode": "agent",
        "task_completed": completed,
        "council_bypassed": True,
        "agent_result": result,
        "usage": {
            "input_tokens": None,
            "output_tokens": None,
            "total_tokens": result.get("total_tokens")
        }
    }
# Serialize desktop tasks in this backend process.
_WORKER_LOCK = threading.Lock()


def run_chat_agent(goal):
    # The desktop server dispatches chat on its main thread.
    if threading.current_thread() is not threading.main_thread():
        return _worker_failure("Computer tasks require the backend main thread.", "blocked")
    if not _WORKER_LOCK.acquire(blocking=False):
        return _worker_failure("Another computer task is running.", "busy")
    try:
        from accessibility_engine import accessibility_ready
        if not accessibility_ready():
            return _worker_failure("Accessibility permission unavailable in the backend process. Start from the authorized Terminal and check macOS Privacy & Security > Accessibility.", "permission_required")
        return run_chat_agent_local(goal)
    finally:
        _WORKER_LOCK.release()


def _worker_failure(message, status="failed"):
    return {
        "success": True,
        "answer": f"Task incomplete: {message}",
        "task_completed": False,
        "execution_mode": "agent",
        "council_bypassed": True,
        "agent_result": {"success": False, "status": status, "message": message},
        "usage": {"input_tokens": None, "output_tokens": None, "total_tokens": None}
    }
