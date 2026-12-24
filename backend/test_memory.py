
import unittest
import tempfile

from pathlib import Path
from unittest.mock import patch

import memory


class TestSakhiMemory(unittest.TestCase):

    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory()

        self.db_path = (
            Path(self.temp_dir.name) / "test.db"
        )

        self.db_patch = patch.object(
            memory,
            "MEMORY_DB",
            self.db_path
        )

        self.db_patch.start()

        self.addCleanup(
            self.temp_dir.cleanup
        )

        self.addCleanup(
            self.db_patch.stop
        )

        memory.initialize_memory()


    def test_create_conversation(self):

        conversation_id = memory.create_conversation(
            "Test conversation"
        )

        conversations = memory.get_conversations()

        self.assertEqual(
            len(conversations),
            1
        )

        self.assertEqual(
            conversations[0]["id"],
            conversation_id
        )


    def test_message_history(self):

        conversation_id = memory.create_conversation()

        memory.save_message(
            conversation_id,
            "user",
            "My name is Prince"
        )

        memory.save_message(
            conversation_id,
            "assistant",
            "Hello Prince!"
        )

        messages = memory.get_messages(
            conversation_id
        )

        self.assertEqual(len(messages), 2)

        self.assertEqual(
            messages[0]["content"],
            "My name is Prince"
        )

        self.assertEqual(
            messages[1]["role"],
            "assistant"
        )


    def test_save_memory(self):

        memory.save_memory(
            "name",
            "Prince",
            "personal"
        )

        result = memory.get_memory("name")

        self.assertEqual(
            result["memory_value"],
            "Prince"
        )


    def test_update_memory(self):

        memory.save_memory(
            "language",
            "English"
        )

        memory.save_memory(
            "language",
            "Hinglish"
        )

        result = memory.get_memory("language")

        self.assertEqual(
            result["memory_value"],
            "Hinglish"
        )

        self.assertEqual(
            len(memory.get_all_memories()),
            1
        )


    def test_delete_memory(self):

        memory.save_memory(
            "temporary",
            "test value"
        )

        self.assertTrue(
            memory.delete_memory("temporary")
        )

        self.assertIsNone(
            memory.get_memory("temporary")
        )


    def test_context_limit(self):

        conversation_id = memory.create_conversation()

        for i in range(20):

            memory.save_message(
                conversation_id,
                "user",
                f"Message {i}"
            )

        context = memory.get_recent_context(
            conversation_id
        )

        self.assertEqual(
            len(context),
            10
        )

        self.assertEqual(
            context[0]["content"],
            "Message 10"
        )

        self.assertEqual(
            context[-1]["content"],
            "Message 19"
        )


    def test_context_size(self):

        conversation_id = memory.create_conversation()

        memory.save_message(
            conversation_id,
            "user",
            "A" * 10000
        )

        context = memory.get_recent_context(
            conversation_id
        )

        total_chars = sum(
            len(item["content"])
            for item in context
        )

        self.assertLessEqual(
            total_chars,
            memory.MAX_CONTEXT_CHARS
        )


    def test_conversation_isolation(self):

        first = memory.create_conversation()

        second = memory.create_conversation()

        memory.save_message(
            first,
            "user",
            "Private conversation A"
        )

        memory.save_message(
            second,
            "user",
            "Conversation B"
        )

        messages = memory.get_messages(second)

        self.assertEqual(len(messages), 1)

        self.assertEqual(
            messages[0]["content"],
            "Conversation B"
        )


    def test_delete_conversation(self):

        conversation_id = memory.create_conversation()

        memory.save_message(
            conversation_id,
            "user",
            "Test message"
        )

        self.assertTrue(
            memory.delete_conversation(
                conversation_id
            )
        )

        self.assertEqual(
            memory.get_messages(conversation_id),
            []
        )


    def test_persistence(self):

        memory.save_memory(
            "language",
            "Hindi"
        )

        memory.initialize_memory()

        result = memory.get_memory("language")

        self.assertEqual(
            result["memory_value"],
            "Hindi"
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)
