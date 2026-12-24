
import inspect
import time
import threading
import uuid

from agent_tools import (
    open_app,
    open_directory,
    open_url,
    search_web,
    search_youtube,
    system_information,
    storage_information,
    open_settings
)


MAX_STEPS = 15

EXECUTION_LOCK = threading.Lock()

TOOLS = {
    "open_app": open_app,
    "open_folder": open_directory,
    "open_url": open_url,
    "search_web": search_web,
    "search_youtube": search_youtube,
    "system_info": system_information,
    "storage_info": storage_information,
    "open_settings": open_settings
}


def available_tools():

    return [
        {
            "name": name,
            "parameters": str(
                inspect.signature(function)
            )
        }

        for name, function in TOOLS.items()
    ]


def validate_plan(plan):

    if not isinstance(plan, list):
        raise ValueError("Plan must be a list.")

    if not plan:
        raise ValueError("Plan cannot be empty.")

    if len(plan) > MAX_STEPS:
        raise ValueError("Too many actions.")

    for step in plan:

        if not isinstance(step, dict):
            raise ValueError("Invalid action.")

        if set(step) - {"tool", "arguments"}:
            raise ValueError("Unexpected action fields.")

        tool = step.get("tool")

        arguments = step.get("arguments", {})

        if not isinstance(tool, str) or tool not in TOOLS:
            raise ValueError("Unsupported tool.")

        if not isinstance(arguments, dict):
            raise ValueError("Invalid arguments.")

        for value in arguments.values():

            if not isinstance(value, str):
                raise ValueError(
                    "Arguments must be strings."
                )

            if not value.strip() or len(value) > 2048:
                raise ValueError(
                    "Invalid argument length."
                )

        inspect.signature(
            TOOLS[tool]
        ).bind(**arguments)

    return True


def execute_plan(plan):

    task_id = str(uuid.uuid4())

    started = time.monotonic()

    try:

        validate_plan(plan)

    except (ValueError, TypeError) as error:

        return {
            "success": False,
            "task_id": task_id,
            "status": "invalid_plan",
            "error": str(error),
            "steps": []
        }

    if not EXECUTION_LOCK.acquire(blocking=False):

        return {
            "success": False,
            "task_id": task_id,
            "status": "busy",
            "steps": []
        }

    completed = []

    try:

        for index, step in enumerate(plan):

            tool = step["tool"]

            arguments = step.get(
                "arguments", {}
            )

            step_started = time.monotonic()

            try:

                response = TOOLS[tool](
                    **arguments
                )

            except Exception:

                response = {
                    "success": False,
                    "message": "Tool execution failed."
                }

            completed.append({
                "step": index + 1,
                "tool": tool,
                "success": response["success"],
                "message": response["message"],
                "data": response.get("data"),
                "duration_ms": round(
                    (time.monotonic() - step_started)
                    * 1000,
                    2
                )
            })

            if not response["success"]:
                break

        success = (
            len(completed) == len(plan)
            and all(
                step["success"]
                for step in completed
            )
        )

        return {
            "success": success,
            "task_id": task_id,
            "status": (
                "completed"
                if success
                else "failed"
            ),
            "total_steps": len(plan),
            "executed_steps": len(completed),
            "steps": completed,
            "duration_ms": round(
                (time.monotonic() - started) * 1000,
                2
            )
        }

    finally:

        EXECUTION_LOCK.release()
