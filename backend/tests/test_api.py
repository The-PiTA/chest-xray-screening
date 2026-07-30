import unittest
from fastapi.testclient import TestClient
from app.main import app


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_health(self):
        self.assertEqual(self.client.get("/health").status_code, 200)

    def test_sample_study_has_findings(self):
        response = self.client.get("/api/studies/sample")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["mode"], "sample_fixture")
        self.assertGreaterEqual(len(response.json()["findings"]), 1)

    def test_frontend_is_served(self):
        self.assertIn("Tầm soát X-ray", self.client.get("/").text)
