"""Antarmuka lama deteksi gejala (dipertahankan untuk contoh dan notebook)."""
from .nlp import POSITIVE, analyze


def detect_symptoms(user_input):
    """Daftar id gejala yang dinyatakan POSITIF dalam kalimat."""
    return analyze(user_input).ids(POSITIVE)
