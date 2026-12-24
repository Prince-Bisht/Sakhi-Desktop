
import unittest

from unittest.mock import patch
from pathlib import Path

from computer_tools import (
    detect_computer_intent,
    try_computer_action,
    open_application,
    open_folder
)


class TestComputerTools(unittest.TestCase):

    def test_application_intent(self):

        result = detect_computer_intent(
            "Sakhi, Safari kholo"
        )

        self.assertEqual(
            result["action"],
            "open_application"
        )

        self.assertEqual(
            result["target"],
            "safari"
        )


    def test_folder_intent(self):

        result = detect_computer_intent(
            "desktop ka wallpaper folder kholo"
        )

        self.assertEqual(
            result["action"],
            "open_folder"
        )

        self.assertEqual(
            result["target"],
            "wallpaper"
        )


    def test_downloads_intent(self):

        result = detect_computer_intent(
            "open downloads"
        )

        self.assertEqual(
            result["action"],
            "open_folder"
        )


    def test_normal_conversation(self):

        self.assertIsNone(
            detect_computer_intent(
                "Teach me Python"
            )
        )


    def test_unsafe_command(self):

        self.assertIsNone(
            detect_computer_intent(
                "rm -rf /"
            )
        )


    def test_system_info(self):

        result = try_computer_action(
            "system info"
        )

        self.assertTrue(result["success"])

        self.assertEqual(
            result["usage"]["total_tokens"],
            0
        )


    @patch("computer_tools.SYSTEM", "Darwin")
    @patch("computer_tools.subprocess.run")
    def test_mac_application(self, mock_run):

        result = open_application("safari")

        self.assertTrue(result["success"])

        mock_run.assert_called_once_with(
            ["/usr/bin/open", "-a", "Safari"],
            check=True,
            timeout=10,
            capture_output=True
        )


    @patch("computer_tools.SYSTEM", "Darwin")
    @patch("computer_tools.subprocess.run")
    @patch("computer_tools.find_folder")
    def test_mac_folder(
        self,
        mock_folder,
        mock_run
    ):

        mock_folder.return_value = Path(
            "/tmp/wallpaper"
        )

        result = open_folder("wallpaper")

        self.assertTrue(result["success"])

        mock_run.assert_called_once()


    @patch("computer_tools.find_folder")
    def test_missing_folder(self, mock_folder):

        mock_folder.return_value = None

        result = open_folder(
            "nonexistent"
        )

        self.assertFalse(result["success"])


if __name__ == "__main__":

    unittest.main(verbosity=2)
