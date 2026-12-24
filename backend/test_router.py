
import json
import sys

from router import (
    classify_task,
    get_available_providers,
    route_request
)


def main():

    test_messages = [
        "Hello Sakhi",
        "Write a Python program",
        "What is 25 * 15?",
        "Analyze this business strategy"
    ]

    print("SAKHI ROUTER TEST")
    print("=" * 40)

    for message in test_messages:

        category = classify_task(message)

        providers = get_available_providers(
            category
        )

        print("\nMessage:", message)
        print("Category:", category)
        print("Priority:", providers)

    if "--live" not in sys.argv:
        print("\nLocal test completed.")
        print("No API requests were made.")
        return

    print("\nLIVE ROUTER TEST")

    message = input("Enter your message: ")

    result = route_request(message)

    print(
        json.dumps(
            result,
            indent=4,
            ensure_ascii=False
        )
    )


if __name__ == "__main__":
    main()
