
import unittest
import tempfile

from pathlib import Path
from unittest.mock import patch

import memory

from conversation import handle_conversation


class TestConversation(unittest.TestCase):

    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory()

        self.addCleanup(
            self.temp_dir.cleanup
        )

        self.db_patch = patch.object(
            memory,
            "MEMORY_DB",
            Path(self.temp_dir.name) / "test.db"
        )

        self.db_patch.start()

        self.addCleanup(
            self.db_patch.stop
        )

        memory.initialize_memory()


    def test_local_greeting(self):

        result = handle_conversation("hi")

        self.assertTrue(result["success"])

        self.assertEqual(
            result["usage"]["total_tokens"],
            0
        )


    def test_save_and_recall_name(self):

        saved = handle_conversation(
            "Remember that my name is Prince"
        )

        result = handle_conversation(
            "Mera naam kya hai?",
            conversation_id=saved["conversation_id"]
        )

        self.assertIn(
            "Prince",
            result["answer"]
        )

        self.assertEqual(
            result["usage"]["total_tokens"],
            0
        )


    def test_history_saved(self):

        result = handle_conversation("hi")

        messages = memory.get_messages(
            result["conversation_id"]
        )

        self.assertEqual(len(messages), 2)

        self.assertEqual(
            messages[0]["role"],
            "user"
        )

        self.assertEqual(
            messages[1]["role"],
            "assistant"
        )


    @patch("conversation.route_request")
    def test_context_enabled(self, mock_route):

        first = handle_conversation(
            "Remember that my name is Prince"
        )

        mock_route.return_value = {
            "success": True,
            "answer": "Hello Prince!"
        }

        handle_conversation(
            "Tell me something interesting",
            conversation_id=first["conversation_id"],
            use_external_context=True
        )

        prompt = mock_route.call_args.args[0]

        self.assertIn("Prince", prompt)


    @patch("conversation.route_request")
    def test_context_disabled(self, mock_route):

        first = handle_conversation(
            "Remember that my name is Prince"
        )

        mock_route.return_value = {
            "success": True,
            "answer": "Hello!"
        }

        handle_conversation(
            "Tell me something interesting",
            conversation_id=first["conversation_id"],
            use_external_context=False
        )

        prompt = mock_route.call_args.args[0]

        self.assertNotIn("Prince", prompt)


    def test_local_calculation(self):

        result = handle_conversation(
            "25 * 15"
        )

        self.assertEqual(
            result["answer"],
            "375"
        )

        self.assertEqual(
            result["usage"]["total_tokens"],
            0
        )


    def test_invalid_conversation(self):

        result = handle_conversation(
            "hello",
            conversation_id="invalid-id"
        )

        self.assertFalse(result["success"])


if __name__ == "__main__":

    unittest.main(verbosity=2)
