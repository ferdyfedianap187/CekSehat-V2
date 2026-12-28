"""Pemuatan model dan inferensi."""
import hashlib
import json
from functools import lru_cache
from pathlib import Path

import joblib
import numpy as np
import sklearn

from .diseases import LABELS
from .symptoms import IDS

MODEL_DIR = Path(__file__).resolve().parent.parent / "models"
MODEL_PATH = MODEL_DIR / "ceksehat_model.pkl"
META_PATH = MODEL_DIR / "ceksehat_model_meta.json"


class ModelError(RuntimeError):
    pass


@lru_cache(maxsize=1)
def load_model():
    """Muat model dan pastikan cocok dengan konfigurasi, versi, dan hash.

    Catatan keamanan: pickle dapat menjalankan kode. Hanya muat file yang
    dibuat sendiri dengan `python -m scripts.train`.
    """
    if not MODEL_PATH.exists() or not META_PATH.exists():
        raise ModelError("Model belum ada. Jalankan: python -m scripts.train")
    meta = json.loads(META_PATH.read_text(encoding="utf-8"))
    if hashlib.sha256(MODEL_PATH.read_bytes()).hexdigest() != meta["model_sha256"]:
        raise ModelError("Hash model tidak cocok dengan metadata. Latih ulang model.")
    if meta["sklearn_version"] != sklearn.__version__:
        raise ModelError(
            f"Model dibuat dengan scikit-learn {meta['sklearn_version']}, terpasang {sklearn.__version__}. "
            "Pasang versi pada requirements.txt atau latih ulang.")
    if tuple(meta["features"]) != IDS or set(meta["labels"]) != set(LABELS):
        raise ModelError("Daftar gejala/penyakit berubah sejak training. Latih ulang model.")
    model = joblib.load(MODEL_PATH)
    if set(model.classes_) != set(LABELS):
        raise ModelError("Kelas model tidak sama dengan konfigurasi 20 penyakit.")
    return model


def vectorize(evidence):
    """{id: True/False/None} -> vektor 1 / 0 / NaN dengan urutan fitur training."""
    unknown = set(evidence) - set(IDS)
    if unknown:
        raise ValueError(f"Gejala tidak dikenal: {sorted(unknown)}")
    return np.array([np.nan if evidence.get(i) is None else float(evidence[i]) for i in IDS])


def rank(evidence, model=None):
    """[(label, skor_relatif)] dari yang paling sesuai. Skor BUKAN peluang sakit."""
    model = model or load_model()
    scores = model.predict_proba([vectorize(evidence)])[0]
    order = np.argsort(-scores, kind="stable")
    return [(str(model.classes_[i]), float(scores[i])) for i in order]


def predict_disease(detected_symptoms):
    """Antarmuka lama: daftar gejala positif -> label paling sesuai (tanpa validasi)."""
    return rank({sid: True for sid in detected_symptoms})[0][0]
