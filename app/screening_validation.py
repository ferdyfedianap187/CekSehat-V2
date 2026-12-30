"""Menentukan apakah informasi cukup untuk menampilkan hasil.

Keputusan mempertimbangkan jumlah jawaban, kecocokan gejala khas, konflik
gejala, dan kecocokan keseluruhan jawaban dengan profil kandidat. Ambang
adalah aturan rekayasa untuk dataset yang tersedia, bukan ambang klinis.
"""
from .predict import load_model, rank
from .symptoms import IDS

MIN_CONFIRMED = 2
MIN_KNOWN = 6
MIN_SCORE = 0.60
MIN_TYPICAL_MATCH = 2
MIN_TYPICAL_RATIO = 0.5
MAX_FOREIGN_RATIO = 0.34
MIN_EVIDENCE_FIT = 0.55
TYPICAL = 0.5
FOREIGN = 0.2


def profile(label, model=None):
    model = model or load_model()
    index = list(model.classes_).index(label)
    return dict(zip(IDS, model.theta_[index]))


def evidence_fit(evidence, label, model=None):
    """Rata-rata kecocokan jawaban diketahui terhadap profil kandidat (bukan probabilitas klinis)."""
    model = model or load_model()
    theta = profile(label, model)
    known = [(sid, value) for sid, value in evidence.items() if value is not None]
    if not known:
        return 0.0
    likelihoods = [theta[sid] if value is True else 1.0 - theta[sid]
                   for sid, value in known]
    return float(sum(likelihoods) / len(likelihoods))


def assess(evidence, model=None):
    """Kembalikan dict: ok, reasons, ranking, evidence_fit."""
    model = model or load_model()
    positives = [k for k, v in evidence.items() if v is True]
    known = [k for k, v in evidence.items() if v is not None]
    ranking = rank(evidence, model) if known else []
    reasons = []
    fit = None

    if not positives:
        reasons.append("Belum ada gejala yang dikonfirmasi.")
    elif len(positives) < MIN_CONFIRMED:
        reasons.append("Hanya satu gejala yang dikonfirmasi; itu belum cukup untuk membedakan kemungkinan.")
    if positives and len(known) < MIN_KNOWN:
        reasons.append("Terlalu banyak informasi yang belum diketahui.")

    if len(positives) >= MIN_CONFIRMED and ranking:
        label, score = ranking[0]
        theta = profile(label, model)
        fit = evidence_fit(evidence, label, model)
        typical_yes = [k for k in positives if theta[k] >= TYPICAL]
        typical_known = [k for k in known if theta[k] >= TYPICAL]
        foreign = [k for k in positives if theta[k] < FOREIGN]

        if len(typical_yes) < MIN_TYPICAL_MATCH or len(typical_yes) / max(len(typical_known), 1) < MIN_TYPICAL_RATIO:
            reasons.append("Jawabanmu belum cukup cocok dengan pola kondisi yang dikenal model.")
        if len(foreign) / len(positives) > MAX_FOREIGN_RATIO:
            reasons.append("Beberapa gejala tidak sesuai dengan pola kandidat; keluhan mungkin di luar 20 kondisi yang didukung.")
        if fit < MIN_EVIDENCE_FIT:
            reasons.append("Kecocokan keseluruhan jawaban dengan pola kandidat masih rendah.")
        if score < MIN_SCORE:
            reasons.append("Beberapa kondisi memiliki skor yang berdekatan sehingga belum dapat dibedakan.")

    return {"ok": not reasons, "reasons": reasons, "ranking": ranking, "evidence_fit": fit}


def validate_symptoms(symptoms):
    """Antarmuka lama: daftar gejala positif -> (valid, pesan)."""
    result = assess({sid: True for sid in symptoms})
    if result["ok"]:
        return True, "Informasi gejala dapat dilanjutkan ke tahap skrining."
    return False, " ".join(result["reasons"])
