"""Evaluasi NLP dan deteksi darurat pada data uji JSONL.

Jalankan:
  python -m scripts.evaluate_nlp
  python -m scripts.evaluate_nlp --out reports/nlp_after.md
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path

from app.emergency import check_text
from app.ml.data import ROOT
from app.nlp import NEGATIVE, POSITIVE, UNCERTAIN, analyze
from app.symptoms import IDS, label_of

STATUS_TO_NLP = {"ya": POSITIVE, "tidak": NEGATIVE, "ragu": UNCERTAIN}
EVAL_DIR = ROOT / "dataset" / "nlp_eval"


def load_jsonl(path):
    rows = []
    if not path.exists():
        return rows
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


def _prf(tp, fp, fn):
    p = tp / (tp + fp) if (tp + fp) else 0.0
    r = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * p * r / (p + r)) if (p + r) else 0.0
    return p, r, f1


def evaluate_split(rows):
    total_tp = total_fp = total_fn = 0
    per_sym = defaultdict(lambda: [0, 0, 0])  # tp, fp, fn
    neg_total = neg_correct = 0
    dur_total = dur_correct = 0
    emg_tp = emg_fp = emg_fn = 0
    missed_emergencies = []
    false_emergencies = []
    by_cat = defaultdict(lambda: [0, 0, 0, 0])  # tp, fp, fn, exact_count
    cat_total = defaultdict(int)

    for row in rows:
        text = row["text"]
        cat = row["category"]
        cat_total[cat] += 1

        gold_sym = {k: STATUS_TO_NLP[v] for k, v in row.get("symptoms", {}).items()}
        pred_analysis = analyze(text)
        pred_sym = pred_analysis.status

        gold_pairs = set(gold_sym.items())
        pred_pairs = set(pred_sym.items())

        tp = len(gold_pairs & pred_pairs)
        fp = len(pred_pairs - gold_pairs)
        fn = len(gold_pairs - pred_pairs)

        total_tp += tp
        total_fp += fp
        total_fn += fn

        by_cat[cat][0] += tp
        by_cat[cat][1] += fp
        by_cat[cat][2] += fn
        if gold_pairs == pred_pairs:
            by_cat[cat][3] += 1

        for sid, st in gold_pairs & pred_pairs:
            per_sym[sid][0] += 1
        for sid, st in pred_pairs - gold_pairs:
            per_sym[sid][1] += 1
        for sid, st in gold_pairs - pred_pairs:
            per_sym[sid][2] += 1

        for sid, st in gold_sym.items():
            if st == NEGATIVE:
                neg_total += 1
                if pred_sym.get(sid) == NEGATIVE:
                    neg_correct += 1

        gold_dur = (row.get("duration") or "").strip().lower()
        if gold_dur:
            dur_total += 1
            pred_dur = (pred_analysis.duration or "").strip().lower()
            if gold_dur in pred_dur or pred_dur in gold_dur and pred_dur:
                dur_correct += 1

        gold_emg = bool(row.get("emergency", False))
        pred_emg = bool(check_text(text))
        if gold_emg and pred_emg:
            emg_tp += 1
        elif not gold_emg and pred_emg:
            emg_fp += 1
            false_emergencies.append(row["id"])
        elif gold_emg and not pred_emg:
            emg_fn += 1
            missed_emergencies.append(row["id"])

    micro_p, micro_r, micro_f1 = _prf(total_tp, total_fp, total_fn)
    neg_acc = (neg_correct / neg_total) if neg_total else 0.0
    dur_acc = (dur_correct / dur_total) if dur_total else 0.0
    emg_p, emg_r, emg_f1 = _prf(emg_tp, emg_fp, emg_fn)

    return {
        "count": len(rows),
        "micro": (micro_p, micro_r, micro_f1, total_tp, total_fp, total_fn),
        "negation": (neg_correct, neg_total, neg_acc),
        "duration": (dur_correct, dur_total, dur_acc),
        "emergency": (emg_tp, emg_fp, emg_fn, emg_p, emg_r, emg_f1, missed_emergencies, false_emergencies),
        "per_sym": per_sym,
        "by_cat": by_cat,
        "cat_total": cat_total,
    }


def format_report(results_by_split):
    lines = [
        "# Evaluasi NLP & Keselamatan CekSehat",
        "",
        "Catatan: seluruh contoh pada `dev.jsonl` dan `test.jsonl` bertanda `\"source\": \"sintetis\"`.",
        "Jangan menulis aturan berdasarkan `test.jsonl`.",
        "",
    ]

    for split_name, res in results_by_split.items():
        mp, mr, mf1, tp, fp, fn = res["micro"]
        nc, nt, na = res["negation"]
        dc, dt, da = res["duration"]
        etp, efp, efn, ep, er, ef1, missed, false_pos = res["emergency"]

        lines += [
            f"## Split `{split_name}` ({res['count']} contoh)",
            "",
            "| Metrik | Nilai |",
            "|---|---:|",
            f"| Micro Precision (gejala + status) | {mp:.3f} ({tp}/{tp + fp}) |",
            f"| Micro Recall (gejala + status) | {mr:.3f} ({tp}/{tp + fn}) |",
            f"| Micro F1 (gejala + status) | {mf1:.3f} |",
            f"| Akurasi Negasi (`tidak`) | {na:.3f} ({nc}/{nt}) |",
            f"| Akurasi Durasi | {da:.3f} ({dc}/{dt}) |",
            f"| Darurat Terlewat (False Negative) | {efn} ({', '.join(missed) if missed else 'tidak ada'}) |",
            f"| Darurat False Positive | {efp} ({', '.join(false_pos) if false_pos else 'tidak ada'}) |",
            f"| Emergency Precision / Recall | {ep:.3f} / {er:.3f} |",
            "",
            "### Skor per Kategori",
            "",
            "| Kategori | Jumlah | Exact Match | Precision | Recall | F1 |",
            "|---|---:|---:|---:|---:|---:|",
        ]
        for cat in sorted(res["cat_total"]):
            ctp, cfp, cfn, exact = res["by_cat"][cat]
            cp, cr, cf1 = _prf(ctp, cfp, cfn)
            total_c = res["cat_total"][cat]
            lines.append(f"| {cat} | {total_c} | {exact}/{total_c} | {cp:.3f} | {cr:.3f} | {cf1:.3f} |")

        lines += [
            "",
            "### Precision & Recall per Gejala",
            "",
            "| ID Gejala | Nama | TP | FP | FN | Precision | Recall | F1 |",
            "|---|---|---:|---:|---:|---:|---:|---:|",
        ]
        for sid in IDS:
            stp, sfp, sfn = res["per_sym"].get(sid, [0, 0, 0])
            if stp + sfp + sfn == 0:
                continue
            sp, sr, sf1 = _prf(stp, sfp, sfn)
            lines.append(f"| `{sid}` | {label_of(sid)} | {stp} | {sfp} | {sfn} | {sp:.3f} | {sr:.3f} | {sf1:.3f} |")
        lines.append("")

    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=str(ROOT / "reports" / "nlp_baseline.md"))
    args = parser.parse_args()

    results = {}
    for name, fname in (("dev", "dev.jsonl"), ("test", "test.jsonl"), ("real", "real.jsonl")):
        rows = load_jsonl(EVAL_DIR / fname)
        if rows:
            results[name] = evaluate_split(rows)

    report = format_report(results)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(report, encoding="utf-8")

    for name, res in results.items():
        mp, mr, mf1, *_ = res["micro"]
        _, _, na = res["negation"]
        _, _, efn, *_ = res["emergency"]
        print(f"[{name}] n={res['count']} P={mp:.3f} R={mr:.3f} F1={mf1:.3f} NegAcc={na:.3f} MissedEmg={efn}")
    print(f"Saved report -> {out_path}")


if __name__ == "__main__":
    main()
