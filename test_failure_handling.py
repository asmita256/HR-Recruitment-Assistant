import unittest
from unittest.mock import patch

from failure_handling import (
    AIServiceError,
    QuotaReachedError,
    invoke_with_retry,
)


class FakeModel:
    """Pretends to be Gemini, without making API calls."""

    def __init__(self, responses):
        self.responses = responses
        self.calls = 0

    def invoke(self, prompt):
        response = self.responses[self.calls]
        self.calls += 1

        if isinstance(response, Exception):
            raise response

        return response


class TestFailureHandling(unittest.TestCase):

    def test_success(self):
        model = FakeModel(["Successful response"])

        result = invoke_with_retry(model, "Test prompt")

        self.assertEqual(result, "Successful response")
        self.assertEqual(model.calls, 1)

    def test_quota_error_is_not_retried(self):
        model = FakeModel([
            Exception("429 RESOURCE_EXHAUSTED")
        ])

        with self.assertRaises(QuotaReachedError):
            invoke_with_retry(model, "Test prompt")

        self.assertEqual(model.calls, 1)

    @patch("failure_handling.time.sleep")
    def test_temporary_error_then_success(self, mock_sleep):
        model = FakeModel([
            Exception("503 service unavailable"),
            "Successful response",
        ])

        result = invoke_with_retry(model, "Test prompt")

        self.assertEqual(result, "Successful response")
        self.assertEqual(model.calls, 2)
        mock_sleep.assert_called_once_with(1)

    @patch("failure_handling.time.sleep")
    def test_temporary_error_stops_after_three_attempts(
        self,
        mock_sleep,
    ):
        model = FakeModel([
            Exception("503 service unavailable"),
            Exception("503 service unavailable"),
            Exception("503 service unavailable"),
        ])

        with self.assertRaises(AIServiceError):
            invoke_with_retry(model, "Test prompt")

        self.assertEqual(model.calls, 3)
        self.assertEqual(mock_sleep.call_count, 2)

    def test_other_error_is_not_retried(self):
        model = FakeModel([
            Exception("Invalid settings")
        ])

        with self.assertRaises(AIServiceError):
            invoke_with_retry(model, "Test prompt")

        self.assertEqual(model.calls, 1)


if __name__ == "__main__":
    unittest.main()