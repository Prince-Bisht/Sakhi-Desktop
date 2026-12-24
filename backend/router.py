
import re
import time
import sqlite3

from config import PROVIDERS
from providers import generate_response
from usage import record_usage


ACTIVE_PROVIDERS = (
    "gemini",
    "nvidia",
    "openai"
)


TASK_KEYWORDS = {
    "coding": (
        "code", "python", "java", "c++",
        "javascript", "program", "debug",
        "algorithm", "function", "html",
        "css", "typescript", "rust",
        "coding", "programming"
    ),

    "mathematics": (
        "calculate", "equation", "math",
        "integral", "derivative", "matrix",
        "probability", "algebra", "solve",
        "calculation", "percentage"
    ),

    "reasoning": (
        "analyze", "analyse", "compare",
        "strategy", "reasoning", "evaluate",
        "decision", "architecture", "plan",
        "analysis"
    )
}


PRIORITIES = {
    "general": (
        "gemini", "nvidia", "openai"
    ),

    "coding": (
        "nvidia", "openai", "gemini"
    ),

    "mathematics": (
        "openai", "nvidia", "gemini"
    ),

    "reasoning": (
        "openai", "nvidia", "gemini"
    )
}


def classify_task(message: str) -> str:

    text = message.lower()

    scores = {}

    for category, keywords in TASK_KEYWORDS.items():

        scores[category] = sum(
            1
            for keyword in keywords
            if re.search(
                r"(?<!\w)" + re.escape(keyword) + r"(?!\w)",
                text
            )
        )

    if re.search(r"\d+\s*[+\-*/]\s*\d+", text):
        scores["mathematics"] += 1

    best_category = max(
        scores,
        key=scores.get
    )

    if scores[best_category] == 0:
        return "general"

    return best_category


def get_available_providers(category: str) -> list:

    priority = PRIORITIES.get(
        category,
        PRIORITIES["general"]
    )

    return [
        provider_id
        for provider_id in priority
        if provider_id in ACTIVE_PROVIDERS
        and PROVIDERS[provider_id].configured
    ]


def route_request(message: str) -> dict:

    message = message.strip()

    if not message:
        return {
            "success": False,
            "error": "Message cannot be empty",
            "verified": False
        }

    category = classify_task(message)

    available = get_available_providers(category)

    attempts = []

    for provider_id in available:

        # Start measuring response time
        start_time = time.perf_counter()

        # Generate AI response
        result = generate_response(
            provider_id,
            message
        )

        # Calculate latency in milliseconds
        latency_ms = (
            time.perf_counter() - start_time
        ) * 1000

        # Save API usage in SQLite
        usage_recorded = False

        try:

            record_usage(
                provider_id=provider_id,
                model=PROVIDERS[provider_id].model,
                category=category,
                result=result,
                latency_ms=latency_ms
            )

            usage_recorded = True

        except (sqlite3.Error, OSError):

            usage_recorded = False

        # Store attempt details
        attempts.append({
            "provider": provider_id,
            "success": result.get("success", False),
            "http_status": result.get("http_status"),
            "error": result.get("error"),
            "usage": result.get("usage"),
            "latency_ms": round(latency_ms, 2),
            "usage_recorded": usage_recorded
        })

        # Return successful response
        if result.get("success"):

            result["category"] = category

            result["attempts"] = attempts

            result["fallback_used"] = (
                len(attempts) > 1
            )

            result["latency_ms"] = round(
                latency_ms,
                2
            )

            result["usage_recorded"] = usage_recorded

            result["verified"] = False

            return result

    # All providers failed
    return {
        "success": False,
        "category": category,
        "error": "No available provider succeeded",
        "attempts": attempts,
        "verified": False
    }
