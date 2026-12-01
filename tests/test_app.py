import re
import unittest

from app import FIRST_FORECAST, LAST_FORECAST, MODEL, app, passenger_count
from passenger_model import last_year_passengers, shift_month


class PassengerPredictionTest(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_homepage_lists_twelve_months(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        months = re.findall(rb'<option value="([0-9-]+)"', response.data)
        self.assertEqual(len(months), 12)
        self.assertEqual(months[0].decode(), f"{FIRST_FORECAST:%Y-%m}")
        self.assertEqual(months[-1].decode(), f"{LAST_FORECAST:%Y-%m}")

    def test_forecast_uses_last_year_count_and_trained_coefficients(self):
        for month in (FIRST_FORECAST, LAST_FORECAST):
            with self.subTest(month=month):
                previous = last_year_passengers(MODEL, month)
                estimate = max(0, round(MODEL["intercept"] + MODEL["slope"] * previous))
                response = self.client.post("/predict", data={"month": f"{month:%Y-%m}"})
                self.assertEqual(response.status_code, 200)
                self.assertIn(f"{passenger_count(estimate)} penumpang naik".encode(), response.data)

    def test_rejects_invalid_and_out_of_range_months(self):
        invalid = ("", "2026-13", f"{shift_month(FIRST_FORECAST, -1):%Y-%m}",
                   f"{shift_month(LAST_FORECAST, 1):%Y-%m}")
        for month in invalid:
            with self.subTest(month=month):
                response = self.client.post("/predict", data={"month": month})
                self.assertEqual(response.status_code, 400)
