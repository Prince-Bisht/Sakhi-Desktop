
from local_tools import try_local_calculation


def main():

    cases = [
        ("2 + 2", "4"),
        ("25 * 15", "375"),
        ("2 + 3 * 4", "14"),
        ("(2 + 3) * 4", "20"),
        ("100 / 4", "25"),
        ("2 ** 8", "256"),
        ("-5 + 10", "5"),
        ("What is 12 * 12?", "144"),
        ("15 % 4", "3"),
        ("100 // 3", "33")
    ]

    print("SAKHI LOCAL CALCULATOR TEST")
    print("=" * 40)

    for expression, expected in cases:

        result = try_local_calculation(
            expression
        )

        assert result is not None

        assert result["answer"] == expected

        assert result["usage"]["total_tokens"] == 0

        print(
            expression,
            "=",
            result["answer"],
            "PASS"
        )

    invalid_cases = [
        "Hello Sakhi",
        "1 / 0",
        "2 ** 999999",
        "__import__('os')",
        "print(123)"
    ]

    for expression in invalid_cases:

        assert try_local_calculation(
            expression
        ) is None

        print("Unsupported:", expression, "PASS")

    print("\nAll local tests passed.")
    print("API tokens consumed: 0")


if __name__ == "__main__":
    main()
