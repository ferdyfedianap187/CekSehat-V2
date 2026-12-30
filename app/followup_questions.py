"""Pemilihan pertanyaan lanjutan secara adaptif.

Pertanyaan dipilih dari gejala yang lazim pada kandidat penyakit teratas
(berdasarkan dataset), dengan urutan yang paling mengurangi ketidakpastian.
"""
import numpy as np

from .predict import load_model, rank
from .screening_validation import MIN_KNOWN, TYPICAL, profile
from .symptoms import BY_ID, IDS

MAX_QUESTIONS = 16
MIN_QUESTIONS = 5
CONFIDENT = 0.90
CHECK_TOP = 6  # gejala lazim kandidat utama yang harus sudah diketahui sebelum berhenti

followup_questions = {sid: s.question for sid, s in BY_ID.items()}


def _entropy(p):
    p = p[p > 0]
    return float(-(p * np.log(p)).sum())


def _candidates(ranking):
    chosen, total = [], 0.0
    for label, score in ranking:
        chosen.append(label)
        total += score
        if (total >= 0.95 and len(chosen) >= 3) or len(chosen) >= 8:
            break
    return chosen


def next_question(evidence, asked, model=None):
    """id gejala berikutnya, atau None bila sudah cukup.

    `asked` = jumlah pertanyaan lanjutan yang sudah dijawab.
    """
    model = model or load_model()
    if not any(v is True for v in evidence.values()) and asked >= MIN_QUESTIONS:
        return None
    if asked >= MAX_QUESTIONS:
        return None
    ranking = rank(evidence, model)
    top_label, top_score = ranking[0]
    top = profile(top_label, model)
    typical_top = [k for k in IDS if top[k] >= TYPICAL]
    known_top = sum(1 for k in typical_top if evidence.get(k) is not None)
    if asked >= MIN_QUESTIONS and top_score >= CONFIDENT and known_top >= min(CHECK_TOP, len(typical_top)):
        return None

    labels = _candidates(ranking)
    profiles = np.array([list(profile(label, model).values()) for label in labels])
    weights = np.array([dict(ranking)[label] for label in labels])
    weights = weights / weights.sum()
    base = _entropy(weights)

    best, best_key = None, (-1.0, -1.0, -1.0)
    for column, sid in enumerate(IDS):
        if sid in evidence or not (profiles[:, column] >= TYPICAL).any():
            continue
        p_yes = float(weights @ profiles[:, column])
        gain = base
        for p, likelihood in ((p_yes, profiles[:, column]), (1 - p_yes, 1 - profiles[:, column])):
            if p > 0:
                gain -= p * _entropy(weights * likelihood / p)
        # Prioritaskan relevansi terhadap keluhan utama (kandidat teratas) lalu pemisahan kandidat
        relevant = 1.0 if top[sid] >= TYPICAL else 0.0
        key = (round(gain, 4), relevant, float(top[sid]))
        if key > best_key:
            best, best_key = sid, key
    if best is not None and (best_key[0] >= 0.01 or best_key[1] >= TYPICAL):
        return best
    # Tidak ada pertanyaan yang banyak membedakan: lengkapi dulu gejala lazim
    # kandidat utama, lalu pastikan jumlah jawaban minimum terpenuhi.
    remaining = [k for k in typical_top if k not in evidence]
    if remaining:
        return remaining[0]
    known = sum(1 for v in evidence.values() if v is not None)
    return best if known < MIN_KNOWN else None
