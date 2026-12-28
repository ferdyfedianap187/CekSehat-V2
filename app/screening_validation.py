"""Menentukan apakah informasi cukup untuk menampilkan hasil.

Tidak ada syarat "minimal 3 gejala". Keputusan mempertimbangkan jawaban ya,
tidak, tidak diketahui, kecocokan pola, dan keterbatasan model.
Ambang ditetapkan sebagai aturan rekayasa (lihat reports/evaluation.md untuk
perilakunya), bukan ambang klinis.
"""
from .predict import load_model, rank
from .symptoms import IDS

MIN_CONFIRMED = 2        # satu gejala tunggal tidak dapat membedakan 20 kondisi
MIN_KNOWN = 6            # jumlah jawaban ya + tidak
MIN_SCORE = 0.60         # pemisahan antar kelas pada model
MIN_TYPICAL_MATCH = 2    # gejala terkonfirmasi yang lazim pada kandidat utama
MIN_TYPICAL_RATIO = 0.5  # dari gejala lazim yang sudah dijawab, porsi "ya"
MAX_FOREIGN_RATIO = 0.34 # porsi gejala "ya" yang hampir tidak ada pada kandidat
TYPICAL = 0.5
FOREIGN = 0.2


def profile(label, model=None):
    model = model or load_model()
    index = list(model.classes_).index(label)
    return dict(zip(IDS, model.theta_[index]))


def assess(evidence, model=None):
    """Kembalikan dict: ok, reasons, ranking."""
    model = model or load_model()
    positives = [k for k, v in evidence.items() if v is True]
    known = [k for k, v in evidence.items() if v is not None]
    ranking = rank(evidence, model) if known else []
    reasons = []
    if not positives:
        reasons.append("Belum ada gejala yang dikonfirmasi.")
    elif len(positives) < MIN_CONFIRMED:
        reasons.append("Hanya satu gejala yang dikonfirmasi; itu belum cukup untuk membedakan kemungkinan.")
    if positives and len(known) < MIN_KNOWN:
        reasons.append("Terlalu banyak informasi yang belum diketahui.")
    if len(positives) >= MIN_CONFIRMED and ranking:
        label, score = ranking[0]
        theta = profile(label, model)
        typical_yes = [k for k in positives if theta[k] >= TYPICAL]
        typical_known = [k for k in known if theta[k] >= TYPICAL]
        foreign = [k for k in positives if theta[k] < FOREIGN]
        if len(typical_yes) < MIN_TYPICAL_MATCH or len(typical_yes) / max(len(typical_known), 1) < MIN_TYPICAL_RATIO:
            reasons.append("Jawabanmu belum cukup cocok dengan pola kondisi mana pun yang dikenal model.")
        if len(foreign) / len(positives) > MAX_FOREIGN_RATIO:
            reasons.append("Banyak gejalamu tidak sesuai pola; bisa jadi kondisinya di luar 20 penyakit yang didukung.")
        if score < MIN_SCORE:
            reasons.append("Beberapa kondisi sama-sama mungkin sehingga tidak dapat dibedakan.")
    return {"ok": not reasons, "reasons": reasons, "ranking": ranking}


def validate_symptoms(symptoms):
    """Antarmuka lama: daftar gejala positif -> (valid, pesan)."""
    result = assess({sid: True for sid in symptoms})
    if result["ok"]:
        return True, "Informasi gejala dapat dilanjutkan ke tahap skrining."
    return False, " ".join(result["reasons"])
