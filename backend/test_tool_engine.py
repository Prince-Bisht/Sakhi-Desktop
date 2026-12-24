import unittest

from unittest.mock import patch

from tool_engine import (
    normalize_command,
    execute_tool
)


class TestToolEngine(unittest.TestCase):

    def test_hinglish(self):

        self.assertEqual(
            normalize_command(
                "Sakhi, Safari khol de"
            ),
            "safari kholo"
        )

    def test_folder(self):

        self.assertEqual(
            normalize_command(
                "Mera wallpaper wala folder khol do"
            ),
            "wallpaper folder kholo"
        )

    @patch("tool_engine.try_computer_action")
    def test_execution(self, mock_action):

        mock_action.return_value = {
            "success": True,
            "answer": "Safari launch requested"
        }

        result = execute_tool(
            "Safari khol de"
        )

        mock_action.assert_called_once_with(
            "safari kholo"
        )

        self.assertTrue(
            result["tool_executed"]
        )

    @patch("tool_engine.try_computer_action")
    def test_explanation(self, mock_action):

        result = execute_tool(
            "Safari kaise kholo?"
        )

        self.assertIsNone(result)

        mock_action.assert_not_called()

    def test_unsafe_command(self):

        self.assertIsNone(
            execute_tool("rm -rf /")
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)