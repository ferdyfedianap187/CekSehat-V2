
from flask import Flask, render_template, request

from symptom_mapping import detect_symptoms
from followup_questions import followup_questions
from screening_validation import validate_symptoms
from predict import predict_disease


app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/skrining", methods=["POST"])
def skrining():
    keluhan = request.form.get("keluhan", "").strip()

    gejala = detect_symptoms(keluhan)

    pertanyaan = {
        item: followup_questions[item]
        for item in gejala
        if item in followup_questions
    }

    return render_template(
        "followup.html",
        keluhan=keluhan,
        pertanyaan=pertanyaan
    )


@app.route("/proses-followup", methods=["POST"])
def proses_followup():
    jawaban = request.form.to_dict()

    jawaban.pop("keluhan", None)

    gejala_akhir = [
        item for item, respons in jawaban.items()
        if respons == "ya"
    ]

    valid, pesan = validate_symptoms(gejala_akhir)

    if valid:
        hasil = predict_disease(gejala_akhir)
    else:
        hasil = None

    return render_template(
        "result.html",
        gejala=gejala_akhir,
        pesan=pesan,
        hasil=hasil
    )


if __name__ == "__main__":
    app.run(debug=True)
