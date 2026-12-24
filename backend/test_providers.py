
import sys
import json

from config import PROVIDERS
from providers import generate_response


def main():

    if len(sys.argv) != 2:
        print("Usage: python test_providers.py PROVIDER")
        print("Available providers:")

        for name in PROVIDERS:
            print("-", name)

        return 1

    provider_id = sys.argv[1].lower()

    print("Testing provider:", provider_id)

    result = generate_response(
        provider_id,
        "What is 2 + 2? Reply with only the number.",
        max_tokens=512
    )

    print(
        json.dumps(
            result,
            indent=4,
            ensure_ascii=False
        )
    )

    if result.get("success"):
        print("API connection successful!")
        return 0

    print("API test failed.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
