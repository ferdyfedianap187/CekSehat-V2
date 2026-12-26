from symptom_mapping import detect_symptoms
from predict import predict_disease

teks = "Saya demam tinggi, batuk, dan merasa mual"

gejala = detect_symptoms(teks)
hasil = predict_disease(gejala)

print("Gejala:", gejala)
print("Hasil prediksi:", hasil)