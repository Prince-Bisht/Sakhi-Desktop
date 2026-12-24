
import json

from scoring import rank_providers


ACTIVE_PROVIDERS = (
    "gemini",
    "nvidia",
    "openai"
)


def main():

    categories = (
        "general",
        "coding",
        "mathematics",
        "reasoning"
    )

    print("SAKHI WEIGHTED SCORING TEST")
    print("=" * 40)

    for category in categories:

        print("\nCategory:", category)

        scores = rank_providers(
            category,
            ACTIVE_PROVIDERS
        )

        print(
            json.dumps(
                scores,
                indent=4
            )
        )

        eligible = [
            item
            for item in scores
            if item["eligible"]
        ]

        if eligible:

            print(
                "Selected AI:",
                eligible[0]["provider"]
            )

        else:

            print(
                "No eligible provider available."
            )

    print("\nScoring test completed.")
    print("No external API requests were made.")


if __name__ == "__main__":
    main()
