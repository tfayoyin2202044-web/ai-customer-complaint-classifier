import unittest
import httpx

from types import SimpleNamespace
from unittest.mock import patch
from openai import APIConnectionError

from llm_client import ask_ai


class TestLLMClient(unittest.TestCase):

    def test_retry_after_connection_error(self):

        fake_error = APIConnectionError(
            request=httpx.Request(
                "POST", "https://example.com"
            )
        )

        fake_response = SimpleNamespace(
            usage=None,
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(
                        content="Success"
                    )
                )
            ]
        )

        with patch(
            "llm_client.client.chat.completions.create"
        ) as mock_request:

            mock_request.side_effect = [
                fake_error,
                fake_response
            ]

            with patch("llm_client.time.sleep"):
                result = ask_ai("Test complaint")

            self.assertEqual(result, "Success")
            self.assertEqual(mock_request.call_count, 2)

    def test_all_attempts_fail(self):

        fake_error = APIConnectionError(
            request=httpx.Request(
                "POST", "https://example.com"
            )
        )

        with patch(
            "llm_client.client.chat.completions.create"
        ) as mock_request:

            mock_request.side_effect = fake_error

            with patch("llm_client.time.sleep") as mock_sleep:
                result = ask_ai("Test complaint")

            self.assertIsNone(result)
            self.assertEqual(mock_request.call_count, 3)
            self.assertEqual(mock_sleep.call_count, 2)


if __name__ == "__main__":
    unittest.main()