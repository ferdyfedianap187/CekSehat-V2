"""Audit pertanyaan lanjutan pada kasus holdout yang salah diprediksi.

Jalankan: python -m scripts.analyze_followups
Laporan dibuat di reports/followup_analysis.md dan .json.
"""
import json
from collections import Counter, defaultdict

import numpy as np
from sklearn.model_selection import train_test_split

from app.ml.data import ROOT, load_unique
from app.ml.model import EvidenceNB
from app.predict import load_model
from app.screening_validation import assess, profile
from app.followup_questions import next_question
from app.symptoms import IDS


SEED = 42
REPEATS = 10
START_SYMPTOMS = 2
REPORTS = ROOT / "reports"


def simulate_case(model, row, rng):
    positive = np.flatnonzero(row)
    selected = rng.choice(positive, size=min(START_SYMPTOMS, len(positive)), replace=False)
    evidence = {IDS[i]: True for i in selected}
    initial_ids = set(evidence)
    asked_answers = {}
    while True:
        sid = next_question(evidence, len(asked_answers), model)
        if sid is None:
            break
        answer = bool(row[IDS.index(sid)])
        evidence[sid] = answer
        asked_answers[sid] = answer
    return assess(evidence, model), initial_ids, asked_answers


def main():
    data = load_unique()
    X = data[list(IDS)].to_numpy()
    y = data["prognosis"].to_numpy()
    X_train, X_holdout, y_train, y_holdout = train_test_split(
        X, y, test_size=0.3, stratify=y, random_state=SEED
    )

    # Latih hanya pada partisi train agar holdout tidak bocor ke pembelajaran.
    production_model = load_model()
    model = EvidenceNB(alpha=production_model.alpha).fit(X_train, y_train)

    rng = np.random.default_rng(SEED)
    pair_counts = Counter()
    pair_symptom_status = defaultdict(lambda: defaultdict(Counter))
    pair_examples = defaultdict(list)
    total_wrong_shown = 0
    total_shown = 0
    total_cases = 0
    asked_counts = []

    for _ in range(REPEATS):
        for idx in rng.permutation(len(X_holdout)):
            result, initial_ids, asked_answers = simulate_case(model, X_holdout[idx], rng)
            total_cases += 1
            asked_counts.append(len(asked_answers))
            if not result["ok"]:
                continue
            total_shown += 1
            truth = y_holdout[idx]
            predicted = result["ranking"][0][0]
            if predicted == truth:
                continue

            total_wrong_shown += 1
            pair = (truth, predicted)
            pair_counts[pair] += 1
            for sid in IDS:
                if sid in initial_ids:
                    status = "sudah_positif_di_awal"
                elif sid in asked_answers:
                    status = "ditanya_ya" if asked_answers[sid] else "ditanya_tidak"
                else:
                    status = "tidak_ditanyakan"
                pair_symptom_status[pair][sid][status] += 1

            if len(pair_examples[pair]) < 3:
                pair_examples[pair].append({
                    "top3": [label for label, _ in result["ranking"][:3]],
                    "gejala_awal": sorted(initial_ids),
                    "jawaban_lanjutan": asked_answers,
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
            status = pair_symptom_status[(truth, predicted)][sid]
            contrasts.append({
                "gejala": sid,
                "selisih_profil": round(float(difference), 3),
                "rate_penyakit_sebenarnya": round(float(true_rate), 3),
                "rate_penyakit_prediksi": round(float(pred_rate), 3),
                "sudah_positif_di_awal": status["sudah_positif_di_awal"],
                "ditanya_ya": status["ditanya_ya"],
                "ditanya_tidak": status["ditanya_tidak"],
                "tidak_ditanyakan": status["tidak_ditanyakan"],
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
            "Simulasi menjawab sesuai pola dataset. Selisih profil adalah pembeda statistik, "
            "bukan bukti klinis. Gejala yang tidak ditanyakan bisa jadi tidak dipilih oleh "
            "algoritma atau sudah tercatat pada input awal."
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
        "Gejala pembeda diurutkan berdasarkan selisih profil. Status menunjukkan apakah "
        "gejala sudah positif di input awal, ditanyakan (beserta jawaban), atau tidak ditanyakan.",
        "",
    ]
    if not rows:
        lines.append("Tidak ada hasil salah yang ditampilkan pada simulasi ini.")
    for item in rows:
        lines += [
            f"### {item['sebenarnya']} → {item['diprediksi']} ({item['jumlah']} kasus)",
            "",
            "| Gejala | Selisih | Rate sebenarnya | Rate prediksi | Awal ya | Tanya ya | Tanya tidak | Tidak ditanya |",
            "|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for symptom in item["gejala_pembeda"]:
            lines.append(
                f"| {symptom['gejala']} | {symptom['selisih_profil']:.3f} | "
                f"{symptom['rate_penyakit_sebenarnya']:.3f} | "
                f"{symptom['rate_penyakit_prediksi']:.3f} | "
                f"{symptom['sudah_positif_di_awal']} | {symptom['ditanya_ya']} | "
                f"{symptom['ditanya_tidak']} | {symptom['tidak_ditanyakan']} |"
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
