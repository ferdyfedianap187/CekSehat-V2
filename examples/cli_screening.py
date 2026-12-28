"""Skrining lewat terminal. Jalankan: python -m examples.cli_screening"""
from app.diseases import BY_LABEL
from app.emergency import RED_FLAGS, check_evidence, check_text
from app.followup_questions import followup_questions, next_question
from app.nlp import POSITIVE, analyze
from app.screening_validation import assess
from app.symptoms import label_of

ANSWERS = {"ya": True, "tidak": False, "ragu": None}


def ask(question):
    while True:
        value = input(f"\n{question}\nJawab (ya/tidak/ragu): ").lower().strip()
        if value in ANSWERS:
            return ANSWERS[value]


def emergency(flags):
    print("\nTANDA BAHAYA. Segera ke IGD atau hubungi 119/112 (krisis jiwa: 119 ext 8).")
    for flag in flags:
        print("-", RED_FLAGS[flag][0])
    raise SystemExit


def main():
    text = input("Ceritakan keluhan kamu: ")
    if check_text(text):
        emergency(check_text(text))
    print("\nApakah saat ini ada salah satu dari berikut?")
    for label, _ in RED_FLAGS.values():
        print("-", label)
    if input("(ya/tidak): ").lower().strip() != "tidak":
        emergency([])
    evidence = {}
    for sid, status in analyze(text).status.items():
        note = "terdeteksi" if status == POSITIVE else "perlu konfirmasi"
        evidence[sid] = ask(f"[{note}] {label_of(sid)}?")
    asked = 0
    while any(v is True for v in evidence.values()):
        if check_evidence(evidence):
            emergency(check_evidence(evidence))
        sid = next_question(evidence, asked)
        if sid is None:
            break
        evidence[sid] = ask(followup_questions[sid])
        asked += 1
    result = assess(evidence)
    print("\n===== HASIL SKRINING AWAL =====")
    if result["ok"]:
        print("Pola paling sesuai:", BY_LABEL[result["ranking"][0][0]]["name"])
    else:
        print("Belum dapat memberikan hasil yang memadai:", " ".join(result["reasons"]))
    print("Ini bukan diagnosis medis.")


if __name__ == "__main__":
    main()
