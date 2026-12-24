
import unittest

from unittest.mock import patch

from computer_use import (
    validate_coordinates,
    discover_applications,
    screen_size,
    click,
    type_text,
    scroll,
    stop_execution,
    reset_execution,
    check_execution
)


class TestComputerUse(unittest.TestCase):

    def setUp(self):
        reset_execution()

    def tearDown(self):
        reset_execution()

    @patch("computer_use.pyautogui.size")
    def test_screen_size(self, mock_size):

        mock_size.return_value = (1920, 1080)

        response = screen_size()

        self.assertTrue(response["success"])

        self.assertEqual(
            response["data"]["width"],
            1920
        )

    @patch("computer_use.pyautogui.size")
    def test_valid_coordinates(self, mock_size):

        mock_size.return_value = (1920, 1080)

        validate_coordinates(500, 500)

    @patch("computer_use.pyautogui.size")
    def test_invalid_coordinates(self, mock_size):

        mock_size.return_value = (1920, 1080)

        with self.assertRaises(ValueError):

            validate_coordinates(5000, 5000)

    @patch("computer_use.pyautogui.size")
    def test_failsafe_corner(self, mock_size):

        mock_size.return_value = (1920, 1080)

        with self.assertRaises(ValueError):

            validate_coordinates(0, 0)

    @patch("computer_use.check_execution")
    @patch("computer_use.validate_coordinates")
    @patch("computer_use.pyautogui.click")
    def test_click(
        self,
        mock_click,
        mock_validate,
        mock_check
    ):

        response = click(500, 500)

        self.assertTrue(response["success"])

        mock_click.assert_called_once_with(
            x=500,
            y=500,
            button="left"
        )

    @patch("computer_use.check_execution")
    @patch("computer_use.pyautogui.write")
    def test_type_text(
        self,
        mock_write,
        mock_check
    ):

        response = type_text("Hello")

        self.assertTrue(response["success"])

        self.assertEqual(
            mock_write.call_count,
            5
        )

    @patch("computer_use.check_execution")
    def test_text_limit(self, mock_check):

        with self.assertRaises(ValueError):

            type_text("A" * 3000)

    @patch("computer_use.check_execution")
    @patch("computer_use.pyautogui.scroll")
    def test_scroll(
        self,
        mock_scroll,
        mock_check
    ):

        response = scroll(-3)

        self.assertTrue(response["success"])

        mock_scroll.assert_called_once_with(-3)

    @patch("computer_use.check_execution")
    def test_scroll_limit(self, mock_check):

        with self.assertRaises(ValueError):

            scroll(100)

    def test_stop_execution(self):

        stop_execution()

        with self.assertRaises(RuntimeError):

            check_execution()

    def test_application_discovery(self):

        self.assertIsInstance(
            discover_applications(),
            list
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)
