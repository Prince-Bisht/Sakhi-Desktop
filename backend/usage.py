
from database import (
    get_connection,
    initialize_database
)


def record_usage(
    provider_id: str,
    model: str,
    category: str,
    result: dict,
    latency_ms: float
):

    initialize_database()

    usage = result.get("usage") or {}

    with get_connection() as connection:

        connection.execute("""
            INSERT INTO api_usage (

                provider,
                model,
                category,
                input_tokens,
                output_tokens,
                total_tokens,
                latency_ms,
                success,
                http_status

            )

            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (

            provider_id,
            model,
            category,
            usage.get("input_tokens"),
            usage.get("output_tokens"),
            usage.get("total_tokens"),
            latency_ms,
            int(bool(result.get("success"))),
            result.get("http_status")

        ))


def get_usage_summary():

    initialize_database()

    with get_connection() as connection:

        rows = connection.execute("""
            SELECT

                provider,

                COUNT(*) AS total_requests,

                SUM(success) AS successful_requests,

                COUNT(*) - SUM(success)
                    AS failed_requests,

                SUM(input_tokens) AS input_tokens,

                SUM(output_tokens) AS output_tokens,

                SUM(total_tokens) AS total_tokens,

                COUNT(*) - COUNT(total_tokens)
                    AS unknown_usage_requests,

                ROUND(AVG(latency_ms), 2)
                    AS average_latency_ms

            FROM api_usage

            GROUP BY provider

            ORDER BY provider
        """).fetchall()

        return [
            dict(row)
            for row in rows
        ]


if __name__ == "__main__":

    import json

    print(
        json.dumps(
            get_usage_summary(),
            indent=4
        )
    )
