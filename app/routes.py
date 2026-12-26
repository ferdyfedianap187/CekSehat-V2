from flask import Blueprint, render_template, request

from .followup_questions import followup_questions
from .predict import predict_disease
from .screening_validation import validate_symptoms
from .symptom_mapping import detect_symptoms

main = Blueprint("main", __name__)


@main.route("/")
def home():
    return render_template("index.html")


@main.route("/skrining", methods=["POST"])
def skrining():
    keluhan = request.form.get("keluhan", "").strip()
    gejala = detect_symptoms(keluhan)

    pertanyaan = {
        item: followup_questions[item]
        for item in gejala
        if item in followup_questions
    }

    return render_template(
        "index.html",
        keluhan=keluhan,
        pertanyaan=pertanyaan,
        tahap="followup",
    )


@main.route("/proses-followup", methods=["POST"])
def proses_followup():
    jawaban = request.form.to_dict()
    jawaban.pop("keluhan", None)

    gejala_akhir = [
        item for item, respons in jawaban.items()
        if respons == "ya"
    ]

    valid, pesan = validate_symptoms(gejala_akhir)
    hasil = predict_disease(gejala_akhir) if valid else None

    return render_template(
        "result.html",
        gejala=gejala_akhir,
        pesan=pesan,
        hasil=hasil,
    )
