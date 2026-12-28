"""Audit dataset. Jalankan: python -m scripts.audit_dataset  -> reports/dataset_audit.md"""
from app.diseases import DISEASES, LABELS
from app.ml.data import ROOT, TARGET, TEST_CSV, load_raw, load_scope, load_unique
from app.symptoms import EXCLUDED_COLUMNS, IDS, SYMPTOMS


def main():
    raw, test = load_raw(), load_raw(TEST_CSV)
    features = [c for c in raw.columns if c != TARGET]
    scope = raw[raw[TARGET].isin(LABELS)]
    unique_raw = scope.drop_duplicates()
    merged, unique = load_scope(), load_unique()
    constant = [c for c in features if scope[c].nunique() == 1]
    used = {c for s in SYMPTOMS for c in s.columns}
    seen = set(map(tuple, unique_raw[features].to_numpy()))
    test_scope = test[test[TARGET].isin(LABELS)]
    identical = sum(tuple(r) in seen for r in test_scope[features].to_numpy())

    lines = [
        "# Audit dataset", "",
        "| Pemeriksaan | Hasil |", "|---|---|",
        f"| Training.csv | {len(raw)} baris, {len(features)} fitur, {raw[TARGET].nunique()} label |",
        f"| Testing.csv | {len(test)} baris |",
        f"| Missing values (di luar kolom kosong) | {int(raw.isna().sum().sum())} |",
        f"| Duplikat, seluruh data | {int(raw.duplicated().sum())} |",
        f"| Baris 20 penyakit | {len(scope)} |",
        f"| Pola unik 20 penyakit (kolom asli) | {len(unique_raw)} |",
        f"| Pola unik setelah penggabungan fitur | {len(unique)} (duplikat dibuang: {len(merged) - len(unique)}) |",
        f"| Pola identik dengan label berbeda | {int(unique.duplicated(list(IDS)).sum())} |",
        f"| Kolom konstan pada 20 penyakit | {len(constant)} |",
        f"| Fitur yang dipakai model | {len(IDS)} |",
        f"| Baris Testing.csv (20 penyakit) identik dengan training | {identical} dari {len(test_scope)} |",
        "", "`Testing.csv` tidak dipakai sebagai bukti generalisasi karena hampir seluruhnya ada di training.",
        "", "## Distribusi per penyakit (ketidakseimbangan)", "",
        "| Penyakit | Baris mentah | Pola unik | Gejala per pola (min-maks) |", "|---|---:|---:|---|",
    ]
    for item in DISEASES:
        group = unique[unique[TARGET] == item["label"]]
        counts = group[list(IDS)].sum(axis=1)
        lines.append(f"| {item['name']} | {int((scope[TARGET] == item['label']).sum())} | {len(group)} "
                     f"| {int(counts.min())}-{int(counts.max())} |")
    lines += ["", "Jumlah baris mentah seimbang karena pengulangan; pola unik tidak sepenuhnya seimbang. "
              "Model memakai prior seragam dan evaluasi memakai macro-F1.",
              "", "## Gejala lazim per penyakit menurut dataset (>= 50% pola)", "",
              "Ini isi data apa adanya, **bukan** pedoman medis.", ""]
    by_id = {s.id: s.label for s in SYMPTOMS}
    for item in DISEASES:
        mean = unique[unique[TARGET] == item["label"]][list(IDS)].mean()
        lines.append(f"- **{item['name']}**: " + ", ".join(by_id[k] for k in IDS if mean[k] >= 0.5))
    lines += ["", "## Transformasi fitur", "", "| Fitur | Kolom asli (digabung OR) |", "|---|---|"]
    lines += [f"| {s.id} | {', '.join(s.columns)} |" for s in SYMPTOMS if len(s.columns) > 1]
    lines += ["", "Kolom tidak konstan yang sengaja dikeluarkan:", ""]
    lines += [f"- `{k}`: {v}" for k, v in EXCLUDED_COLUMNS.items()]
    leftover = [c for c in features if c not in used and c not in constant and c not in EXCLUDED_COLUMNS]
    if leftover:
        raise SystemExit(f"Kolom belum dipetakan: {leftover}")
    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "reports" / "dataset_audit.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:20]))


if __name__ == "__main__":
    main()
