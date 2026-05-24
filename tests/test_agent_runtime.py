import unittest
from unittest.mock import MagicMock
from src.agent.runtime import AgentRuntime, RuntimeState

class TestAgentRuntimeStopValidation(unittest.TestCase):
    def setUp(self):
        self.runtime = AgentRuntime()

    def test_stop_with_negative_timeout_raises_value_error(self):
        with self.assertRaises(ValueError) as context:
            self.runtime.stop("agent-1", timeout=-5)
        self.assertIn("Timeout must be non-negative", str(context.exception))

    def test_stop_with_positive_timeout_works(self):
        # Should not raise ValueError even if agent not found (should return False)
        result = self.runtime.stop("agent-nonexistent", timeout=5)
        self.assertFalse(result)
