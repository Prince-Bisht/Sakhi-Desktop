
import unittest

from unittest.mock import patch

from autonomous_agent import (
    validate_decision,
    run_autonomous_agent
)


class TestAutonomousAgent(unittest.TestCase):

    def test_valid_action(self):

        validate_decision({
            "status": "action",
            "tool": "click",
            "arguments": {
                "x": 500,
                "y": 300
            }
        })

    def test_unknown_tool(self):

        with self.assertRaises(ValueError):

            validate_decision({
                "status": "action",
                "tool": "run_terminal",
                "arguments": {}
            })

    def test_invalid_coordinates(self):

        with self.assertRaises(ValueError):

            validate_decision({
                "status": "action",
                "tool": "click",
                "arguments": {
                    "x": 5000,
                    "y": 300
                }
            })

    def test_privacy(self):

        result = run_autonomous_agent(
            "Inspect screen"
        )

        self.assertEqual(
            result["status"],
            "permission_required"
        )

    def test_missing_approval(self):

        result = run_autonomous_agent(
            "Inspect screen",
            allow_external_vision=True
        )

        self.assertEqual(
            result["status"],
            "permission_required"
        )

    def test_blocked_application(self):

        with self.assertRaises(ValueError):

            validate_decision({
                "status": "action",
                "tool": "launch_application",
                "arguments": {
                    "name": "Terminal"
                }
            })

    def test_unapproved_submission_key(self):

        with self.assertRaises(ValueError):

            validate_decision({
                "status": "action",
                "tool": "press_key",
                "arguments": {
                    "key": "enter"
                }
            })

    @patch("autonomous_agent.check_execution")
    @patch("autonomous_agent.discover_applications")
    @patch("autonomous_agent.observe_screen")
    @patch("autonomous_agent.analyze_image")
    @patch("autonomous_agent.execute_decision")
    def test_rejected_action(
        self,
        mock_execute,
        mock_ai,
        mock_screen,
        mock_apps,
        mock_check
    ):

        mock_apps.return_value = []

        mock_screen.return_value = {
            "success": True,
            "data": {
                "image": "mock"
            }
        }

        mock_ai.return_value = {
            "success": True,
            "analysis": {
                "status": "action",
                "tool": "click",
                "arguments": {
                    "x": 500,
                    "y": 500
                }
            }
        }

        result = run_autonomous_agent(
            "Test goal",
            allow_external_vision=True,
            approve_action=lambda action: False
        )

        self.assertEqual(
            result["status"],
            "cancelled"
        )

        mock_execute.assert_not_called()


if __name__ == "__main__":
    unittest.main(verbosity=2)
