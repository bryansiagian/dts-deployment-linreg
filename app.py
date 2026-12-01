from pathlib import Path
import pickle

from flask import Flask, render_template, request

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 4096

with Path(__file__).with_name("model.pkl").open("rb") as model_file:
    model = pickle.load(model_file)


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

    features = [age, int(sex == "female"), int(sex == "male"),
                int(smoker == "no"), int(smoker == "yes")]
    estimate = float(model.predict([features])[0])
    return render_template("index.html", form=form, estimate=f"{estimate:.2f}")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
