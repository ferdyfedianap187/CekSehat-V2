"""Pemuatan dan preprocessing dataset. Dipakai oleh training, audit, dan pengujian."""
from pathlib import Path

import pandas as pd

from ..diseases import LABELS
from ..symptoms import IDS, SYMPTOMS

ROOT = Path(__file__).resolve().parents[2]
TRAIN_CSV = ROOT / "dataset" / "Training.csv"
TEST_CSV = ROOT / "dataset" / "Testing.csv"
TARGET = "prognosis"


def load_raw(path=TRAIN_CSV):
    """CSV asli tanpa kolom kosong dan dengan label tanpa spasi tepi. File tidak diubah."""
    frame = pd.read_csv(path)
    frame = frame.loc[:, ~frame.columns.str.startswith("Unnamed")]
    frame[TARGET] = frame[TARGET].str.strip()
    return frame


def to_features(frame):
    """Gabungkan kolom asli menjadi fitur gejala aplikasi (logika OR)."""
    data = {s.id: frame[list(s.columns)].max(axis=1) for s in SYMPTOMS}
    result = pd.DataFrame(data, columns=list(IDS))
    result[TARGET] = frame[TARGET].to_numpy()
    return result


def load_scope(path=TRAIN_CSV):
    """Baris milik 20 penyakit, sudah dalam fitur aplikasi (masih mengandung duplikat)."""
    raw = load_raw(path)
    return to_features(raw[raw[TARGET].isin(LABELS)]).reset_index(drop=True)


def load_unique(path=TRAIN_CSV):
    """Deduplikasi SETELAH penggabungan fitur, sebelum pembagian data apa pun."""
    data = load_scope(path).drop_duplicates().reset_index(drop=True)
    if data.duplicated(list(IDS)).any():
        raise ValueError("Ada pola gejala identik dengan label berbeda.")
    missing = set(LABELS) - set(data[TARGET])
    if missing:
        raise ValueError(f"Label hilang dari dataset: {sorted(missing)}")
    return data
