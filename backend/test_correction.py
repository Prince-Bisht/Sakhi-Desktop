
import unittest

from unittest.mock import patch
from council import run_council


QUESTION = "What is the capital of India?"


def make_candidate(answer):

    return {
        "success": True,
        "provider": "Gemini",
        "model": "mock-model",
        "answer": answer,
        "usage_recorded": True,
        "verified": False,
        "usage": {
            "input_tokens": 0,
            "output_tokens": 0,
            "total_tokens": 0
        },
        "attempts": [
            {
                "provider": "gemini",
                "success": True
            }
        ]
    }


def make_votes(verdicts):

    providers = [
        "gemini",
        "nvidia",
        "openai"
    ]

    return [
        {
            "provider": provider,
            "verdict": verdict,
            "reason": (
                "Correct answer"
                if verdict == "approve"
                else "Answer needs correction"
            )
        }

        for provider, verdict
        in zip(providers, verdicts)
    ]


class TestCouncilCorrection(unittest.TestCase):

    @patch("council.review_answer")
    @patch("council.route_request")
    def test_automatic_correction(
        self,
        mock_route,
        mock_review
    ):

        mock_route.side_effect = [
            make_candidate("Mumbai"),
            make_candidate("New Delhi")
        ]

        mock_review.side_effect = (
            make_votes([
                "reject",
                "reject",
                "reject"
            ])
            +
            make_votes([
                "approve",
                "approve",
                "approve"
            ])
        )

        result = run_council(QUESTION)

        self.assertTrue(result["success"])

        self.assertEqual(
            result["answer"],
            "New Delhi"
        )

        self.assertTrue(
            result["council_approved"]
        )

        self.assertEqual(
            result["correction_rounds"],
            1
        )

        self.assertEqual(
            mock_route.call_count,
            2
        )

        self.assertEqual(
            mock_review.call_count,
            6
        )

        correction_prompt = (
            mock_route.call_args_list[1].args[0]
        )

        self.assertIn(
            "Mumbai",
            correction_prompt
        )

        self.assertIn(
            QUESTION,
            correction_prompt
        )


    @patch("council.review_answer")
    @patch("council.route_request")
    def test_correct_first_answer(
        self,
        mock_route,
        mock_review
    ):

        mock_route.return_value = (
            make_candidate("New Delhi")
        )

        mock_review.side_effect = make_votes([
            "approve",
            "approve",
            "approve"
        ])

        result = run_council(QUESTION)

        self.assertTrue(result["success"])

        self.assertEqual(
            result["correction_rounds"],
            0
        )

        self.assertEqual(
            mock_route.call_count,
            1
        )


    @patch("council.review_answer")
    @patch("council.route_request")
    def test_correction_limit(
        self,
        mock_route,
        mock_review
    ):

        mock_route.side_effect = [
            make_candidate("Mumbai"),
            make_candidate("Kolkata")
        ]

        mock_review.side_effect = (
            make_votes([
                "reject",
                "reject",
                "reject"
            ]) * 2
        )

        result = run_council(QUESTION)

        self.assertFalse(result["success"])

        self.assertFalse(
            result["council_approved"]
        )

        self.assertEqual(
            result["correction_rounds"],
            1
        )

        self.assertEqual(
            mock_route.call_count,
            2
        )

        self.assertNotIn(
            "answer",
            result
        )


    @patch("council.review_answer")
    @patch("council.route_request")
    def test_insufficient_consensus(
        self,
        mock_route,
        mock_review
    ):

        mock_route.return_value = (
            make_candidate("New Delhi")
        )

        mock_review.side_effect = make_votes([
            "approve",
            "reject",
            "unavailable"
        ])

        result = run_council(QUESTION)

        self.assertFalse(result["success"])

        self.assertEqual(
            result["council"]["decision"],
            "insufficient_consensus"
        )

        self.assertEqual(
            mock_route.call_count,
            1
        )

        self.assertNotIn(
            "answer",
            result
        )


    @patch("council.review_answer")
    @patch("council.route_request")
    def test_generation_failure(
        self,
        mock_route,
        mock_review
    ):

        mock_route.return_value = {
            "success": False,
            "error": "All providers unavailable"
        }

        result = run_council(QUESTION)

        self.assertFalse(result["success"])

        mock_review.assert_not_called()


    @patch("council.review_answer")
    @patch("council.route_request")
    def test_local_execution(
        self,
        mock_route,
        mock_review
    ):

        result = run_council("25 * 15")

        self.assertTrue(result["success"])

        self.assertEqual(
            result["answer"],
            "375"
        )

        self.assertTrue(
            result["local_execution"]
        )

        mock_route.assert_not_called()
        mock_review.assert_not_called()


if __name__ == "__main__":

    unittest.main(verbosity=2)
