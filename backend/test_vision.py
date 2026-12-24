import unittest

from unittest.mock import patch

from coordinate_mapper import map_coordinates
from vision import inspect_screen


class TestVision(unittest.TestCase):

    @patch("coordinate_mapper.pyautogui.size")
    def test_center(self, mock_size):

        mock_size.return_value = (1440, 900)

        self.assertEqual(
            map_coordinates(500, 500),
            {"x": 720, "y": 450}
        )

    @patch("coordinate_mapper.pyautogui.size")
    def test_boundary(self, mock_size):

        mock_size.return_value = (1440, 900)

        self.assertEqual(
            map_coordinates(1000, 1000),
            {"x": 1439, "y": 899}
        )

    def test_invalid_coordinates(self):

        with self.assertRaises(ValueError):
            map_coordinates(2000, 500)

    @patch("vision.observe_screen")
    def test_privacy(self, mock_screen):

        result = inspect_screen()

        self.assertFalse(result["success"])

        mock_screen.assert_not_called()

    @patch("vision.analyze_image")
    @patch("vision.observe_screen")
    def test_vision_pipeline(
        self,
        mock_screen,
        mock_analysis
    ):

        mock_screen.return_value = {
            "success": True,
            "data": {
                "image": "mock-image",
                "width": 1600,
                "height": 1000
            }
        }

        mock_analysis.return_value = {
            "success": True,
            "analysis": {
                "active_application": "Safari"
            }
        }

        result = inspect_screen(
            allow_external_vision=True
        )

        self.assertTrue(result["success"])

        mock_analysis.assert_called_once()


if __name__ == "__main__":

    unittest.main(verbosity=2)
    