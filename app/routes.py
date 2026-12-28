import secrets

from flask import Blueprint, abort, redirect, render_template, request, session, url_for

from . import MAX_COMPLAINT_CHARS, session_store
from .diseases import BY_LABEL
from .emergency import RED_FLAGS, SOURCES, check_evidence, check_text
from .followup_questions import MAX_QUESTIONS, followup_questions, next_question
from .nlp import NEGATIVE, POSITIVE, analyze
from .screening_validation import FOREIGN, TYPICAL, assess, profile
from .symptoms import IDS, label_of

main = Blueprint("main", __name__)

ANSWERS = {"ya": True, "tidak": False, "tidak_yakin": None}
ALTERNATIVE_MIN_SCORE = 0.05


def csrf_token():
    if "csrf" not in session:
        session["csrf"] = secrets.token_urlsafe(24)
    return session["csrf"]


@main.app_context_processor
def inject_csrf():
    return {"csrf_token": csrf_token, "max_chars": MAX_COMPLAINT_CHARS}


@main.before_request
def check_csrf():
    if request.method == "POST":
        sent = request.form.get("csrf_token", "")
        if not sent or not secrets.compare_digest(sent.encode(), session.get("csrf", "").encode()):
            abort(400)


def current():
    return session_store.load(session.get("sid", ""))


def store(state):
    session["sid"] = session_store.save(state, session.get("sid"))


def emergency_page(flags):
    session_store.delete(session.pop("sid", ""))
    return render_template(
        "emergency.html",
        tanda=[RED_FLAGS[f][0] for f in flags],
        jiwa="self_harm" in flags,
        medis=any(f != "self_harm" for f in flags),
        sumber=SOURCES,
    )


@main.route("/")
def home():
    return render_template("index.html", tahap="awal", keluhan="", galat=None)


@main.route("/skrining", methods=["GET"])
def lanjut():
    state = current()
    if not state:
        return redirect(url_for("main.home"))
    stage = state["stage"]
    if stage == "selesai":
        return redirect(url_for("main.hasil"))
    detected = [
        {"id": sid, "label": label_of(sid), "status": status}
        for sid, status in state["detected"].items()
    ]
    history = [{"tanya": followup_questions[sid], "jawab": state["evidence"].get(sid)} for sid in state["asked"]]
    return render_template(
        "index.html", tahap=stage, keluhan=state["keluhan"], catatan=state["notes"],
        red_flags=RED_FLAGS, detected=detected, history=history,
        qid=state.get("question"), pertanyaan=followup_questions.get(state.get("question")),
        nomor=len(state["asked"]) + 1, maksimum=MAX_QUESTIONS, galat=None,
    )


@main.route("/skrining", methods=["POST"])
def skrining():
    keluhan = request.form.get("keluhan", "").strip()
    error = None
    if not keluhan:
        error = "Keluhan masih kosong. Ceritakan apa yang kamu rasakan."
    elif len(keluhan) > MAX_COMPLAINT_CHARS:
        error = f"Keluhan terlalu panjang (maksimal {MAX_COMPLAINT_CHARS} karakter)."
    elif not any(c.isalpha() for c in keluhan):
        error = "Masukan belum dapat dipahami. Tulis keluhan dengan kalimat."
    if error:
        return render_template("index.html", tahap="awal", keluhan=keluhan[:MAX_COMPLAINT_CHARS], galat=error), 400

    # 1) tanda bahaya diperiksa lebih dulu
    flags = check_text(keluhan)
    if flags:
        return emergency_page(flags)

    # 2) deteksi gejala
    result = analyze(keluhan)
    if not result.status or all(v == NEGATIVE for v in result.status.values()):
        denied = [label_of(k) for k in result.ids(NEGATIVE)]
        message = "Saya belum menemukan gejala yang kamu rasakan dari kalimat tersebut."
        if denied:
            message += " Yang kamu sangkal: " + ", ".join(denied) + "."
        message += " Coba ceritakan yang kamu alami, misalnya “saya demam dan batuk sejak kemarin”."
        return render_template("index.html", tahap="awal", keluhan=keluhan, galat=message)

    notes = list(result.notes)
    if result.duration:
        notes.append(f"Durasi yang kamu sebutkan: {result.duration}.")
    session_store.delete(session.pop("sid", ""))
    store({"keluhan": keluhan, "detected": result.status, "notes": notes, "evidence": {},
           "asked": [], "question": None, "stage": "bahaya"})
    return redirect(url_for("main.lanjut"), code=303)


def advance(state):
    """Tentukan pertanyaan berikutnya atau selesaikan skrining."""
    has_positive = any(v is True for v in state["evidence"].values())
    question = next_question(state["evidence"], len(state["asked"])) if has_positive else None
    state["question"] = question
    state["stage"] = "tanya" if question else "selesai"


@main.route("/proses-followup", methods=["POST"])
def proses_followup():
    state = current()
    if not state:
        return redirect(url_for("main.home"), code=303)
    stage = request.form.get("tahap")
    action = request.form.get("aksi", "jawab")

    if stage != state["stage"]:  # tombol kembali / kirim ganda
        return redirect(url_for("main.lanjut"), code=303)

    if stage == "bahaya":
        chosen = request.form.getlist("bahaya")
        if not chosen or any(c not in RED_FLAGS and c != "tidak_ada" for c in chosen):
            abort(400)
        flags = [c for c in chosen if c in RED_FLAGS]
        if flags:
            return emergency_page(flags)
        state["stage"] = "konfirmasi"

    elif stage == "konfirmasi":
        answers = {}
        for sid in state["detected"]:
            value = request.form.get(f"g_{sid}")
            if value not in ANSWERS:
                abort(400)
            answers[sid] = ANSWERS[value]
        state["evidence"] = answers
        flags = check_evidence(state["evidence"])
        if flags:
            return emergency_page(flags)
        advance(state)

    elif stage == "tanya":
        if action == "kembali":
            if state["asked"]:
                last = state["asked"].pop()
                state["evidence"].pop(last, None)
                state["question"] = last
            else:
                state["evidence"], state["question"], state["stage"] = {}, None, "konfirmasi"
        elif action == "selesai":
            state["stage"], state["question"] = "selesai", None
        else:
            value = request.form.get("jawaban")
            sid = request.form.get("qid")
            if sid != state["question"]:
                return redirect(url_for("main.lanjut"), code=303)
            if value not in ANSWERS or sid not in IDS:
                abort(400)
            state["evidence"][sid] = ANSWERS[value]
            state["asked"].append(sid)
            flags = check_evidence(state["evidence"])
            if flags:
                return emergency_page(flags)
            advance(state)
    else:
        abort(400)

    store(state)
    return redirect(url_for("main.lanjut"), code=303)


def build_result(evidence):
    outcome = assess(evidence)
    positive = [k for k in IDS if evidence.get(k) is True]
    data = {
        "ya": [label_of(k) for k in positive],
        "tidak": [label_of(k) for k in IDS if k in evidence and evidence[k] is False],
        "ragu": [label_of(k) for k in IDS if k in evidence and evidence[k] is None],
        "ok": outcome["ok"], "alasan": outcome["reasons"], "utama": None, "alternatif": [],
    }
    if outcome["ok"]:
        label, _ = outcome["ranking"][0]
        theta = profile(label)
        data["utama"] = BY_LABEL[label]
        data["cocok"] = [label_of(k) for k in positive if theta[k] >= TYPICAL]
        data["tidak_khas"] = [label_of(k) for k in positive if theta[k] < FOREIGN]
        data["berlawanan"] = [label_of(k) for k in IDS if evidence.get(k) is False and theta[k] >= TYPICAL]
        data["belum"] = [label_of(k) for k in IDS if evidence.get(k) is None and theta[k] >= TYPICAL]
        data["alternatif"] = [BY_LABEL[other] for other, score in outcome["ranking"][1:3]
                              if score >= ALTERNATIVE_MIN_SCORE]
    return data


@main.route("/hasil")
def hasil():
    state = current()
    if not state or state["stage"] != "selesai":
        return redirect(url_for("main.lanjut"))
    return render_template("result.html", hasil=build_result(state["evidence"]),
                           catatan=state["notes"], sumber=SOURCES,
                           nyeri_dada=state["evidence"].get("chest_pain") is True)


@main.route("/ulang", methods=["POST"])
def ulang():
    session_store.delete(session.pop("sid", ""))
    return redirect(url_for("main.home"), code=303)
