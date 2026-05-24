import unittest
from src.sdk.agent import BaseAgent

class DummyAgent(BaseAgent):
    async def setup(self) -> None:
        pass

    async def handle_task(self, task):
        pass

    async def cleanup(self) -> None:
        pass

class TestBaseAgentMetadata(unittest.TestCase):
    def setUp(self):
        self.agent = DummyAgent("test-id", "test-agent")

    def test_set_valid_metadata(self):
        self.agent.set_metadata("version", "1.0.0")
        self.assertEqual(self.agent.get_metadata("version"), "1.0.0")

    def test_reject_empty_metadata_keys(self):
        with self.assertRaises(ValueError):
            self.agent.set_metadata("", "some-val")
        
        with self.assertRaises(ValueError):
            self.agent.set_metadata("   ", "some-val")

        with self.assertRaises(ValueError):
            self.agent.set_metadata(None, "some-val")
