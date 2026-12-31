import os
import secrets
from io import BytesIO
from pathlib import Path
from uuid import uuid4

from PIL import Image, UnidentifiedImageError

from flask import Blueprint, abort, current_app, jsonify, redirect, render_template, request, send_from_directory, session, url_for

from . import MAX_COMPLAINT_CHARS, session_store
from . import history_store
from .chat_engine import handle_chat_turn, initial_chat_state
from .diseases import BY_LABEL
from .emergency import RED_FLAGS, SOURCES, check_evidence, check_text
from .followup_questions import MAX_QUESTIONS, followup_questions, next_question
from .llm_extractor import is_llm_configured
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
        sent = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token", "")
        if not sent or not secrets.compare_digest(sent.encode(), session.get("csrf", "").encode()):
            abort(400)


def current():
    return session_store.load(session.get("sid", ""))


def store(state):
    session["sid"] = session_store.save(state, session.get("sid"))


def persist_history(state):
    # Jangan membuat riwayat hanya karena halaman dibuka, login, atau logout.
    # Simpan hanya percakapan yang benar-benar berisi pesan dari pengguna.
    has_user_message = (
        isinstance(state, dict)
        and any(
            isinstance(message, dict)
            and message.get("role") == "user"
            and str(message.get("text", message.get("content", ""))).strip()
            for message in state.get("chat_messages", [])
        )
    )
    if session.get("user_id") and has_user_message:
        conversation_id = history_store.save_conversation(
            session["user_id"], session.get("conversation_id"), state
        )
        if conversation_id:
            session["conversation_id"] = conversation_id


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
    state = current()
    if not state or "chat_messages" not in state:
        chat_state = initial_chat_state()
    else:
        chat_state = state
    return render_template(
        "index.html",
        tahap="awal",
        keluhan="",
        galat=None,
        chat_messages=chat_state["chat_messages"],
        chat_stage=chat_state["stage"],
        llm_configured=is_llm_configured(),
        llm_consent=bool(chat_state.get("llm_consent", False)),
        user_email=history_store.email_for(session["user_id"]) if session.get("user_id") else None,
        user_profile=history_store.get_user(session["user_id"]) if session.get("user_id") else None,
    )


@main.route("/api/chat", methods=["POST"])
def api_chat():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Format permintaan tidak valid."}), 400

    raw_message = payload.get("message", "")
    if raw_message is None:
        raw_message = ""
    if not isinstance(raw_message, str):
        return jsonify({"error": "Pesan harus berupa teks."}), 400
    message = raw_message.strip()

    quick_answer = payload.get("quick_answer")
    allowed_quick_answers = {"ya", "tidak", "tidak_yakin", "tidak_ada", *RED_FLAGS}
    if quick_answer is not None and (
        not isinstance(quick_answer, str) or quick_answer not in allowed_quick_answers
    ):
        return jsonify({"error": "Pilihan jawaban tidak valid."}), 400

    if "llm_consent" in payload and not isinstance(payload["llm_consent"], bool):
        return jsonify({"error": "Persetujuan pemrosesan AI tidak valid."}), 400

    if len(message) > MAX_COMPLAINT_CHARS:
        return jsonify({"error": f"Pesan terlalu panjang (maksimal {MAX_COMPLAINT_CHARS} karakter)."}), 400

    state = current()
    if not state or "chat_messages" not in state:
        state = initial_chat_state()

    if "llm_consent" in payload:
        state["llm_consent"] = bool(payload.get("llm_consent"))

    outcome = handle_chat_turn(state, message, quick_answer=quick_answer)
    if "error" in outcome:
        return jsonify({"error": outcome["error"]}), 400

    if outcome.get("emergency"):
        persist_history(state)
        session_store.delete(session.pop("sid", ""))
        session.pop("conversation_id", None)
        return jsonify({
            "stage": "darurat",
            "emergency": True,
            "messages": state["chat_messages"],
        })

    store(state)
    persist_history(state)
    return jsonify({
        "stage": state["stage"],
        "emergency": False,
        "messages": state["chat_messages"],
    })


@main.route("/api/chat/reset", methods=["POST"])
def api_chat_reset():
    persist_history(current())
    session_store.delete(session.pop("sid", ""))
    session.pop("conversation_id", None)
    fresh = initial_chat_state()
    store(fresh)
    return jsonify({
        "stage": fresh["stage"],
        "messages": fresh["chat_messages"],
    })


@main.route("/akun/daftar", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        try:
            user_id = history_store.create_user(request.form.get("email", ""), request.form.get("password", ""), request.form.get("display_name", ""))
        except ValueError as exc:
            return render_template("auth.html", mode="register", error=str(exc)), 400
        session.clear()
        session.permanent = True
        session["user_id"] = user_id
        session["csrf"] = secrets.token_urlsafe(24)
        store(initial_chat_state())
        return redirect(url_for("main.home"))
    return render_template("auth.html", mode="register", error=None)


@main.route("/akun/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user_id = history_store.authenticate(request.form.get("email", ""), request.form.get("password", ""))
        if not user_id:
            return render_template("auth.html", mode="login", error="Email atau password salah."), 400
        guest_state = current()
        session.clear()
        session.permanent = True
        session["user_id"] = user_id
        session["csrf"] = secrets.token_urlsafe(24)
        if guest_state and any(m.get("role") == "user" for m in guest_state.get("chat_messages", [])):
            session["conversation_id"] = history_store.save_conversation(user_id, None, guest_state)
            store(guest_state)
        else:
            store(initial_chat_state())
        return redirect(url_for("main.home"))
    return render_template("auth.html", mode="login", error=None)



@main.route("/tentang")
def about():
    user_id = session.get("user_id")
    return render_template("about.html", user_profile=history_store.get_user(user_id) if user_id else None)


@main.route("/akun/profil", methods=["GET", "POST"])
def account_profile():
    if not session.get("user_id"):
        return redirect(url_for("main.login"))
    user = history_store.get_user(session["user_id"])
    error = None
    if request.method == "POST":
        avatar_filename = None
        upload = request.files.get("avatar")
        if upload and upload.filename:
            try:
                raw = upload.read(2 * 1024 * 1024 + 1)
                if len(raw) > 2 * 1024 * 1024:
                    raise ValueError("Ukuran foto maksimal 2 MB.")
                image = Image.open(BytesIO(raw))
                if image.width * image.height > 16_000_000:
                    raise ValueError("Resolusi foto terlalu besar. Gunakan foto yang lebih kecil.")
                image.verify()
                image = Image.open(BytesIO(raw)).convert("RGB")
                image.thumbnail((512, 512))
                avatar_filename = uuid4().hex + ".jpg"
                folder = Path(current_app.instance_path) / "avatars"
                folder.mkdir(parents=True, exist_ok=True)
                image.save(folder / avatar_filename, format="JPEG", quality=88, optimize=True)
            except (UnidentifiedImageError, OSError):
                error = "File harus berupa gambar JPG, PNG, atau WebP yang valid."
            except ValueError as exc:
                error = str(exc)
        if not error:
            try:
                history_store.update_profile(
                    session["user_id"], request.form.get("email", ""),
                    request.form.get("display_name", ""), request.form.get("bio", ""),
                    avatar_filename,
                )
                return redirect(url_for("main.home"))
            except ValueError as exc:
                error = str(exc)
        user = history_store.get_user(session["user_id"])
    return render_template("profile.html", user=user, error=error)


@main.route("/akun/avatar/<filename>")
def profile_avatar(filename):
    if not session.get("user_id"):
        abort(404)
    if not filename.endswith(".jpg") or "/" in filename or chr(92) in filename:
        abort(404)
    return send_from_directory(Path(current_app.instance_path) / "avatars", filename)


@main.route("/akun/logout", methods=["POST"])
def logout():
    persist_history(current())
    session_store.delete(session.pop("sid", ""))
    session.clear()
    return redirect(url_for("main.home"))


@main.route("/api/history", methods=["GET"])
def api_history():
    if not session.get("user_id"):
        return jsonify({"error": "Login untuk melihat riwayat.", "items": []}), 401
    return jsonify({"items": history_store.list_conversations(session["user_id"])})


@main.route("/api/history/<conversation_id>", methods=["POST"])
def api_history_open(conversation_id):
    if not session.get("user_id"):
        return jsonify({"error": "Login untuk membuka riwayat."}), 401
    state = history_store.get_conversation(session["user_id"], conversation_id)
    if not state:
        return jsonify({"error": "Riwayat tidak ditemukan."}), 404
    session_store.delete(session.pop("sid", ""))
    session["conversation_id"] = conversation_id
    store(state)
    return jsonify({"stage": state.get("stage", "awal"), "messages": state.get("chat_messages", [])})


@main.route("/api/history/<conversation_id>/delete", methods=["POST"])
def api_history_delete(conversation_id):
    if not session.get("user_id"):
        return jsonify({"error": "Login untuk menghapus riwayat."}), 401
    deleted = history_store.delete_conversation(session["user_id"], conversation_id)
    active_reset = False
    if deleted and session.get("conversation_id") == conversation_id:
        session.pop("conversation_id", None)
        session_store.delete(session.pop("sid", ""))
        fresh = initial_chat_state()
        store(fresh)
        active_reset = True
    return jsonify({"deleted": deleted, "active_reset": active_reset,
                    "messages": fresh["chat_messages"] if active_reset else []}), (200 if deleted else 404)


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
