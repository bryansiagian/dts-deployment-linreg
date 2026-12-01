from pathlib import Path
import json

from flask import Flask, render_template, request

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 4096

with Path(__file__).with_name("model.json").open(encoding="utf-8") as model_file:
    model = json.load(model_file)


def estimate_cost(age, sex, smoker):
    age_scaled = (age - 40) / 20
    smoking = int(smoker == "yes")
    features = (1, age_scaled, age_scaled ** 2, int(sex == "male"),
                smoking, age_scaled * smoking)
    return max(0, sum(weight * value for weight, value in
                      zip(model["coefficients"], features, strict=True)))


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/predict")
def predict():
    form = request.form
    try:
        age = int(form.get("age", ""))
    except ValueError:
        age = 0

    sex = form.get("sex")
    smoker = form.get("smoker")
    if not 1 <= age <= 120 or sex not in ("female", "male") or smoker not in ("no", "yes"):
        return render_template(
            "index.html", form=form, error="Isi usia 1–120 tahun dan pilih setiap kategori."
        ), 400

    estimate = estimate_cost(age, sex, smoker)
    min_age, max_age = model["age_range"]
    return render_template(
        "index.html",
        form=form,
        estimate=f"{estimate:,.2f}",
        age_outside_training_range=not min_age <= age <= max_age,
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
