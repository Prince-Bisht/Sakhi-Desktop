import httpx
from config import PROVIDERS

provider = PROVIDERS["nvidia"]

if not provider.configured:
    print("NVIDIA configuration is incomplete.")
    raise SystemExit(1)

url = f"{provider.base_url}/chat/completions"

headers = {
    "Authorization": f"Bearer {provider.api_key}",
    "Content-Type": "application/json"
}

payload = {
    "model": provider.model,
    "messages": [
        {
            "role": "user",
            "content": "What is 2 + 2? Answer briefly."
        }
    ],
    "max_tokens": 512,
    "temperature": 0.2,
    "stream": False
}

print("Connecting to NVIDIA...")
print("Model:", provider.model)

try:
    response = httpx.post(
        url,
        headers=headers,
        json=payload,
        timeout=60
    )

    print("HTTP Status:", response.status_code)

    if response.status_code == 200:
        data = response.json()
        answer = data["choices"][0]["message"]["content"]

        if answer:
            print("Connection successful!")
            print("AI Response:", answer)
        else:
            print("Connected, but no final answer received.")

        print("Token Usage:", data.get("usage", "Unavailable"))

    else:
        print("API request failed.")

except httpx.TimeoutException:
    print("Request timed out.")

except Exception as error:
    print("Error type:", type(error).__name__)