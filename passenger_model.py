import re
from datetime import date

MODEL_KIND = "monthly_passenger_linear_regression"
FORECAST_MONTHS = 12


def parse_month(value):
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}", value):
        raise ValueError("Gunakan format YYYY-MM.")
    return date.fromisoformat(f"{value}-01")


def month_index(month):
    return month.year * 12 + month.month - 1


def shift_month(month, steps):
    year, zero_based_month = divmod(month_index(month) + steps, 12)
    return date(year, zero_based_month + 1, 1)


def last_year_passengers(model, month):
    return model["last_year_counts"][f"{shift_month(month, -12):%Y-%m}"]


def predict_passengers(model, month):
    previous = last_year_passengers(model, month)
    return max(0, round(model["intercept"] + model["slope"] * previous))
