from symptom_mapping import detect_symptoms
from flask import Flask, render_template, request

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/skrining", methods=["POST"])
def skrining():
    keluhan = request.form.get("keluhan")

    gejala = detect_symptoms(keluhan)

    return f"""
        Keluhan: {keluhan}<br>
        Gejala terdeteksi: {gejala}
    """

if __name__ == "__main__":
    app.run(debug=True)
