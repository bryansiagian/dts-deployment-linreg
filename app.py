import json
from pathlib import Path

from flask import Flask, render_template, request

from passenger_model import FORECAST_MONTHS, last_year_passengers, parse_month, predict_passengers, shift_month

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 4096

MODEL = json.loads(Path(__file__).with_name("model.json").read_text(encoding="utf-8"))
LAST_OBSERVED = parse_month(MODEL["last_observed_month"])
FIRST_FORECAST = shift_month(LAST_OBSERVED, 1)
LAST_FORECAST = shift_month(LAST_OBSERVED, FORECAST_MONTHS)
MONTHS = (
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember",
)


def month_label(month):
    return f"{MONTHS[month.month - 1]} {month.year}"


@app.template_filter("passenger_count")
def passenger_count(value):
    return f"{value:,}".replace(",", ".")


@app.get("/")
def index():
    return render_forecast()


@app.post("/predict")
def predict():
    value = request.form.get("month", "")
    try:
        month = parse_month(value)
    except ValueError:
        return render_forecast(error="Pilih bulan yang valid."), 400

    if not FIRST_FORECAST <= month <= LAST_FORECAST:
        return render_forecast(error="Pilih bulan dalam rentang prakiraan yang tersedia."), 400

    prediction = predict_passengers(MODEL, month)
    return render_forecast(selected=month, prediction=prediction)


def render_forecast(selected=FIRST_FORECAST, prediction=None, error=None):
    return render_template(
        "index.html",
        model=MODEL,
        months=[shift_month(FIRST_FORECAST, index) for index in range(FORECAST_MONTHS)],
        month_label=month_label,
        last_observed=LAST_OBSERVED,
        baseline=last_year_passengers(MODEL, selected),
        selected=selected,
        prediction=prediction,
        error=error,
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
