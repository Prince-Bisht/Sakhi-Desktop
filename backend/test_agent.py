
import unittest

from unittest.mock import patch, Mock

from agent_executor import (
    execute_plan,
    validate_plan,
    available_tools
)


class TestAgent(unittest.TestCase):

    def test_available_tools(self):

        self.assertEqual(
            len(available_tools()),
            8
        )

    def test_valid_plan(self):

        plan = [
            {
                "tool": "open_app",
                "arguments": {
                    "target": "safari"
                }
            }
        ]

        self.assertTrue(validate_plan(plan))

    def test_empty_plan(self):

        result = execute_plan([])

        self.assertFalse(result["success"])

    def test_unsupported_tool(self):

        result = execute_plan([
            {
                "tool": "run_terminal",
                "arguments": {
                    "command": "unknown"
                }
            }
        ])

        self.assertEqual(
            result["status"],
            "invalid_plan"
        )

    def test_missing_argument(self):

        result = execute_plan([
            {
                "tool": "open_app",
                "arguments": {}
            }
        ])

        self.assertFalse(result["success"])

    def test_too_many_steps(self):

        plan = [
            {"tool": "system_info"}
            for _ in range(20)
        ]

        result = execute_plan(plan)

        self.assertFalse(result["success"])

    def test_system_information(self):

        result = execute_plan([
            {"tool": "system_info"}
        ])

        self.assertTrue(result["success"])

    def test_storage_information(self):

        result = execute_plan([
            {"tool": "storage_info"}
        ])

        self.assertTrue(result["success"])

        self.assertIn(
            "free_gb",
            result["steps"][0]["data"]
        )

    def test_multiple_actions(self):

        def fake_app(target):
            return {
                "success": True,
                "message": "App launch requested."
            }

        def fake_search(query):
            return {
                "success": True,
                "message": "Search requested."
            }

        with patch.dict(
            "agent_executor.TOOLS",
            {
                "open_app": fake_app,
                "search_youtube": fake_search
            }
        ):

            result = execute_plan([
                {
                    "tool": "open_app",
                    "arguments": {
                        "target": "safari"
                    }
                },
                {
                    "tool": "search_youtube",
                    "arguments": {
                        "query": "Python"
                    }
                }
            ])

        self.assertTrue(result["success"])

        self.assertEqual(
            result["executed_steps"],
            2
        )

    def test_stop_on_failure(self):

        def failed_app(target):
            return {
                "success": False,
                "message": "App not found."
            }

        next_tool = Mock()

        with patch.dict(
            "agent_executor.TOOLS",
            {
                "open_app": failed_app,
                "system_info": next_tool
            }
        ):

            result = execute_plan([
                {
                    "tool": "open_app",
                    "arguments": {
                        "target": "unknown"
                    }
                },
                {
                    "tool": "system_info"
                }
            ])

        self.assertFalse(result["success"])

        self.assertEqual(
            result["executed_steps"],
            1
        )

        next_tool.assert_not_called()


if __name__ == "__main__":

    unittest.main(verbosity=2)
