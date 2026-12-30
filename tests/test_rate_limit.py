import time
import unittest

from collections import deque
from unittest.mock import patch
from fastapi.testclient import TestClient

from app.main import app
from app.rate_limit import check_rate_limit


client = TestClient(app)


class TestRateLimit(unittest.TestCase):

    def test_rate_limit_exceeded(self):

        with patch("app.rate_limit.request_times", deque()):

            with patch(
                "app.routers.ai.ask_ai",
                return_value=(
                    '{"category": "delivery", '
                    '"urgency": "high", '
                    '"summary": "Late delivery"}'
                )
            ) as mock_ai:

                for i in range(5):
                    response = client.post(
                        "/ai/classify-complaint",
                        json={"message": "My order is late"}
                    )

                    self.assertEqual(response.status_code, 200)

                response = client.post(
                    "/ai/classify-complaint",
                    json={"message": "My order is late"}
                )

                self.assertEqual(response.status_code, 429)
                self.assertEqual(mock_ai.call_count, 5)

    def test_rate_limit_expires(self):

        old_time = time.monotonic() - 61
        old_requests = deque([old_time] * 5)

        with patch(
            "app.rate_limit.request_times",
            old_requests
        ):
            check_rate_limit()

            self.assertEqual(len(old_requests), 1)


if __name__ == "__main__":
    unittest.main()