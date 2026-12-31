"""Latih, evaluasi, pilih, dan simpan model. Jalankan: python -m scripts.train

Alur: saring 20 penyakit -> gabung fitur -> DEDUPLIKASI -> holdout stratified 30%
-> cross-validation hanya pada 70% -> pilih model -> uji holdout sekali
-> latih ulang pada semua pola unik -> simpan.
"""
import hashlib
import json
import platform
from datetime import datetime, timezone

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (ConfusionMatrixDisplay, accuracy_score, confusion_matrix,
                             precision_recall_fscore_support)
from sklearn.model_selection import RepeatedStratifiedKFold, train_test_split
from sklearn.tree import DecisionTreeClassifier

from app.diseases import BY_LABEL, LABELS
from app.followup_questions import next_question
from app.ml.data import ROOT, TARGET, TEST_CSV, load_raw, load_unique, to_features
from app.ml.model import EvidenceNB
from app.predict import META_PATH, MODEL_DIR, MODEL_PATH
from app.screening_validation import assess
from app.symptoms import IDS

SEED = 42
REPORTS = ROOT / "reports"
SCENARIOS = {"lengkap": None, "5 gejala": 5, "4 gejala": 4, "3 gejala": 3}
PARTIAL = [k for k in SCENARIOS if k != "lengkap"]

CANDIDATES = {
    "DecisionTree": lambda: DecisionTreeClassifier(random_state=SEED),
    "RandomForest": lambda: RandomForestClassifier(n_estimators=200, random_state=SEED),
    "EvidenceNB(alpha=0.1)": lambda: EvidenceNB(0.1),
    "EvidenceNB(alpha=0.5)": lambda: EvidenceNB(0.5),
    "EvidenceNB(alpha=1.0)": lambda: EvidenceNB(1.0),
}


def scenario(X, k, rng, repeats):
    """k gejala positif acak diketahui; sisanya tidak diketahui (NaN)."""
    if k is None:
        return X.astype(float), np.arange(len(X))
    rows, index = [], []
    for _ in range(repeats):
        for i, row in enumerate(X):
            positive = np.flatnonzero(row)
            out = np.full(len(row), np.nan)
            out[rng.choice(positive, size=min(k, len(positive)), replace=False)] = 1
            rows.append(out)
            index.append(i)
    return np.array(rows), np.array(index)


def model_input(model, X):
    # Tree/forest tidak punya konsep "tidak diketahui": diisi 0, seperti aplikasi lama.
    return X if isinstance(model, EvidenceNB) else np.nan_to_num(X)


def metrics(y_true, y_pred):
    p, r, f, _ = precision_recall_fscore_support(y_true, y_pred, labels=list(LABELS),
                                                 average="macro", zero_division=0)
    return {"accuracy": accuracy_score(y_true, y_pred), "precision": p, "recall": r, "f1": f}


def evaluate(model, X_train, y_train, X_test, y_test, seed, repeats):
    model.fit(X_train, y_train)
    rng = np.random.default_rng(seed)
    out = {}
    for name, k in SCENARIOS.items():
        Xs, index = scenario(X_test, k, rng, repeats)
        pred = model.predict(model_input(model, Xs))
        out[name] = (metrics(y_test[index], pred), y_test[index], pred)
    return out


def dialogue(model, X, y, seed, repeats=3, unsure=0.0, start=2):
    """Simulasi percakapan: mulai dari `start` gejala, jawab pertanyaan sesuai pola."""
    rng = np.random.default_rng(seed)
    rows = []
    for _ in range(repeats):
        for row, truth in zip(X, y):
            positive = np.flatnonzero(row)
            evidence = {IDS[i]: True for i in rng.choice(positive, size=min(start, len(positive)), replace=False)}
            asked = 0
            while True:
                sid = next_question(evidence, asked, model)
                if sid is None:
                    break
                evidence[sid] = None if rng.random() < unsure else bool(row[IDS.index(sid)])
                asked += 1
            result = assess(evidence, model)
            top = [label for label, _ in result["ranking"][:3]]
            rows.append({"truth": truth, "shown": result["ok"], "top1": top[0] == truth,
                         "top3": truth in top, "asked": asked})
    frame = pd.DataFrame(rows)
    shown = frame[frame.shown]
    return {
        "kasus": len(frame), "rata_pertanyaan": frame.asked.mean(), "cakupan_hasil": frame.shown.mean(),
        "top1_semua": frame.top1.mean(), "top3_semua": frame.top3.mean(),
        "top1_saat_ditampilkan": shown.top1.mean() if len(shown) else float("nan"),
        "salah_saat_ditampilkan": int((~shown.top1).sum()),
    }


def out_of_scope(model, seed, repeats=3, start=2):
    """Pola 21 penyakit di luar cakupan: seberapa sering sistem menahan hasil."""
    raw = load_raw()
    other = to_features(raw[~raw[TARGET].isin(LABELS)]).drop_duplicates()
    # hanya pola yang punya minimal `start` gejala yang dikenal aplikasi
    other = other[other[list(IDS)].sum(axis=1) >= start]
    result = dialogue(model, other[list(IDS)].to_numpy(), other[TARGET].to_numpy(), seed, repeats, start=start)
    return {"kasus": result["kasus"], "hasil_tetap_ditampilkan": result["cakupan_hasil"],
            "ditahan": 1 - result["cakupan_hasil"]}


def table(rows, header):
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(f"{v:.3f}" if isinstance(v, float) else str(v) for v in row) + " |" for row in rows]
    return lines


def save_confusion(y_true, y_pred, stem, title):
    names = [BY_LABEL[label]["name"] for label in LABELS]
    matrix = confusion_matrix(y_true, y_pred, labels=list(LABELS))
    pd.DataFrame(matrix, index=names, columns=names).to_csv(REPORTS / f"{stem}.csv")
    fig, ax = plt.subplots(figsize=(13, 11))
    ConfusionMatrixDisplay(matrix, display_labels=names).plot(ax=ax, cmap="Blues", colorbar=False,
                                                            xticks_rotation=90)
    ax.set_title(title)
    ax.set_xlabel("Prediksi")
    ax.set_ylabel("Label sebenarnya")
    fig.tight_layout()
    fig.savefig(REPORTS / f"{stem}.png", dpi=110)
    plt.close(fig)
    return matrix


def main():
    REPORTS.mkdir(exist_ok=True)
    data = load_unique()
    X, y = data[list(IDS)].to_numpy(), data[TARGET].to_numpy()
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3, stratify=y, random_state=SEED)
    train_keys = set(map(tuple, X_tr))
    overlap = sum(tuple(r) in train_keys for r in X_te)
    assert overlap == 0, "Kebocoran: pola uji ada di data latih"
    distance = [int((X_tr != row).sum(axis=1).min()) for row in X_te]

    # 1) Cross-validation hanya pada data latih
    cv = RepeatedStratifiedKFold(n_splits=3, n_repeats=10, random_state=SEED)
    scores = {name: {s: [] for s in SCENARIOS} for name in CANDIDATES}
    for fold, (a, b) in enumerate(cv.split(X_tr, y_tr)):
        assert not set(map(tuple, X_tr[a])) & set(map(tuple, X_tr[b]))
        for name, make in CANDIDATES.items():
            for s, (m, _, _) in evaluate(make(), X_tr[a], y_tr[a], X_tr[b], y_tr[b], fold, 3).items():
                scores[name][s].append(m)
    summary = {name: {s: {k: float(np.mean([m[k] for m in v])) for k in v[0]} for s, v in per.items()}
               for name, per in scores.items()}
    partial_f1 = {name: float(np.mean([summary[name][s]["f1"] for s in PARTIAL])) for name in CANDIDATES}
    best = max(partial_f1, key=partial_f1.get)

    # 2) Holdout (dipakai sekali, setelah model dipilih)
    holdout = {name: evaluate(make(), X_tr, y_tr, X_te, y_te, SEED, 10) for name, make in CANDIDATES.items()}
    model = CANDIDATES[best]().fit(X_tr, y_tr)
    if not isinstance(model, EvidenceNB):
        raise SystemExit(f"Model terbaik ({best}) tidak mendukung alur percakapan; tinjau ulang desain.")
    sim = {"jawaban akurat": dialogue(model, X_te, y_te, SEED),
           "20% 'tidak yakin'": dialogue(model, X_te, y_te, SEED, unsure=0.2)}
    oos = out_of_scope(model, SEED)

    _, y_true, y_pred = holdout[best]["lengkap"]
    save_confusion(y_true, y_pred, "confusion_matrix_lengkap", f"Holdout, gejala lengkap - {best}")
    _, y_true3, y_pred3 = holdout[best]["3 gejala"]
    matrix = save_confusion(y_true3, y_pred3, "confusion_matrix_3_gejala", f"Holdout, hanya 3 gejala - {best}")
    errors = [(matrix[i, j], LABELS[i], LABELS[j]) for i in range(20) for j in range(20) if i != j and matrix[i, j]]
    errors.sort(reverse=True)

    # 3) Evaluasi eksternal: Testing.csv tidak dipakai untuk memilih model/parameter.
    # Model terpilih dilatih pada seluruh Training.csv, lalu diuji sekali pada Testing.csv.
    external = load_unique(TEST_CSV)
    X_ext, y_ext = external[list(IDS)].to_numpy(), external[TARGET].to_numpy()
    train_patterns = set(map(tuple, X))
    external_overlap = sum(tuple(row) in train_patterns for row in X_ext)
    if external_overlap:
        raise SystemExit(
            f"Testing.csv memiliki {external_overlap} pola yang sama dengan Training.csv; "
            "periksa kebocoran data sebelum evaluasi eksternal."
        )
    missing_external = set(LABELS) - set(y_ext)
    if missing_external:
        raise SystemExit(f"Testing.csv tidak mencakup label: {sorted(missing_external)}")
    external_eval = evaluate(CANDIDATES[best](), X, y, X_ext, y_ext, SEED, 10)

    # 4) Model akhir tetap dilatih pada seluruh Training.csv; Testing.csv tidak ikut dilatih.
    final = CANDIDATES[best]().fit(X, y)
    MODEL_DIR.mkdir(exist_ok=True)
    joblib.dump(final, MODEL_PATH)
    meta = {
        "algorithm": best, "created": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python_version": platform.python_version(), "sklearn_version": sklearn.__version__,
        "numpy_version": np.__version__, "pandas_version": pd.__version__,
        "features": list(IDS), "labels": list(LABELS), "unique_patterns": len(data), "seed": SEED,
        "model_sha256": hashlib.sha256(MODEL_PATH.read_bytes()).hexdigest(),
    }
    META_PATH.write_text(json.dumps(meta, indent=2), encoding="utf-8")

    _, ext_true, ext_pred = external_eval["lengkap"]
    save_confusion(ext_true, ext_pred, "confusion_matrix_testing_eksternal",
                   f"Testing.csv independen - {best}")

    header = ["Model", "Skenario", "Accuracy", "Precision", "Recall", "F1"]
    cv_rows = [[n, s, *[summary[n][s][k] for k in ("accuracy", "precision", "recall", "f1")]]
               for n in CANDIDATES for s in SCENARIOS]
    ho_rows = [[n, s, *[holdout[n][s][0][k] for k in ("accuracy", "precision", "recall", "f1")]]
               for n in CANDIDATES for s in SCENARIOS]
    per_class = precision_recall_fscore_support(y_true3, y_pred3, labels=list(LABELS), zero_division=0)
    lines = [
        "# Evaluasi model", "",
        "**Baca dulu:** dataset berisi pola gejala sintetis yang sangat rapi (tiap penyakit hampir selalu "
        "satu pola inti dengan 1-2 gejala dihilangkan). Angka tinggi di bawah mengukur kemampuan mengenali "
        "pola dataset ini, **bukan** akurasi pada pasien.", "",
        f"- Pola unik: {len(data)}; latih {len(X_tr)}, holdout {len(X_te)} (stratified, seed {SEED}).",
        f"- Pola holdout yang identik dengan data latih: {overlap}.",
        f"- Jarak pola holdout ke pola latih terdekat (jumlah gejala berbeda): median {int(np.median(distance))}, "
        f"maks {max(distance)}. Pola uji sangat mirip pola latih walau tidak identik.",
        "- Skenario `k gejala`: hanya k gejala positif diketahui; sisanya tidak diketahui.",
        "- Precision/Recall/F1 = rata-rata makro 20 kelas.", "",
        "## Cross-validation (3-fold x 10, hanya data latih)", "", *table(cv_rows, header), "",
        f"**Dipilih: {best}** (F1 rata-rata skenario parsial tertinggi: "
        + ", ".join(f"{n} {v:.3f}" for n, v in partial_f1.items()) + ").", "",
        "## Holdout", "", *table(ho_rows, header), "",
        "Catatan: DecisionTree/RandomForest menganggap gejala tak diketahui sebagai 0. Itu kelemahan nyata "
        "untuk percakapan bertahap, bukan sekadar pengaturan.", "",
        "## Evaluasi eksternal (Testing.csv)", "",
        f"- Pola unik eksternal: {len(external)}; pola identik dengan Training.csv: {external_overlap}.",
        "- Testing.csv tidak digunakan untuk cross-validation, pemilihan model, atau tuning parameter.",
        "- Model diuji setelah dipilih dan dilatih pada seluruh Training.csv; hasil ini merupakan evaluasi eksternal terpisah.", "",
        *table([[s, *[external_eval[s][0][k] for k in ("accuracy", "precision", "recall", "f1")]]
                for s in SCENARIOS], ["Skenario", "Accuracy", "Precision", "Recall", "F1"]), "",
        "Gambar: confusion_matrix_testing_eksternal.png.", "",
        "## Simulasi percakapan pada holdout (mulai dari 2 gejala)", "",
        *table([[k, *v.values()] for k, v in sim.items()], ["Kondisi", *next(iter(sim.values())).keys()]), "",
        "Jawaban simulasi diambil persis dari pola dataset, jadi ini batas atas yang optimistis.", "",
        "## Penyakit di luar cakupan (21 label yang dikeluarkan)", "",
        *table([list(oos.values())], list(oos.keys())), "",
        "Bagian `hasil_tetap_ditampilkan` adalah risiko nyata: sistem menampilkan salah satu dari 20 penyakit "
        "padahal polanya berasal dari penyakit lain.", "",
        "## Analisis kesalahan (holdout, 3 gejala)", "",
        *(table([[int(n), BY_LABEL[a]["name"], BY_LABEL[b]["name"]] for n, a, b in errors[:12]],
                ["Jumlah", "Sebenarnya", "Diprediksi"]) if errors else ["Tidak ada kesalahan."]), "",
        "## Per penyakit (holdout, 3 gejala)", "",
        *table([[BY_LABEL[label]["name"], float(per_class[0][i]), float(per_class[1][i]), float(per_class[2][i])]
                for i, label in enumerate(LABELS)], ["Penyakit", "Precision", "Recall", "F1"]), "",
        "Gambar: `confusion_matrix_lengkap.png`, `confusion_matrix_3_gejala.png`.", "",
        "## Probabilitas", "",
        "Skor model tidak dikalibrasi terhadap data klinis (data seperti itu tidak tersedia), sehingga "
        "aplikasi tidak menampilkan persentase. Skor hanya dipakai internal untuk urutan dan penahanan hasil.",
    ]
    (REPORTS / "evaluation.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (REPORTS / "evaluation.json").write_text(json.dumps(
        {"selected": best, "cv": summary, "dialogue": sim, "out_of_scope": oos,
         "holdout": {n: {s: v[0] for s, v in r.items()} for n, r in holdout.items()},
         "external_testing": {"patterns": len(external), "overlap_with_training": external_overlap,
                              "metrics": {s: v[0] for s, v in external_eval.items()}}}, indent=2, default=float),
        encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
