"""Audit pertanyaan lanjutan pada kasus holdout yang salah diprediksi.

Jalankan: python -m scripts.analyze_followups
Laporan dibuat di reports/followup_analysis.md dan .json.
"""
import json
from collections import Counter, defaultdict

import numpy as np
from sklearn.model_selection import train_test_split

from app.ml.data import load_unique
from app.ml.model import EvidenceNB
from app.predict import load_model
from app.screening_validation import assess, profile
from app.followup_questions import next_question
from app.symptoms import IDS


SEED = 42
REPEATS = 10
START_SYMPTOMS = 2
REPORTS = load_unique.__globals__["ROOT"] / "reports"


def simulate_case(model, row, rng):
    positive = np.flatnonzero(row)
    selected = rng.choice(positive, size=min(START_SYMPTOMS, len(positive)), replace=False)
    evidence = {IDS[i]: True for i in selected}
    asked_ids = []
    while True:
        sid = next_question(evidence, len(asked_ids), model)
        if sid is None:
            break
        evidence[sid] = bool(row[IDS.index(sid)])
        asked_ids.append(sid)
    return assess(evidence, model), asked_ids


def main():
    data = load_unique()
    X = data[list(IDS)].to_numpy()
    y = data["prognosis"].to_numpy()
    X_train, X_holdout, y_train, y_holdout = train_test_split(
        X, y, test_size=0.3, stratify=y, random_state=SEED
    )

    # Gunakan alpha model produksi, tetapi latih hanya pada partisi train agar
    # holdout tetap tidak bocor ke proses pembelajaran.
    production_model = load_model()
    model = EvidenceNB(alpha=production_model.alpha).fit(X_train, y_train)

    rng = np.random.default_rng(SEED)
    pair_counts = Counter()
    pair_asked = defaultdict(Counter)
    pair_examples = defaultdict(list)
    total_wrong_shown = 0
    total_shown = 0
    total_cases = 0
    asked_counts = []

    for _ in range(REPEATS):
        order = rng.permutation(len(X_holdout))
        for idx in order:
            result, asked = simulate_case(model, X_holdout[idx], rng)
            total_cases += 1
            asked_counts.append(len(asked))
            if result["ok"]:
                total_shown += 1
                predicted = result["ranking"][0][0]
                truth = y_holdout[idx]
                if predicted != truth:
                    total_wrong_shown += 1
                    pair = (truth, predicted)
                    pair_counts[pair] += 1
                    pair_asked[pair].update(asked)
                    if len(pair_examples[pair]) < 3:
                        pair_examples[pair].append({
                            "top3": [label for label, _ in result["ranking"][:3]],
                            "pertanyaan": asked,
                        })

    rows = []
    for (truth, predicted), count in pair_counts.most_common():
        true_profile = profile(truth, model)
        pred_profile = profile(predicted, model)
        differences = sorted(
            ((abs(true_profile[sid] - pred_profile[sid]), sid,
              true_profile[sid], pred_profile[sid]) for sid in IDS),
            reverse=True,
        )
        contrasts = []
        for difference, sid, true_rate, pred_rate in differences[:8]:
            contrasts.append({
                "gejala": sid,
                "selisih_profil": round(float(difference), 3),
                "rate_penyakit_sebenarnya": round(float(true_rate), 3),
                "rate_penyakit_prediksi": round(float(pred_rate), 3),
                "frekuensi_ditanyakan": pair_asked[(truth, predicted)][sid],
            })
        rows.append({
            "sebenarnya": truth,
            "diprediksi": predicted,
            "jumlah": count,
            "gejala_pembeda": contrasts,
            "contoh": pair_examples[(truth, predicted)],
        })

    summary = {
        "holdout_unique": len(X_holdout),
        "simulasi": total_cases,
        "hasil_ditampilkan": total_shown,
        "hasil_salah_ditampilkan": total_wrong_shown,
        "rata_rata_pertanyaan": round(float(np.mean(asked_counts)), 3),
        "pasangan_kesalahan": rows,
        "catatan": (
            "Frekuensi pertanyaan berasal dari simulasi yang menjawab sesuai pola dataset. "
            "Selisih profil adalah pembeda statistik dalam dataset, bukan bukti klinis."
        ),
    }

    REPORTS.mkdir(exist_ok=True)
    (REPORTS / "followup_analysis.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    lines = [
        "# Audit pertanyaan lanjutan",
        "",
        f"- Pola holdout unik: {len(X_holdout)}",
        f"- Total simulasi: {total_cases}",
        f"- Hasil ditampilkan: {total_shown}",
        f"- Hasil salah ditampilkan: {total_wrong_shown}",
        f"- Rata-rata pertanyaan: {summary['rata_rata_pertanyaan']}",
        "",
        "## Pasangan penyakit yang paling sering tertukar",
        "",
        "Gejala pembeda diurutkan berdasarkan selisih frekuensi pada profil dataset. "
        "Kolom frekuensi menunjukkan berapa kali gejala itu benar-benar ditanyakan "
        "pada kasus salah untuk pasangan tersebut.",
        "",
    ]
    if not rows:
        lines.append("Tidak ada hasil salah yang ditampilkan pada simulasi ini.")
    for item in rows:
        lines += [
            f"### {item['sebenarnya']} → {item['diprediksi']} ({item['jumlah']} kasus)",
            "",
            "| Gejala | Selisih profil | Rate sebenarnya | Rate prediksi | Ditanyakan |",
            "|---|---:|---:|---:|---:|",
        ]
        for symptom in item["gejala_pembeda"]:
            lines.append(
                f"| {symptom['gejala']} | {symptom['selisih_profil']:.3f} | "
                f"{symptom['rate_penyakit_sebenarnya']:.3f} | "
                f"{symptom['rate_penyakit_prediksi']:.3f} | "
                f"{symptom['frekuensi_ditanyakan']} |"
            )
        lines.append("")
    lines += [
        "## Batasan",
        "",
        "Simulasi menjawab pertanyaan sesuai pola dataset, bukan jawaban pasien nyata. "
        "Selisih profil hanya menunjukkan pembeda statistik dalam dataset dan tidak "
        "boleh dianggap sebagai bukti klinis atau dasar diagnosis.",
    ]
    (REPORTS / "followup_analysis.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
