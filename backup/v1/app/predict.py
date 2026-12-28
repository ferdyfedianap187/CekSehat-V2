from pathlib import Path

import joblib
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODEL_DIR = PROJECT_ROOT / "models"
model = joblib.load(MODEL_DIR / "ceksehat_model.pkl")
features = joblib.load(MODEL_DIR / "ceksehat_features.pkl")


def predict_disease(detected_symptoms):
    input_data = [0] * len(features)

    for symptom in detected_symptoms:
        if symptom in features:
            input_data[features.index(symptom)] = 1

    data = pd.DataFrame([input_data], columns=features)
    prediction = model.predict(data)

    return prediction[0]
