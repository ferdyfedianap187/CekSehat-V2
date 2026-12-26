from app.predict import predict_disease
from app.symptom_mapping import detect_symptoms

teks = "Saya demam tinggi, batuk, dan merasa mual"
gejala = detect_symptoms(teks)
hasil = predict_disease(gejala)

print("Gejala:", gejala)
print("Hasil prediksi:", hasil)
