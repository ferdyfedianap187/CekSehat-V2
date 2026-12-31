"""Audit distribusi gejala per penyakit pada dataset training.

Jalankan: python -m scripts.audit_symptom_distribution
Tidak mengubah dataset atau model.
"""
import pandas as pd

from app.diseases import LABELS
from app.ml.data import load_scope, load_unique
from app.symptoms import IDS


FOCUS = (
    "breathlessness", "fever", "phlegm", "sweating", "rusty_sputum",
    "loss_of_appetite", "fatigue", "pain_behind_eyes", "joint_pain", "back_pain",
)
EXTREME_LOW = 0.05
EXTREME_HIGH = 0.95


def main():
    raw = load_scope()
    unique = load_unique()
    raw_counts = raw.groupby("prognosis").size()
    unique_counts = unique.groupby("prognosis").size()

    print("# Audit distribusi gejala dataset training")
    print()
    print(f"Baris setelah pemetaan fitur (termasuk duplikat): {len(raw)}")
    print(f"Pola unik setelah deduplikasi: {len(unique)}")
    print()

    print("## Distribusi 10 gejala fokus")
    print()
    print("| Penyakit | Pola unik | " + " | ".join(FOCUS) + " |")
    print("|---|---:|" + "|".join(["---:"] * len(FOCUS)) + "|")
    for label in LABELS:
        group = unique[unique["prognosis"] == label]
        n = len(group)
        rates = [f"{int(group[s].sum())}/{n} ({group[s].mean():.3f})" for s in FOCUS]
        print(f"| {label} | {n} | " + " | ".join(rates) + " |")

    print()
    print("## Gejala dengan distribusi ekstrem")
    print()
    print("Rate dihitung dari pola unik per penyakit. Nilai ekstrem perlu diperiksa, bukan otomatis dianggap salah.")
    print()
    print("| Penyakit | Gejala | Positif/pola | Rate |")
    print("|---|---|---:|---:|")
    extreme_rows = []
    for label in LABELS:
        group = unique[unique["prognosis"] == label]
        n = len(group)
        for sid in IDS:
            positives = int(group[sid].sum())
            rate = positives / n
            if rate <= EXTREME_LOW or rate >= EXTREME_HIGH:
                extreme_rows.append((label, sid, positives, n, rate))
    for label, sid, positives, n, rate in extreme_rows:
        print(f"| {label} | {sid} | {positives}/{n} | {rate:.3f} |")

    print()
    print("## Jumlah baris dibanding pola unik")
    print()
    print("| Penyakit | Baris terpetakan | Pola unik | Duplikat |")
    print("|---|---:|---:|---:|")
    for label in LABELS:
        r = int(raw_counts.get(label, 0))
        u = int(unique_counts.get(label, 0))
        print(f"| {label} | {r} | {u} | {r-u} |")

    print()
    print("## Batasan")
    print()
    print("Audit ini hanya menggambarkan distribusi dataset training. Distribusi gejala bukan prevalensi klinis dan tidak membuktikan hubungan sebab-akibat.")


if __name__ == "__main__":
    main()
