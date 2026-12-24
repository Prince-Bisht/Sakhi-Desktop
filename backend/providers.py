
import httpx

from config import (
    PROVIDERS,
    REQUEST_TIMEOUT,
    MAX_OUTPUT_TOKENS
)


def generate_response(
    provider_id: str,
    message: str,
    max_tokens: int = MAX_OUTPUT_TOKENS
) -> dict:

    provider = PROVIDERS.get(provider_id)

    if provider is None:
        return {
            "success": False,
            "error": "Unknown provider"
        }

    if not provider.configured:
        return {
            "success": False,
            "provider": provider.name,
            "error": "Provider not configured"
        }

    try:
        if provider_id == "claude":

            url = f"{provider.base_url}/messages"

            headers = {
                "x-api-key": provider.api_key,
                "anthropic-version": "2023-06-01",
                "Content-Type": "application/json"
            }

        else:

            url = (
                f"{provider.base_url}"
                "/chat/completions"
            )

            headers = {
                "Authorization":
                    f"Bearer {provider.api_key}",
                "Content-Type": "application/json"
            }

        payload = {
            "model": provider.model,
            "messages": [
                {
                    "role": "user",
                    "content": message
                }
            ],
            "max_tokens": max_tokens,
            "stream": False
        }
        if provider_id == "openai":
            payload["max_completion_tokens"] = payload.pop("max_tokens")

        response = httpx.post(
            url,
            headers=headers,
            json=payload,
            timeout=REQUEST_TIMEOUT
        )

        if response.status_code != 200:
            return {
                "success": False,
                "provider": provider.name,
                "http_status": response.status_code,
                "error": "API request failed"
            }

        data = response.json()

        if provider_id == "claude":
            answer = "\n".join(
                block.get("text", "")
                for block in data["content"]
                if block.get("type") == "text"
            )
        else:
            answer = (
                data["choices"][0]
                ["message"]["content"]
            )

        usage = data.get("usage") or {}

        input_tokens = usage.get(
            "prompt_tokens",
            usage.get("input_tokens")
        )

        output_tokens = usage.get(
            "completion_tokens",
            usage.get("output_tokens")
        )

        total_tokens = usage.get("total_tokens")

        if (
            total_tokens is None
            and input_tokens is not None
            and output_tokens is not None
        ):
            total_tokens = input_tokens + output_tokens

        return {
            "success": bool(answer and answer.strip()),
            "provider": provider.name,
            "model": provider.model,
            "answer": answer or "",
            "http_status": response.status_code,
            "usage": {
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "total_tokens": total_tokens
            }
        }

    except httpx.TimeoutException:
        return {
            "success": False,
            "provider": provider.name,
            "error": "Request timed out"
        }

    except Exception as error:
        return {
            "success": False,
            "provider": provider.name,
            "error": type(error).__name__
        }
