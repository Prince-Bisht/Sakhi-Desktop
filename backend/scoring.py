
import os

from database import (
    get_connection,
    initialize_database
)

from config import PROVIDERS


WEIGHTS = {
    "task": 0.40,
    "budget": 0.30,
    "success": 0.20,
    "speed": 0.10
}


TASK_SUITABILITY = {
    "general": {
        "gemini": 1.0,
        "nvidia": 0.7,
        "openai": 0.6
    },

    "coding": {
        "gemini": 0.6,
        "nvidia": 1.0,
        "openai": 0.8
    },

    "mathematics": {
        "gemini": 0.6,
        "nvidia": 0.8,
        "openai": 1.0
    },

    "reasoning": {
        "gemini": 0.6,
        "nvidia": 0.8,
        "openai": 1.0
    }
}


def get_daily_budget(provider_id: str) -> int:

    variable = (
        f"{provider_id.upper()}_DAILY_TOKEN_BUDGET"
    )

    try:
        return max(
            0,
            int(os.getenv(variable, "0"))
        )

    except ValueError:
        return 0


def get_provider_statistics(provider_id: str) -> dict:

    initialize_database()

    with get_connection() as connection:

        row = connection.execute("""
            SELECT

                COUNT(*) AS requests,

                COALESCE(SUM(success), 0)
                    AS successes,

                AVG(
                    CASE WHEN success = 1
                    THEN latency_ms END
                ) AS average_latency

            FROM api_usage

            WHERE provider = ?
              AND model = ?
        """, (
            provider_id,
            PROVIDERS[provider_id].model
        )).fetchone()

        daily = connection.execute("""
            SELECT

                COALESCE(SUM(total_tokens), 0)
                    AS used_tokens,

                COUNT(*) - COUNT(total_tokens)
                    AS unknown_requests

            FROM api_usage

            WHERE provider = ?
              AND created_at >= datetime('now', 'start of day')
        """, (provider_id,)).fetchone()

    return {
        "requests": row["requests"],
        "successes": row["successes"],
        "average_latency": row["average_latency"],
        "used_tokens": daily["used_tokens"],
        "unknown_requests": daily["unknown_requests"]
    }


def calculate_provider_score(
    provider_id: str,
    category: str
) -> dict:

    stats = get_provider_statistics(provider_id)

    budget = get_daily_budget(provider_id)

    remaining = max(
        0,
        budget - stats["used_tokens"]
    )

    task_score = TASK_SUITABILITY.get(
        category,
        TASK_SUITABILITY["general"]
    ).get(provider_id, 0.0)

    budget_score = (
        remaining / budget
        if budget > 0
        else 0.0
    )

    # Smoothed success rate
    success_score = (
        stats["successes"] + 1
    ) / (
        stats["requests"] + 2
    )

    latency = stats["average_latency"]

    if latency is None:
        speed_score = 0.5
    else:
        speed_score = 1 / (
            1 + latency / 1000
        )

    final_score = (
        WEIGHTS["task"] * task_score
        + WEIGHTS["budget"] * budget_score
        + WEIGHTS["success"] * success_score
        + WEIGHTS["speed"] * speed_score
    )

    eligible = (
        PROVIDERS[provider_id].configured
        and remaining > 0
        and stats["unknown_requests"] == 0
    )

    return {
        "provider": provider_id,
        "score": round(final_score, 6),
        "eligible": eligible,
        "task_score": round(task_score, 4),
        "budget_score": round(budget_score, 4),
        "success_score": round(success_score, 4),
        "speed_score": round(speed_score, 4),
        "daily_budget": budget,
        "used_tokens": stats["used_tokens"],
        "remaining_budget": remaining,
        "unknown_usage_requests": stats["unknown_requests"]
    }


def rank_providers(
    category: str,
    provider_ids: tuple
) -> list:

    scores = [
        calculate_provider_score(
            provider_id,
            category
        )

        for provider_id in provider_ids

        if provider_id in PROVIDERS
        and PROVIDERS[provider_id].configured
    ]

    return sorted(
        scores,
        key=lambda item: item["score"],
        reverse=True
    )
