from app.followup_questions import followup_questions
from app.predict import predict_disease
from app.screening_validation import validate_symptoms
from app.symptom_mapping import detect_symptoms

teks = input("Ceritakan keluhan kamu: ")
gejala = detect_symptoms(teks)
print("\nGejala terdeteksi:", gejala)

jawaban = {}
for item in gejala:
    if item not in followup_questions:
        continue

    print("\n" + followup_questions[item])
    while True:
        respons = input("Jawab (ya/tidak): ").lower().strip()
        if respons in ["ya", "tidak"]:
            break
        print("Jawaban harus ya atau tidak.")
    jawaban[item] = respons

gejala_akhir = [item for item, respons in jawaban.items() if respons == "ya"]
print("\n===== HASIL SKRINING AWAL =====")
print("Jawaban pengguna:", jawaban)
print("Gejala terkonfirmasi:", gejala_akhir)

valid, pesan = validate_symptoms(gejala_akhir)
print("\nStatus skrining:", pesan)
if valid:
    print("Kemungkinan kondisi berdasarkan model:", predict_disease(gejala_akhir))
else:
    print("Prediksi belum dapat ditampilkan.")
