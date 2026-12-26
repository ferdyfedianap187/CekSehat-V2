symptom_mapping = {
    "demam": "high_fever",
    "demam tinggi": "high_fever",
    "sakit kepala": "headache",
    "pusing": "dizziness",
    "batuk": "cough",
    "mual": "nausea",
    "muntah": "vomiting",
    "sesak napas": "breathlessness",
    "badan lemas": "malaise",
    "nyeri sendi": "joint_pain"
}

def detect_symptoms(user_input):
    user_input = user_input.lower()

    detected = []

    for keyword, feature in symptom_mapping.items():
        if keyword in user_input:
            detected.append(feature)

    return list(set(detected))