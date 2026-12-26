
from symptom_mapping import detect_symptoms
from followup_questions import followup_questions
from predict import predict_disease
from screening_validation import validate_symptoms

# 1. Menerima keluhan pengguna
teks = input("Ceritakan keluhan kamu: ")

# 2. Mendeteksi gejala awal
gejala = detect_symptoms(teks)

print("\nGejala terdeteksi:", gejala)

# 3. Mengumpulkan jawaban lanjutan
jawaban = {}

for item in gejala:
    if item in followup_questions:
        print("\n" + followup_questions[item])

        while True:
            respons = input("Jawab (ya/tidak): ").lower().strip()

            if respons in ["ya", "tidak"]:
                break

            print("Jawaban harus ya atau tidak.")

        jawaban[item] = respons

# 4. Menentukan gejala yang dikonfirmasi
gejala_akhir = [
    item for item, respons in jawaban.items()
    if respons == "ya"
]

# 5. Menampilkan hasil
print("\n===== HASIL SKRINING AWAL =====")
print("Jawaban pengguna:", jawaban)
print("Gejala terkonfirmasi:", gejala_akhir)

valid, pesan = validate_symptoms(gejala_akhir)

print("\nStatus skrining:", pesan)

if valid:
    hasil = predict_disease(gejala_akhir)
    print("Kemungkinan kondisi berdasarkan model:", hasil)
else:
    print("Prediksi belum dapat ditampilkan.")

# Saya demam tinggi, batuk, dan merasa mual