
import re
import time
import sqlite3
import threading

from config import PROVIDERS, MAX_OUTPUT_TOKENS
from providers import generate_response
from usage import record_usage
from scoring import rank_providers


ACTIVE_PROVIDERS = (
    "gemini",
    "nvidia",
    "openai"
)


# Prevent simultaneous requests from
# bypassing local budget checks.
ROUTER_LOCK = threading.Lock()


TASK_KEYWORDS = {
    "coding": (
        "code", "python", "java", "c++",
        "javascript", "program", "debug",
        "algorithm", "function", "html",
        "css", "typescript", "rust",
        "coding", "programming",
        "programming karo", "code likho",
        "code bana", "error fix"
    ),

    "mathematics": (
        "calculate", "equation", "math",
        "integral", "derivative", "matrix",
        "probability", "algebra", "solve",
        "calculation", "percentage",
        "hisab", "guna", "jod",
        "ganit", "kitna hoga"
    ),

    "reasoning": (
        "analyze", "analyse", "compare",
        "strategy", "reasoning", "evaluate",
        "decision", "architecture", "plan",
        "analysis", "samjhao",
        "difference", "tulana"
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
                r"(?<!\w)"
                + re.escape(keyword)
                + r"(?!\w)",
                text
            )
        )

    if re.search(
        r"\d+\s*[+\-*/]\s*\d+",
        text
    ):
        scores["mathematics"] += 1

    best_category = max(
        scores,
        key=scores.get
    )

    if scores[best_category] == 0:
        return "general"

    return best_category


def get_provider_rankings(category: str) -> list:

    return rank_providers(
        category,
        ACTIVE_PROVIDERS
    )


def get_available_providers(category: str) -> list:

    rankings = get_provider_rankings(
        category
    )

    return [
        item["provider"]
        for item in rankings
        if item["eligible"]
    ]


def estimate_input_tokens(message: str) -> int:

    # Conservative approximation for
    # normal text, including Unicode.
    return len(message.encode("utf-8")) + 64


def route_request(message: str) -> dict:

    message = message.strip()

    if not message:
        return {
            "success": False,
            "error": "Message cannot be empty",
            "verified": False
        }

    with ROUTER_LOCK:

        try:
            return execute_routing(message)

        except (sqlite3.Error, OSError):

            return {
                "success": False,
                "error": "Usage database unavailable",
                "verified": False
            }


def execute_routing(message: str) -> dict:

    category = classify_task(message)

    rankings = get_provider_rankings(
        category
    )

    attempts = []
    skipped = []

    input_estimate = estimate_input_tokens(
        message
    )

    eligible_providers = [
        item
        for item in rankings
        if item["eligible"]
    ]

    if not eligible_providers:

        return {
            "success": False,
            "category": category,
            "error": "No eligible AI provider available",
            "rankings": rankings,
            "attempts": attempts,
            "verified": False
        }

    for item in rankings:

        provider_id = item["provider"]

        if not item["eligible"]:

            skipped.append({
                "provider": provider_id,
                "reason": "Budget or eligibility restriction"
            })

            continue

        remaining = item["remaining_budget"]

        output_limit = min(
            MAX_OUTPUT_TOKENS,
            remaining - input_estimate
        )

        # Avoid requests with too little
        # estimated output capacity.
        if output_limit < 64:

            skipped.append({
                "provider": provider_id,
                "reason": "Insufficient local token budget"
            })

            continue

        start_time = time.perf_counter()

        result = generate_response(
            provider_id,
            message,
            max_tokens=output_limit
        )

        latency_ms = (
            time.perf_counter() - start_time
        ) * 1000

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

        attempts.append({
            "provider": provider_id,
            "score": item["score"],
            "success": result.get("success", False),
            "http_status": result.get("http_status"),
            "error": result.get("error"),
            "usage": result.get("usage"),
            "latency_ms": round(latency_ms, 2),
            "usage_recorded": usage_recorded,
            "max_output_tokens": output_limit
        })

        if result.get("success"):

            result["category"] = category

            result["routing_score"] = item["score"]

            result["rankings"] = rankings

            result["attempts"] = attempts

            result["skipped_providers"] = skipped

            result["fallback_used"] = (
                len(attempts) > 1
            )

            result["latency_ms"] = round(
                latency_ms,
                2
            )

            result["usage_recorded"] = usage_recorded

            result["verified"] = False

            if not usage_recorded:
                result["warning"] = (
                    "Response received but usage "
                    "could not be saved."
                )

            return result

        # Stop further paid requests if
        # usage accounting has failed.
        if not usage_recorded:

            return {
                "success": False,
                "category": category,
                "error": "Usage recording failed",
                "attempts": attempts,
                "verified": False
            }

    return {
        "success": False,
        "category": category,
        "error": "No eligible provider succeeded",
        "rankings": rankings,
        "attempts": attempts,
        "skipped_providers": skipped,
        "verified": False
    }
