import argparse
import csv
import json
import math
import statistics
from datetime import date
from pathlib import Path

from passenger_model import (
    FORECAST_MONTHS, MODEL_KIND, last_year_passengers, predict_passengers, shift_month,
)

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "data" / "enplaned.csv"
START = date(2022, 1, 1)
SOURCE = "https://fred.stlouisfed.org/series/ENPLANED"


def read_series(path):
    series = {}
    with path.open(newline="", encoding="utf-8-sig") as csv_file:
        for row in csv.DictReader(csv_file):
            month = date.fromisoformat(row["observation_date"])
            if month < START or row["ENPLANED"] in ("", "."):
                continue
            thousands = float(row["ENPLANED"])
            if month.day != 1 or month in series or not math.isfinite(thousands) or thousands <= 0:
                raise ValueError(f"Observasi bulanan tidak valid: {row}")
            series[month] = round(thousands * 1000)

    rows = sorted(series.items())
    if len(rows) < 36 or rows[0][0] != START:
        raise ValueError("Diperlukan minimal 36 bulan data sejak Januari 2022.")
    for previous, current in zip(rows, rows[1:]):
        if shift_month(previous[0], 1) != current[0]:
            raise ValueError(f"Data tidak lengkap sebelum {current[0]:%Y-%m}.")
    return rows


def fit(rows):
    actual = dict(rows)
    pairs = [
        (actual[shift_month(month, -12)], passengers)
        for month, passengers in rows[12:]
    ]
    slope, intercept = statistics.linear_regression(*zip(*pairs))
    return {
        "schema_version": 1,
        "model": MODEL_KIND,
        "source": SOURCE,
        "start_month": f"{rows[0][0]:%Y-%m}",
        "last_observed_month": f"{rows[-1][0]:%Y-%m}",
        "training_pairs": len(pairs),
        "slope": slope,
        "intercept": intercept,
        "last_year_counts": {f"{month:%Y-%m}": count for month, count in rows[-12:]},
    }


def evaluate(rows):
    training, holdout = rows[:-FORECAST_MONTHS], rows[-FORECAST_MONTHS:]
    fitted = fit(training)
    errors = [predict_passengers(fitted, month) - count for month, count in holdout]
    return {
        "train_months": len(training),
        "train_pairs": fitted["training_pairs"],
        "test_months": len(holdout),
        "test_start": f"{holdout[0][0]:%Y-%m}",
        "test_end": f"{holdout[-1][0]:%Y-%m}",
        "mae_passengers": round(statistics.mean(map(abs, errors))),
        "rmse_passengers": round(math.sqrt(statistics.mean(error ** 2 for error in errors))),
        "seasonal_naive_mae_passengers": round(statistics.mean(
            abs(last_year_passengers(fitted, month) - count) for month, count in holdout
        )),
    }


def main():
    parser = argparse.ArgumentParser(description="Latih ulang regresi jumlah penumpang bulanan.")
    parser.add_argument("--data", type=Path, default=DATASET)
    args = parser.parse_args()
    try:
        rows = read_series(args.data)
        metrics = evaluate(rows)
        model = fit(rows)
        model["evaluation"] = metrics
        contents = json.dumps(model, indent=2, allow_nan=False) + "\n"
        (ROOT / "model.json").write_text(contents, encoding="utf-8")
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"Pelatihan gagal: {error}\n")

    print(json.dumps(metrics, indent=2))
    print(f"Model tersimpan di {ROOT / 'model.json'}")


if __name__ == "__main__":
    main()
