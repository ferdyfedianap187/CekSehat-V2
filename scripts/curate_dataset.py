"""Kurasi dan peningkatan variasi pola gejala dataset CekSehat.

Prinsip:
1. Menghapus duplikasi masif pada 20 penyakit CekSehat di Training.csv.
2. Menambahkan variasi presentasi klinis terstruktur berdasarkan referensi medis
   (MedlinePlus, WHO, NHS) — BUKAN data pasien nyata dan bukan noise acak.
3. Memisahkan pola Testing.csv agar 0% bocor ke Training.csv.
4. Mempertahankan 132 kolom fitur asli + prognosis serta 21 penyakit lain apa adanya.
"""
import pandas as pd

from app.diseases import DISEASES, LABELS
from app.ml.data import ROOT, TARGET, TEST_CSV, TRAIN_CSV, load_raw, to_features
from app.symptoms import IDS, SYMPTOMS

SID_TO_COL = {s.id: s.columns[0] for s in SYMPTOMS}

# Variasi klinis terstruktur (train_variants, test_variants) per penyakit.
# Setiap item adalah tuple ID gejala (app.symptoms.IDS) yang aktif (=1).
CURATED_VARIANTS = {
    "Bronchial Asthma": {
        "train": [
            ("cough", "breathlessness", "phlegm", "mucoid_sputum"),
            ("cough", "breathlessness", "chest_pain"),
            ("cough", "breathlessness", "fatigue"),
            ("breathlessness", "chest_pain", "fatigue"),
            ("cough", "breathlessness", "phlegm", "chest_pain"),
            ("cough", "breathlessness", "throat_irritation"),
        ],
        "test": [
            ("cough", "breathlessness", "fatigue", "phlegm"),
            ("breathlessness", "cough", "mucoid_sputum"),
            ("cough", "breathlessness", "chest_pain", "mucoid_sputum"),
        ],
    },
    "Common Cold": {
        "train": [
            ("runny_nose", "continuous_sneezing", "congestion", "throat_irritation"),
            ("runny_nose", "continuous_sneezing", "cough", "throat_irritation"),
            ("runny_nose", "congestion", "headache", "fatigue"),
            ("continuous_sneezing", "runny_nose", "throat_irritation", "fever"),
            ("runny_nose", "congestion", "cough", "redness_of_eyes"),
        ],
        "test": [
            ("runny_nose", "continuous_sneezing", "congestion", "cough"),
            ("throat_irritation", "runny_nose", "congestion", "fatigue"),
            ("continuous_sneezing", "runny_nose", "headache", "throat_irritation"),
        ],
    },
    "Pneumonia": {
        "train": [
            ("fever", "cough", "phlegm", "rusty_sputum", "breathlessness", "chest_pain"),
            ("fever", "chills", "cough", "breathlessness", "chest_pain", "fatigue"),
            ("fever", "cough", "phlegm", "breathlessness", "fast_heart_rate"),
            ("fever", "chills", "sweating", "cough", "rusty_sputum", "breathlessness"),
            ("fever", "cough", "phlegm", "chest_pain", "fatigue", "fast_heart_rate"),
            ("fever", "chills", "cough", "phlegm", "breathlessness", "sweating"),
        ],
        "test": [
            ("fever", "chills", "cough", "rusty_sputum", "breathlessness", "chest_pain"),
            ("fever", "cough", "phlegm", "breathlessness", "chest_pain", "fast_heart_rate"),
            ("fever", "sweating", "cough", "phlegm", "breathlessness", "fatigue"),
        ],
    },
    "Tuberculosis": {
        "train": [
            ("cough", "phlegm", "blood_in_sputum", "fever", "sweating", "weight_loss", "loss_of_appetite"),
            ("cough", "blood_in_sputum", "chest_pain", "weight_loss", "fatigue", "fever"),
            ("cough", "phlegm", "fever", "chills", "sweating", "weight_loss", "swelled_lymph_nodes"),
            ("cough", "blood_in_sputum", "breathlessness", "weight_loss", "loss_of_appetite", "fatigue"),
            ("cough", "phlegm", "chest_pain", "sweating", "weight_loss", "breathlessness"),
        ],
        "test": [
            ("cough", "blood_in_sputum", "fever", "sweating", "weight_loss", "fatigue"),
            ("cough", "phlegm", "blood_in_sputum", "chest_pain", "loss_of_appetite", "weight_loss"),
            ("cough", "fever", "sweating", "weight_loss", "swelled_lymph_nodes", "fatigue"),
        ],
    },
    "GERD": {
        "train": [
            ("acidity", "chest_pain", "abdominal_pain", "indigestion"),
            ("acidity", "chest_pain", "cough", "throat_irritation"),
            ("acidity", "abdominal_pain", "nausea", "vomiting"),
            ("acidity", "indigestion", "chest_pain", "nausea"),
            ("acidity", "abdominal_pain", "cough", "ulcers_on_tongue"),
        ],
        "test": [
            ("acidity", "chest_pain", "abdominal_pain", "nausea"),
            ("acidity", "indigestion", "throat_irritation", "cough"),
            ("acidity", "chest_pain", "vomiting", "indigestion"),
        ],
    },
    "Gastroenteritis": {
        "train": [
            ("diarrhoea", "vomiting", "nausea", "abdominal_pain", "dehydration"),
            ("diarrhoea", "nausea", "abdominal_pain", "fever", "fatigue"),
            ("diarrhoea", "vomiting", "dehydration", "sunken_eyes", "fatigue"),
            ("diarrhoea", "vomiting", "abdominal_pain", "fever"),
            ("diarrhoea", "nausea", "dehydration", "sunken_eyes"),
            ("diarrhoea", "vomiting", "nausea", "dehydration", "fatigue"),
            ("diarrhoea", "abdominal_pain", "dehydration", "sunken_eyes"),
        ],
        "test": [
            ("diarrhoea", "vomiting", "nausea", "dehydration"),
            ("diarrhoea", "abdominal_pain", "vomiting", "fever"),
            ("diarrhoea", "nausea", "dehydration", "fatigue"),
        ],
    },
    "Peptic ulcer diseae": {
        "train": [
            ("abdominal_pain", "indigestion", "acidity", "nausea", "loss_of_appetite"),
            ("abdominal_pain", "vomiting", "loss_of_appetite", "indigestion"),
            ("abdominal_pain", "indigestion", "passage_of_gases", "nausea"),
            ("abdominal_pain", "acidity", "vomiting", "passage_of_gases"),
            ("abdominal_pain", "loss_of_appetite", "nausea", "weight_loss"),
            ("abdominal_pain", "indigestion", "acidity", "passage_of_gases", "loss_of_appetite"),
        ],
        "test": [
            ("abdominal_pain", "indigestion", "loss_of_appetite", "nausea"),
            ("abdominal_pain", "acidity", "indigestion", "vomiting"),
            ("abdominal_pain", "passage_of_gases", "loss_of_appetite", "acidity"),
        ],
    },
    "Dengue": {
        "train": [
            ("fever", "headache", "pain_behind_eyes", "muscle_pain", "joint_pain", "skin_rash"),
            ("fever", "headache", "nausea", "vomiting", "loss_of_appetite", "red_spots"),
            ("fever", "pain_behind_eyes", "joint_pain", "muscle_pain", "fatigue", "red_spots"),
            ("fever", "chills", "headache", "back_pain", "joint_pain", "skin_rash", "nausea"),
        ],
        "test": [
            ("fever", "headache", "pain_behind_eyes", "muscle_pain", "red_spots"),
            ("fever", "joint_pain", "back_pain", "nausea", "skin_rash", "fatigue"),
            ("fever", "pain_behind_eyes", "nausea", "vomiting", "joint_pain"),
        ],
    },
    "Malaria": {
        "train": [
            ("fever", "chills", "sweating", "headache", "nausea", "muscle_pain"),
            ("fever", "chills", "sweating", "fatigue", "headache", "vomiting"),
            ("fever", "chills", "sweating", "muscle_pain", "diarrhoea", "nausea"),
            ("fever", "chills", "headache", "muscle_pain", "fatigue", "loss_of_appetite"),
        ],
        "test": [
            ("fever", "chills", "sweating", "headache", "muscle_pain"),
            ("fever", "chills", "sweating", "nausea", "vomiting", "fatigue"),
            ("fever", "chills", "sweating", "headache", "diarrhoea"),
        ],
    },
    "Typhoid": {
        "train": [
            ("fever", "abdominal_pain", "headache", "fatigue", "constipation", "loss_of_appetite"),
            ("fever", "abdominal_pain", "diarrhoea", "nausea", "vomiting", "fatigue"),
            ("fever", "chills", "headache", "abdominal_pain", "loss_of_appetite", "constipation"),
            ("fever", "fatigue", "headache", "abdominal_pain", "diarrhoea", "loss_of_appetite"),
            ("fever", "chills", "abdominal_pain", "nausea", "constipation", "fatigue"),
            ("fever", "headache", "nausea", "vomiting", "abdominal_pain", "constipation"),
        ],
        "test": [
            ("fever", "abdominal_pain", "constipation", "headache", "loss_of_appetite"),
            ("fever", "abdominal_pain", "diarrhoea", "fatigue", "headache"),
            ("fever", "chills", "abdominal_pain", "nausea", "loss_of_appetite"),
        ],
    },
    "Chicken pox": {
        "train": [
            ("fever", "itching", "skin_rash", "red_spots", "fatigue", "loss_of_appetite"),
            ("fever", "itching", "skin_rash", "blister", "headache", "fatigue"),
            ("fever", "skin_rash", "red_spots", "blister", "swelled_lymph_nodes"),
            ("itching", "skin_rash", "red_spots", "fatigue", "headache"),
            ("fever", "itching", "blister", "loss_of_appetite", "swelled_lymph_nodes"),
            ("fever", "itching", "skin_rash", "red_spots", "headache"),
        ],
        "test": [
            ("fever", "itching", "skin_rash", "blister", "red_spots"),
            ("fever", "itching", "skin_rash", "fatigue", "swelled_lymph_nodes"),
            ("itching", "skin_rash", "blister", "fatigue", "loss_of_appetite"),
        ],
    },
    "hepatitis A": {
        "train": [
            ("yellow_skin", "yellow_eyes", "dark_urine", "nausea", "loss_of_appetite", "fatigue"),
            ("fever", "yellow_skin", "yellow_eyes", "dark_urine", "abdominal_pain", "vomiting"),
            ("yellow_eyes", "dark_urine", "nausea", "abdominal_pain", "loss_of_appetite", "joint_pain"),
        ],
        "test": [
            ("yellow_skin", "yellow_eyes", "dark_urine", "fatigue", "abdominal_pain"),
            ("fever", "yellow_eyes", "dark_urine", "nausea", "loss_of_appetite"),
            ("yellow_skin", "dark_urine", "vomiting", "abdominal_pain", "muscle_pain"),
        ],
    },
    "Acne": {
        "train": [
            ("pus_pimples", "blackheads", "skin_rash"),
            ("pus_pimples", "blackheads", "scarring"),
            ("pus_pimples", "skin_rash", "scarring"),
            ("blackheads", "pus_pimples", "skin_rash", "scarring"),
            ("pus_pimples", "blackheads", "itching"),
            ("pus_pimples", "blackheads"),
            ("blackheads", "skin_rash", "scarring"),
        ],
        "test": [
            ("pus_pimples", "blackheads", "skin_rash", "itching"),
            ("pus_pimples", "scarring", "itching"),
            ("blackheads", "pus_pimples", "scarring"),
        ],
    },
    "Psoriasis": {
        "train": [
            ("skin_rash", "skin_peeling", "silver_scales", "itching"),
            ("skin_rash", "skin_peeling", "silver_scales", "joint_pain"),
            ("skin_rash", "silver_scales", "nail_dents", "inflamed_nails"),
            ("skin_peeling", "silver_scales", "joint_pain", "itching"),
            ("skin_rash", "skin_peeling", "nail_dents", "joint_pain"),
        ],
        "test": [
            ("skin_rash", "skin_peeling", "silver_scales", "nail_dents"),
            ("skin_rash", "silver_scales", "joint_pain", "inflamed_nails"),
            ("skin_peeling", "silver_scales", "itching", "inflamed_nails"),
        ],
    },
    "Impetigo": {
        "train": [
            ("skin_rash", "blister", "yellow_crust", "sore_around_nose"),
            ("blister", "yellow_crust", "sore_around_nose", "itching"),
            ("skin_rash", "blister", "yellow_crust", "fever"),
            ("skin_rash", "yellow_crust", "sore_around_nose", "itching"),
            ("blister", "yellow_crust", "fever", "skin_rash"),
            ("skin_rash", "blister", "sore_around_nose", "fever"),
        ],
        "test": [
            ("skin_rash", "blister", "yellow_crust", "itching"),
            ("blister", "yellow_crust", "sore_around_nose", "fever"),
            ("skin_rash", "yellow_crust", "sore_around_nose", "fever"),
        ],
    },
    "Fungal infection": {
        "train": [
            ("itching", "skin_rash", "nodal_skin_eruptions", "dischromic_patches"),
            ("itching", "skin_rash", "dischromic_patches", "skin_peeling"),
            ("itching", "nodal_skin_eruptions", "dischromic_patches"),
            ("itching", "skin_rash", "nodal_skin_eruptions"),
            ("itching", "dischromic_patches", "skin_peeling"),
            ("skin_rash", "nodal_skin_eruptions", "dischromic_patches", "skin_peeling"),
            ("itching", "skin_rash", "skin_peeling"),
        ],
        "test": [
            ("itching", "nodal_skin_eruptions", "dischromic_patches", "skin_peeling"),
            ("itching", "skin_rash", "nodal_skin_eruptions", "skin_peeling"),
            ("skin_rash", "dischromic_patches", "itching"),
        ],
    },
    "Diabetes": {
        "train": [
            ("excessive_hunger", "polyuria", "weight_loss", "fatigue", "blurred_vision"),
            ("excessive_hunger", "polyuria", "irregular_sugar_level", "fatigue"),
            ("polyuria", "weight_loss", "fatigue", "blurred_vision", "restlessness"),
            ("excessive_hunger", "polyuria", "obesity", "irregular_sugar_level", "fatigue"),
            ("polyuria", "excessive_hunger", "blurred_vision", "irregular_sugar_level"),
            ("excessive_hunger", "weight_loss", "irregular_sugar_level", "fatigue", "restlessness"),
        ],
        "test": [
            ("excessive_hunger", "polyuria", "weight_loss", "irregular_sugar_level"),
            ("polyuria", "fatigue", "blurred_vision", "irregular_sugar_level"),
            ("excessive_hunger", "polyuria", "fatigue", "blurred_vision"),
        ],
    },
    "Hypertension": {
        "train": [
            ("headache", "dizziness", "blurred_vision", "fatigue"),
            ("headache", "dizziness", "loss_of_balance", "lack_of_concentration"),
            ("headache", "chest_pain", "dizziness", "fast_heart_rate"),
            ("dizziness", "blurred_vision", "lack_of_concentration", "headache"),
            ("headache", "dizziness", "fast_heart_rate", "fatigue"),
            ("headache", "loss_of_balance", "chest_pain", "dizziness"),
        ],
        "test": [
            ("headache", "dizziness", "blurred_vision", "lack_of_concentration"),
            ("headache", "chest_pain", "dizziness", "blurred_vision"),
            ("dizziness", "loss_of_balance", "fatigue", "headache"),
        ],
    },
    "Hypothyroidism": {
        "train": [
            ("fatigue", "weight_gain", "cold_hands_and_feet", "depression", "puffy_face"),
            ("fatigue", "weight_gain", "cold_hands_and_feet", "brittle_nails", "abnormal_menstruation"),
            ("fatigue", "weight_gain", "enlarged_thyroid", "puffy_face", "dizziness"),
            ("weight_gain", "cold_hands_and_feet", "swollen_extremities", "brittle_nails", "fatigue"),
            ("fatigue", "enlarged_thyroid", "weight_gain", "depression", "mood_swings"),
            ("cold_hands_and_feet", "weight_gain", "puffy_face", "swollen_extremities", "abnormal_menstruation"),
        ],
        "test": [
            ("fatigue", "weight_gain", "cold_hands_and_feet", "enlarged_thyroid", "brittle_nails"),
            ("fatigue", "weight_gain", "puffy_face", "swollen_extremities", "depression"),
            ("weight_gain", "cold_hands_and_feet", "enlarged_thyroid", "abnormal_menstruation", "fatigue"),
        ],
    },
    "Migraine": {
        "train": [
            ("headache", "nausea", "blurred_vision", "stiff_neck"),
            ("headache", "nausea", "vomiting", "blurred_vision", "irritability"),
            ("headache", "blurred_vision", "dizziness", "nausea"),
            ("headache", "stiff_neck", "blurred_vision", "depression", "irritability"),
        ],
        "test": [
            ("headache", "nausea", "blurred_vision", "irritability"),
            ("headache", "nausea", "vomiting", "stiff_neck"),
            ("headache", "blurred_vision", "dizziness", "irritability"),
        ],
    },
}


def _make_row(feature_cols, label, active_sids):
    row = {c: 0 for c in feature_cols}
    for sid in active_sids:
        row[SID_TO_COL[sid]] = 1
    row[TARGET] = label
    return row


def main():
    raw_train = load_raw(TRAIN_CSV)
    raw_test = load_raw(TEST_CSV)
    feature_cols = [c for c in raw_train.columns if c != TARGET]

    # Pisahkan penyakit di luar cakupan 20 penyakit agar tidak berubah
    other_train = raw_train[~raw_train[TARGET].isin(LABELS)].copy()
    other_test = raw_test[~raw_test[TARGET].isin(LABELS)].copy()

    # Ambil pola unik awal untuk 20 penyakit dari Training.csv
    scope_train = raw_train[raw_train[TARGET].isin(LABELS)].drop_duplicates().copy()

    # Kumpulkan himpunan vektor 76-fitur dari test yang akan di-holdout agar TIDAK bocor ke train
    test_rows = []
    test_vectors = set()
    for label in LABELS:
        for sids in CURATED_VARIANTS[label]["test"]:
            row = _make_row(feature_cols, label, sids)
            vec = tuple(to_features(pd.DataFrame([row]))[list(IDS)].iloc[0])
            test_vectors.add(vec)
            test_rows.append(row)

    # Bangun pola unik training: mulai dari pola unik asli yang tidak bentrok dengan test,
    # lalu tambahkan variasi terkurasi hingga tiap penyakit seimbang dan bebas duplikat.
    train_rows = []
    seen_vectors = set(test_vectors)

    for label in LABELS:
        existing = scope_train[scope_train[TARGET] == label]
        existing_feats = to_features(existing)
        kept = 0
        for idx, (_, orig_row) in enumerate(existing.iterrows()):
            vec = tuple(existing_feats[list(IDS)].iloc[idx])
            if vec in seen_vectors:
                continue
            seen_vectors.add(vec)
            train_rows.append(orig_row.to_dict())
            kept += 1

        for sids in CURATED_VARIANTS[label]["train"]:
            row = _make_row(feature_cols, label, sids)
            vec = tuple(to_features(pd.DataFrame([row]))[list(IDS)].iloc[0])
            if vec in seen_vectors:
                continue
            seen_vectors.add(vec)
            train_rows.append(row)
            kept += 1

    new_train = pd.concat([pd.DataFrame(train_rows, columns=raw_train.columns), other_train], ignore_index=True)
    new_test = pd.concat([pd.DataFrame(test_rows, columns=raw_test.columns), other_test], ignore_index=True)

    new_train.to_csv(TRAIN_CSV, index=False)
    new_test.to_csv(TEST_CSV, index=False)
    print(f"Saved Training.csv: {len(new_train)} rows; Testing.csv: {len(new_test)} rows")


if __name__ == "__main__":
    main()
