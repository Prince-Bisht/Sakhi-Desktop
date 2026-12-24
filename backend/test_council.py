
import sys
import json

from council import (
    calculate_consensus,
    parse_vote,
    run_council
)


def main():

    test_cases = [
        (
            ["approve", "approve", "reject"],
            "approved"
        ),
        (
            ["approve", "reject", "reject"],
            "rejected"
        ),
        (
            ["approve", "reject", "unavailable"],
            "insufficient_consensus"
        ),
        (
            ["approve", "approve", "unavailable"],
            "approved"
        ),
        (
            ["unavailable", "unavailable", "approve"],
            "insufficient_consensus"
        )
    ]

    print("SAKHI COUNCIL TEST")
    print("=" * 40)

    for verdicts, expected in test_cases:

        votes = [
            {"verdict": verdict}
            for verdict in verdicts
        ]

        result = calculate_consensus(votes)

        assert result["decision"] == expected

        print(
            verdicts,
            "->",
            result["decision"],
            "PASS"
        )

    assert parse_vote(
        '{"verdict":"approve","reason":"Correct"}'
    )["verdict"] == "approve"

    assert parse_vote(
        "Invalid response"
    )["verdict"] == "unavailable"

    print("\nAll local tests passed.")
    print("No API requests made during local tests.")

    if "--live" in sys.argv:

        print("\nLIVE COUNCIL TEST")

        message = input("Enter your question: ")

        result = run_council(message)

        print(
            json.dumps(
                result,
                indent=4,
                ensure_ascii=False
            )
        )


if __name__ == "__main__":
    main()
