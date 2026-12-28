"""Demo singkat. Jalankan: python -m examples.prediction_demo"""
from app.diseases import BY_LABEL
from app.nlp import analyze
from app.screening_validation import assess

result = analyze("Saya demam tinggi, batuk, dan merasa mual tapi tidak muntah")
print("Deteksi:", result.status)
evidence = {sid: {"positive": True, "negative": False}.get(status) for sid, status in result.status.items()}
outcome = assess(evidence)
if outcome["ok"]:
    print("Pola paling sesuai:", BY_LABEL[outcome["ranking"][0][0]]["name"])
else:
    print("Belum cukup:", " ".join(outcome["reasons"]))
