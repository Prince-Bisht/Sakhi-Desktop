
import re

from config import PROVIDERS
from providers import generate_response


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
            "error": "Message cannot be empty"
        }

    category = classify_task(message)

    available = get_available_providers(category)

    attempts = []

    for provider_id in available:

        result = generate_response(
            provider_id,
            message
        )

        attempts.append({
            "provider": provider_id,
            "success": result.get("success", False),
            "http_status": result.get("http_status"),
            "error": result.get("error"),
            "usage": result.get("usage")
        })

        if result.get("success"):

            result["category"] = category
            result["attempts"] = attempts
            result["fallback_used"] = len(attempts) > 1
            result["verified"] = False

            return result

    return {
        "success": False,
        "category": category,
        "error": "No available provider succeeded",
        "attempts": attempts,
        "verified": False
    }
