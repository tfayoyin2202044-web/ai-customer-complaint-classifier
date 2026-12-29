import unittest

from unittest.mock import patch
from fastapi.testclient import TestClient
from app.main import app


client = TestClient(app)


class TestAPI(unittest.TestCase):

    def test_health_endpoint(self):
        response = client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {"status": "healthy"}
        )

    def test_root_endpoint(self):
        response = client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {"message": "AI Customer Complaint Classifier API is running."}
        )

    def test_empty_complaint(self):
        response = client.post(
            "/ai/classify-complaint",
            json={"message": ""}
        )

        self.assertEqual(response.status_code, 422)

    def test_missing_message(self):
        response = client.post(
            "/ai/classify-complaint",
            json={}
        )

        self.assertEqual(response.status_code, 422)

    def test_complaint_too_long(self):
        response = client.post(
            "/ai/classify-complaint",
            json={"message": "a" * 4001}
        )

        self.assertEqual(response.status_code, 422)

    def test_successful_classification(self):

        with patch(
            "app.routers.ai.ask_ai",
            return_value=(
                '{"category": "delivery", '
                '"urgency": "high", '
                '"summary": "Late delivery"}'
            )
        ) as mock_ai:

            response = client.post(
                "/ai/classify-complaint",
                json={"message": "My order has not arrived."}
            )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.json(),
            {
                "category": "delivery",
                "urgency": "high",
                "summary": "Late delivery"
            }
        )

        self.assertEqual(mock_ai.call_count, 1)

    def test_ai_service_failure(self):

        with patch(
            "app.routers.ai.ask_ai",
            return_value=None
        ):
            response = client.post(
                "/ai/classify-complaint",
                json={"message": "My order has not arrived."}
            )

        self.assertEqual(response.status_code, 502)

    def test_invalid_ai_json(self):

        with patch(
            "app.routers.ai.ask_ai",
            return_value="This is not valid JSON"
        ):
            response = client.post(
                "/ai/classify-complaint",
                json={"message": "My order has not arrived."}
            )

        self.assertEqual(response.status_code, 502)

    def test_invalid_ai_category(self):

        with patch(
            "app.routers.ai.ask_ai",
            return_value=(
                '{"category": "unknown", '
                '"urgency": "high", '
                '"summary": "Test complaint"}'
            )
        ):
            response = client.post(
                "/ai/classify-complaint",
                json={"message": "My order has not arrived."}
            )

        self.assertEqual(response.status_code, 502)


if __name__ == "__main__":
    unittest.main()