"""Pemilihan pertanyaan lanjutan secara adaptif.

Pertanyaan dipilih dari gejala yang dapat membedakan kandidat teratas,
berdasarkan profil gejala yang dipelajari model.
"""
import numpy as np

from .predict import load_model, rank
from .screening_validation import MIN_KNOWN, TYPICAL, profile
from .symptoms import BY_ID, IDS

MAX_QUESTIONS = 16
MIN_QUESTIONS = 5
CONFIDENT = 0.90
CHECK_TOP = 6
MIN_PROFILE_SPREAD = 0.15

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
    """Pilih gejala yang paling informatif; None berarti pertanyaan dapat dihentikan.

    'asked' adalah jumlah pertanyaan lanjutan yang sudah dijawab.
    """
    model = model or load_model()
    if not any(v is True for v in evidence.values()) and asked >= MIN_QUESTIONS:
        return None
    if asked >= MAX_QUESTIONS:
        return None

    ranking = rank(evidence, model)
    top_label, top_score = ranking[0]
    top = profile(top_label, model)
    typical_top = [sid for sid in IDS if top[sid] >= TYPICAL]
    known_top = sum(1 for sid in typical_top if evidence.get(sid) is not None)
    if asked >= MIN_QUESTIONS and top_score >= CONFIDENT and known_top >= min(CHECK_TOP, len(typical_top)):
        return None

    labels = _candidates(ranking)
    profiles = np.array([list(profile(label, model).values()) for label in labels])
    score_by_label = dict(ranking)
    weights = np.array([score_by_label[label] for label in labels], dtype=float)
    weights /= weights.sum()
    base_entropy = _entropy(weights)

    best, best_key = None, (-1.0, -1.0, -1.0, -1.0)
    for column, sid in enumerate(IDS):
        # Gejala yang sudah dijawab, termasuk 'tidak yakin', tidak ditanyakan ulang.
        if sid in evidence:
            continue

        symptom_rates = profiles[:, column]
        spread = float(symptom_rates.max() - symptom_rates.min())
        # Abaikan fitur yang hampir sama pada semua kandidat.
        if spread < MIN_PROFILE_SPREAD:
            continue

        p_yes = float(weights @ symptom_rates)
        gain = base_entropy
        for probability, likelihood in (
            (p_yes, symptom_rates),
            (1.0 - p_yes, 1.0 - symptom_rates),
        ):
            if probability > 0:
                posterior = weights * likelihood / probability
                gain -= probability * _entropy(posterior)

        # Informasi gain jadi prioritas utama; jika seri, utamakan
        # pemisahan dua kandidat teratas dan relevansi ke kandidat utama.
        top_pair_separation = abs(float(symptom_rates[0] - symptom_rates[1])) if len(symptom_rates) > 1 else spread
        relevant = 1.0 if top[sid] >= TYPICAL else 0.0
        key = (round(float(gain), 6), round(top_pair_separation, 6), relevant, float(top[sid]))
        if key > best_key:
            best, best_key = sid, key

    if best is not None and best_key[0] >= 0.01:
        return best

    # Jika belum ada pemisah yang cukup informatif, lengkapi gejala lazim
    # kandidat utama sebelum memenuhi jumlah jawaban minimum.
    remaining = [sid for sid in typical_top if sid not in evidence]
    if remaining:
        return remaining[0]
    known = sum(1 for value in evidence.values() if value is not None)
    return best if known < MIN_KNOWN else None
