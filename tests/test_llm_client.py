import unittest
import httpx

from types import SimpleNamespace
from unittest.mock import patch, call
from openai import APIConnectionError

from llm_client import ask_ai


class TestLLMClient(unittest.TestCase):

    def test_retry_after_connection_error(self):

        error = APIConnectionError(
            request=httpx.Request(
                "POST", "https://example.com"
            )
        )

        response = SimpleNamespace(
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
            "llm_client.client.chat.completions.create",
            side_effect=[error, response],
        ) as mock_create:

            with patch("llm_client.time.sleep"):
                result = ask_ai("Test complaint")

        self.assertEqual(result, "Success")
        self.assertEqual(mock_create.call_count, 2)


    def test_all_attempts_fail(self):

        error = APIConnectionError(
            request=httpx.Request(
                "POST", "https://example.com"
            )
        )

        with patch(
            "llm_client.client.chat.completions.create",
            side_effect=error,
        ) as mock_create:

            with patch(
                "llm_client.time.sleep"
            ) as mock_sleep:

                result = ask_ai("Test complaint")

        self.assertIsNone(result)
        self.assertEqual(mock_create.call_count, 3)
        self.assertEqual(mock_sleep.call_count, 2)


    def test_exponential_backoff_with_jitter(self):

        error = APIConnectionError(
            request=httpx.Request(
                "POST", "https://example.com"
            )
        )

        with patch(
            "llm_client.client.chat.completions.create",
            side_effect=error,
        ) as mock_create:

            with patch(
                "llm_client.time.sleep"
            ) as mock_sleep:

                with patch(
                    "llm_client.random.uniform",
                    return_value=0.5,
                ):
                    result = ask_ai("Test complaint")

        self.assertIsNone(result)
        self.assertEqual(mock_create.call_count, 3)

        self.assertEqual(
            mock_sleep.call_args_list,
            [call(2.5), call(4.5)]
        )


if __name__ == "__main__":
    unittest.main()