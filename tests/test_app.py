import unittest

from app import app


class PredictionTest(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_homepage(self):
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_predictions_use_retrained_weights(self):
        for smoker, expected in (("no", b"USD 4,050.06"), ("yes", b"USD 26,294.27")):
            with self.subTest(smoker=smoker):
                response = self.client.post(
                    "/predict", data={"age": 20, "sex": "male", "smoker": smoker}
                )
                self.assertEqual(response.status_code, 200)
                self.assertIn(expected, response.data)

    def test_age_outside_training_range_displays_notice(self):
        response = self.client.post(
            "/predict", data={"age": 70, "sex": "female", "smoker": "no"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"di luar rentang data pelatihan", response.data)

    def test_rejects_invalid_age(self):
        response = self.client.post(
            "/predict", data={"age": "invalid", "sex": "male", "smoker": "no"}
        )
        self.assertEqual(response.status_code, 400)
