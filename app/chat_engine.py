"""Mesin percakapan berkelanjutan untuk CekSehat.

Menggabungkan NLP (app.nlp), deteksi tanda bahaya (app.emergency),
pertanyaan lanjutan adaptif (app.followup_questions), dan validasi skrining
(app.screening_validation) dalam alur percakapan ala asisten AI.
"""
import re

from .diseases import BY_LABEL
from .emergency import RED_FLAGS, SOURCES, check_evidence, check_text
from .followup_questions import MAX_QUESTIONS, followup_questions, next_question
from .llm_extractor import extract_with_fallback
from .nlp import NEGATIVE, POSITIVE, analyze
from .predict import rank
from .screening_validation import FOREIGN, TYPICAL, assess, profile
from .symptoms import IDS, label_of

ALTERNATIVE_MIN_SCORE = 0.05

_GREETINGS = {
    "halo", "hai", "hi", "hello", "hei", "pagi", "siang", "sore", "malam",
    "assalamualaikum", "permisi", "tes", "test", "p",
}
_THANKS = {"terima kasih", "makasih", "thanks", "thank you", "oke terima kasih", "sip makasih"}

_YES_PATTERNS = re.compile(
    r"^(?:ya|iya|iyaa|yaa|betul|benar|ada|mengalami|saya alami|ya,? saya alami|yup|yep|hooh|he\s*eh|iya ada|benar ada|betul ada|kadang(?:-kadang)?|lumayan|sedikit)\b",
    re.I,
)
_NO_PATTERNS = re.compile(
    r"^(?:tidak ada|nggak ada|gak ada|tidak alami|tidak|enggak|nggak|gak|ga|ndak|bukan|nope|tdk|gk)\b",
    re.I,
)
_UNSURE_PATTERNS = re.compile(
    r"^(?:(?:ya\s+allah\s+)?(?:saya\s+)?(?:tidak|ga|gak|enggak|nggak)\s+ta[uh]u?|tidak yakin|belum yakin|ragu|kurang tahu|tidak tahu|gak tahu|gatau|entah|mungkin|kurang yakin|belum tahu|sepertinya(?: iya)?|kayaknya)\b",
    re.I,
)
_AMBIGUOUS_PAST = re.compile(r"^(?:pernah(?:\s+sekali)?|dulu\s+pernah)\b", re.I)

_HEALTH_HINTS = (
    "sakit", "nyeri", "perih", "linu", "pegal", "demam", "batuk", "pilek", "pusing",
    "mual", "muntah", "diare", "gatal", "ruam", "bengkak", "sesak", "lemas", "lelah",
    "gejala", "keluhan", "penyakit", "obat", "dokter", "kesehatan", "sehat", "badan",
    "tubuh", "kepala", "perut", "dada", "tenggorokan", "kulit", "mata", "telinga",
    "hidung", "napas", "jantung", "tidur", "nafsu makan", "skrining", "periksa",
)


def _normalize_text(text):
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", text.lower())).strip()


def _parse_yes_no_unsure(text):
    cleaned = text.strip()
    for pattern, key in (
        (_UNSURE_PATTERNS, "tidak_yakin"),
        (_YES_PATTERNS, "ya"),
        (_NO_PATTERNS, "tidak"),
    ):
        match = pattern.match(cleaned)
        if match:
            rest = cleaned[match.end():].lstrip(" ,.;:-")
            return key, rest
    return None, ""


def _prefix_end(text):
    for pattern in (_UNSURE_PATTERNS, _YES_PATTERNS, _NO_PATTERNS):
        match = pattern.match(text.strip())
        if match:
            return match.end()
    return 0


def _is_health_related(text):
    low = text.lower()
    return any(word in low for word in _HEALTH_HINTS)


def build_result_data(evidence):
    """Bangun ringkasan hasil skrining menggunakan validasi dan model yang ada."""
    outcome = assess(evidence)
    positive = [k for k in IDS if evidence.get(k) is True]
    data = {
        "ya": [label_of(k) for k in positive],
        "tidak": [label_of(k) for k in IDS if k in evidence and evidence[k] is False],
        "ragu": [label_of(k) for k in IDS if k in evidence and evidence[k] is None],
        "ok": outcome["ok"],
        "alasan": outcome["reasons"],
        "utama": None,
        "alternatif": [],
        "cocok": [],
        "tidak_khas": [],
        "berlawanan": [],
        "belum": [],
    }
    if outcome["ok"]:
        label, _ = outcome["ranking"][0]
        theta = profile(label)
        main_disease = BY_LABEL[label]
        data["utama"] = {
            "name": main_disease["name"],
            "summary": main_disease["summary"],
            "advice": main_disease["advice"],
            "care": main_disease["care"],
            "url": main_disease["url"],
        }
        data["cocok"] = [label_of(k) for k in positive if theta[k] >= TYPICAL]
        data["tidak_khas"] = [label_of(k) for k in positive if theta[k] < FOREIGN]
        data["berlawanan"] = [label_of(k) for k in IDS if evidence.get(k) is False and theta[k] >= TYPICAL]
        data["belum"] = [label_of(k) for k in IDS if evidence.get(k) is None and theta[k] >= TYPICAL]
        data["alternatif"] = [
            {"name": BY_LABEL[other]["name"], "summary": BY_LABEL[other]["summary"]}
            for other, score in outcome["ranking"][1:3]
            if score >= ALTERNATIVE_MIN_SCORE
        ]
    return data


def _format_question_prompt(qid, nomor):
    question_text = followup_questions[qid]
    lead_ins = (
        "Untuk membantu memperjelas kondisimu, ",
        "Baik, saya catat. Selanjutnya, ",
        "Terima kasih. Untuk melengkapi gambaran gejalanya, ",
        "Satu pertanyaan lagi untuk memastikan polanya: ",
    )
    prefix = lead_ins[(nomor - 1) % len(lead_ins)]
    # Pastikan huruf awal pertanyaan tetap natural setelah koma/titik dua
    lowered = question_text[0].lower() + question_text[1:] if question_text else ""
    return f"{prefix}{lowered}"


def _make_emergency_payload(flags, state=None):
    return {
        "stage": "darurat",
        "emergency": {
            "tanda": [RED_FLAGS[f][0] for f in flags],
            "jiwa": "self_harm" in flags,
            "medis": any(f != "self_harm" for f in flags),
            "sumber": [{"name": n, "url": u} for n, u in SOURCES],
        },
        "messages": state.get("chat_messages", []) if state else [],
    }


_TRAVEL_CANDIDATES = {"Malaria", "Dengue", "Typhoid", "hepatitis A"}

_CONTEXT_PROMPTS = {
    "duration": (
        "DURASI KELUHAN",
        "Sudah berapa lama keluhan ini kamu rasakan (misalnya: sejak pagi, 2 hari, atau 1 minggu)?",
    ),
    "severity": (
        "TINGKAT KEPARAHAN",
        "Seberapa berat keluhan ini mengganggu aktivitasmu saat ini: ringan, sedang, atau berat?",
    ),
    "age": (
        "USIA",
        "Berapa usiamu saat ini? (CekSehat ditujukan untuk orang dewasa.)",
    ),
    "travel": (
        "RIWAYAT BEPERGIAN",
        "Dalam 2–4 minggu terakhir, apakah kamu baru bepergian ke luar kota atau daerah endemis?",
    ),
}


def _extract_context(text):
    low = text.lower()
    ctx = {}
    age_m = re.search(r"\b(?:umur|usia)\s*(\d{1,3})\s*(?:tahun|thn|th)?\b", low)
    if not age_m:
        age_m = re.search(r"\b(\d{1,2})\s*(?:tahun|thn)\b", low)
    if age_m:
        val = int(age_m.group(1))
        if 1 <= val <= 120:
            ctx["age"] = f"{val} tahun"

    if re.search(r"\b(?:ringan|sedikit|agak)\b", low):
        ctx["severity"] = "ringan"
    elif re.search(r"\b(?:sedang|lumayan|cukup mengganggu)\b", low):
        ctx["severity"] = "sedang"
    elif re.search(r"\b(?:berat|parah|sangat mengganggu|banget|hebat)\b", low):
        ctx["severity"] = "berat"

    if re.search(r"\b(?:bepergian|keluar kota|luar kota|pulang dari|mudik|daerah endemis|travel)\b", low):
        ctx["travel"] = "tidak" if re.search(r"\b(?:tidak|gak|ga|belum)\b", low) else "ya"
    return ctx


def _needs_travel(state):
    ev = state.get("evidence", {})
    if ev.get("fever") is True:
        return True
    known = [k for k, v in ev.items() if v is not None]
    if not known:
        return False
    top_labels = {lbl for lbl, _ in rank(ev)[:3]}
    return bool(top_labels & _TRAVEL_CANDIDATES)


def _next_context_question(state):
    asked = set(state.get("context_asked", []))
    order = ["duration", "severity", "age"]
    if _needs_travel(state):
        order.append("travel")
    for key in order:
        if key not in asked and not state.get(key):
            return key
    return None


def _advance_chat(state):
    has_positive = any(v is True for v in state["evidence"].values())
    qid = next_question(state["evidence"], len(state["asked"])) if has_positive else None
    state["question"] = qid
    state["context_q"] = None
    if qid:
        state["stage"] = "tanya"
        nomor = len(state["asked"]) + 1
        state["chat_messages"].append({
            "role": "bot",
            "kind": "question",
            "kicker": f"PERTANYAAN LANJUTAN {nomor} DARI MAKS. {MAX_QUESTIONS}",
            "text": _format_question_prompt(qid, nomor),
            "qid": qid,
            "nomor": nomor,
            "maksimum": MAX_QUESTIONS,
        })
        return

    ctx_key = _next_context_question(state) if has_positive else None
    if ctx_key:
        state["stage"] = "tanya"
        state["context_q"] = ctx_key
        state.setdefault("context_asked", []).append(ctx_key)
        kicker, prompt = _CONTEXT_PROMPTS[ctx_key]
        state["chat_messages"].append({
            "role": "bot",
            "kind": "context_question",
            "kicker": kicker,
            "text": prompt,
            "context_q": ctx_key,
        })
        return

    state["stage"] = "selesai"
    result = build_result_data(state["evidence"])
    state["chat_messages"].append({
        "role": "bot",
        "kind": "result",
        "text": (
            "Terima kasih sudah menjawab pertanyaan saya. Berikut ringkasan skrining awal "
            "berdasarkan keluhan dan jawaban yang kamu berikan:"
        ),
        "result": result,
        "notes": state.get("notes", []),
        "nyeri_dada": state["evidence"].get("chest_pain") is True,
    })


def initial_chat_state():
    return {
        "keluhan": "",
        "detected": {},
        "notes": [],
        "evidence": {},
        "asked": [],
        "question": None,
        "stage": "awal",
        "chat_messages": [
            {
                "role": "bot",
                "kind": "welcome",
                "text": (
                    "Halo! Selamat datang di CekSehat. Ceritakan keluhan kesehatan yang sedang kamu alami. "
                    "Saya akan membantu mengidentifikasi gejala dan melakukan skrining awal melalui beberapa pertanyaan terarah."
                ),
            }
        ],
    }


def handle_chat_turn(state, user_text, quick_answer=None):
    """Proses satu giliran percakapan pengguna dan perbarui state."""
    text = (user_text or "").strip()
    if not text and quick_answer:
        if quick_answer == "tidak_ada":
            text = "Tidak ada satu pun"
        elif quick_answer in RED_FLAGS:
            text = RED_FLAGS[quick_answer][0]
        else:
            label_map = {"ya": "Ya, saya alami", "tidak": "Tidak", "tidak_yakin": "Tidak yakin"}
            text = label_map.get(quick_answer, "")

    if not text:
        return {"error": "Pesan masih kosong. Ceritakan keluhan atau ketik jawabanmu."}

    state["chat_messages"].append({"role": "user", "kind": "text", "text": text})

    # 1) Selalu periksa tanda bahaya pada setiap pesan pengguna
    flags = check_text(text)
    if flags:
        state["stage"] = "darurat"
        state["chat_messages"].append({
            "role": "bot",
            "kind": "emergency",
            "text": "Saya mendeteksi tanda bahaya yang memerlukan penanganan medis segera.",
            "emergency": {
                "tanda": [RED_FLAGS[f][0] for f in flags],
                "jiwa": "self_harm" in flags,
                "medis": any(f != "self_harm" for f in flags),
                "sumber": [{"name": n, "url": u} for n, u in SOURCES],
            },
        })
        return {"state": state, "emergency": True}

    norm = _normalize_text(text)

    # 2) Jika masih tahap awal (menunggu keluhan utama)
    if state["stage"] in ("awal", "selesai"):
        if state["stage"] == "selesai":
            # Mulai sesi baru otomatis jika user bercerita keluhan baru setelah selesai
            fresh = initial_chat_state()
            fresh["chat_messages"].append({"role": "user", "kind": "text", "text": text})
            state.clear()
            state.update(fresh)

        if norm in _GREETINGS:
            state["chat_messages"].append({
                "role": "bot",
                "kind": "text",
                "text": (
                    "Halo! Saya siap membantu melakukan skrining kesehatan awal. "
                    "Bisa ceritakan apa yang sedang kamu rasakan saat ini dan sejak kapan?"
                ),
            })
            return {"state": state}

        if norm in _THANKS:
            state["chat_messages"].append({
                "role": "bot",
                "kind": "text",
                "text": "Sama-sama! Jika ada keluhan kesehatan lain yang ingin ditanyakan, silakan ceritakan saja.",
            })
            return {"state": state}

        extracted = extract_with_fallback(text, consent=bool(state.get("llm_consent", False)))
        result = extracted.analysis
        pos_ids = [sid for sid, st in result.status.items() if st == POSITIVE]
        neg_ids = [sid for sid, st in result.status.items() if st == NEGATIVE]
        unc_ids = [sid for sid, st in result.status.items() if st == "uncertain"]

        if not pos_ids and not unc_ids:
            if not _is_health_related(text):
                state["chat_messages"].append({
                    "role": "bot",
                    "kind": "text",
                    "text": (
                        "Maaf, CekSehat hanya memiliki pengetahuan tentang skrining kesehatan awal "
                        "untuk 20 kondisi medis dan tidak dapat menjawab pertanyaan di luar topik kesehatan. "
                        "Jika kamu sedang merasa kurang sehat, ceritakan keluhan fisik yang kamu alami."
                    ),
                })
                return {"state": state}

            msg = "Saya belum menangkap gejala spesifik dari ceritamu."
            if neg_ids:
                msg += " Kamu menyebutkan tidak mengalami: " + ", ".join(label_of(k) for k in neg_ids) + "."
            msg += (
                " Coba ceritakan gejala yang sedang kamu rasakan dengan lebih jelas, "
                "misalnya \"saya demam, pusing, dan batuk sejak kemarin\"."
            )
            state["chat_messages"].append({"role": "bot", "kind": "text", "text": msg})
            return {"state": state}

        # Gejala terdeteksi: langsung simpan ke evidence tanpa form konfirmasi berulang!
        evidence = {}
        for sid in pos_ids:
            evidence[sid] = True
        for sid in neg_ids:
            evidence[sid] = False

        ctx_init = _extract_context(text)
        severity = extracted.severity or ctx_init.get("severity", "")
        age = ctx_init.get("age", "")
        travel = ctx_init.get("travel", "")

        notes = list(result.notes)
        if result.duration:
            notes.append(f"Durasi yang disebutkan: {result.duration}.")
        if severity:
            notes.append(f"Tingkat keparahan: {severity}.")
        if age:
            notes.append(f"Usia: {age}.")
        if travel:
            notes.append(f"Riwayat bepergian: {travel}.")

        state["keluhan"] = text
        state["detected"] = result.status
        state["notes"] = notes
        state["duration"] = result.duration
        state["severity"] = severity
        state["age"] = age
        state["travel"] = travel
        state["context_asked"] = []
        state["context_q"] = None
        state["evidence"] = evidence
        state["asked"] = []

        # Cek tanda bahaya dari kombinasi gejala
        ev_flags = check_evidence(state["evidence"])
        if ev_flags:
            state["stage"] = "darurat"
            state["chat_messages"].append({
                "role": "bot",
                "kind": "emergency",
                "text": "Berdasarkan gejala yang kamu sebutkan, ada tanda bahaya yang perlu segera ditangani.",
                "emergency": {
                    "tanda": [RED_FLAGS[f][0] for f in ev_flags],
                    "jiwa": "self_harm" in ev_flags,
                    "medis": any(f != "self_harm" for f in ev_flags),
                    "sumber": [{"name": n, "url": u} for n, u in SOURCES],
                },
            })
            return {"state": state, "emergency": True}

        # Buat ringkasan pengakuan gejala yang natural
        ack_parts = []
        if pos_ids:
            labels = ", ".join(label_of(k) for k in pos_ids)
            ack_parts.append(f"Baik, saya mencatat gejala yang kamu alami: {labels}.")
        if neg_ids:
            labels = ", ".join(label_of(k) for k in neg_ids)
            ack_parts.append(f"Gejala yang tidak kamu alami: {labels}.")
        if result.duration:
            ack_parts.append(f"Durasi keluhan: {result.duration}.")

        if ack_parts:
            state["chat_messages"].append({
                "role": "bot",
                "kind": "text",
                "text": " ".join(ack_parts),
            })

        state["stage"] = "bahaya"
        state["chat_messages"].append({
            "role": "bot",
            "kind": "safety_check",
            "kicker": "PEMERIKSAAN KESELAMATAN",
            "text": (
                "Sebelum lanjut ke pertanyaan gejala, pastikan terlebih dahulu apakah saat ini "
                "kamu mengalami salah satu tanda bahaya berikut:"
            ),
            "red_flags": [{"key": k, "label": v[0]} for k, v in RED_FLAGS.items()],
        })
        return {"state": state}

    # 2b) Tahap pemeriksaan tanda bahaya (bahaya)
    if state["stage"] == "bahaya":
        if quick_answer in RED_FLAGS:
            state["stage"] = "darurat"
            state["chat_messages"].append({
                "role": "bot",
                "kind": "emergency",
                "text": "Kamu melaporkan tanda bahaya yang memerlukan penanganan medis segera.",
                "emergency": {
                    "tanda": [RED_FLAGS[quick_answer][0]],
                    "jiwa": quick_answer == "self_harm",
                    "medis": quick_answer != "self_harm",
                    "sumber": [{"name": n, "url": u} for n, u in SOURCES],
                },
            })
            return {"state": state, "emergency": True}

        if quick_answer == "tidak_ada" or _NO_PATTERNS.match(text.strip()) or norm in {"aman", "tidak ada satu pun"}:
            unc_ids = [sid for sid, st in state.get("detected", {}).items() if st == "uncertain"]
            if not any(v is True for v in state["evidence"].values()) and unc_ids:
                first_unc = unc_ids[0]
                state["question"] = first_unc
                state["stage"] = "tanya"
                state["chat_messages"].append({
                    "role": "bot",
                    "kind": "question",
                    "kicker": "KLARIFIKASI GEJALA",
                    "text": f"Saya perlu memastikan satu hal terlebih dahulu: {followup_questions[first_unc]}",
                    "qid": first_unc,
                    "nomor": 1,
                    "maksimum": MAX_QUESTIONS,
                })
                return {"state": state}

            _advance_chat(state)
            return {"state": state}

        state["chat_messages"].append({
            "role": "bot",
            "kind": "safety_check",
            "kicker": "PEMERIKSAAN KESELAMATAN",
            "text": (
                "Untuk keselamatanmu, mohon konfirmasi apakah ada tanda bahaya di bawah ini. "
                "Jika tidak ada, pilih \"Tidak ada satu pun\" atau ketik \"tidak ada\"."
            ),
            "red_flags": [{"key": k, "label": v[0]} for k, v in RED_FLAGS.items()],
        })
        return {"state": state}

    # 3) Tahap pertanyaan lanjutan (tanya)
    if state["stage"] == "tanya":
        ctx_q = state.get("context_q")
        if ctx_q:
            state[ctx_q] = text
            label_ctx = {
                "duration": "Durasi",
                "severity": "Tingkat keparahan",
                "age": "Usia",
                "travel": "Riwayat bepergian",
            }[ctx_q]
            if text.lower() not in {"tidak", "tidak ada", "tidak tahu", "skip", "-"}:
                state.setdefault("notes", []).append(f"{label_ctx}: {text}.")
            state["context_q"] = None
            _advance_chat(state)
            return {"state": state}

        qid = state.get("question")
        if not quick_answer and qid and _AMBIGUOUS_PAST.match(text.strip()):
            state["chat_messages"].append({
                "role": "bot",
                "kind": "question",
                "kicker": f"KLARIFIKASI · PERTANYAAN {len(state['asked']) + 1}",
                "text": (
                    "Maksudmu keluhan itu sedang kamu alami sekarang, atau hanya pernah terjadi di waktu lalu? "
                    f"Jawab \"Ya\" jika masih dialami sekarang, atau \"Tidak\" jika saat ini tidak: {followup_questions[qid]}"
                ),
                "qid": qid,
                "nomor": len(state["asked"]) + 1,
                "maksimum": MAX_QUESTIONS,
            })
            return {"state": state}

        if norm in _THANKS:
            qid = state.get("question")
            state["chat_messages"].append({
                "role": "bot",
                "kind": "question",
                "kicker": f"PERTANYAAN LANJUTAN {len(state['asked']) + 1} DARI MAKS. {MAX_QUESTIONS}",
                "text": f"Sama-sama! Boleh bantu jawab pertanyaan ini dulu ya: {followup_questions[qid]}",
                "qid": qid,
                "nomor": len(state["asked"]) + 1,
                "maksimum": MAX_QUESTIONS,
            })
            return {"state": state}

        parsed_key, rest = (None, "") if quick_answer else _parse_yes_no_unsure(text)
        answer_key = quick_answer or parsed_key
        qid = state.get("question")

        # "tidak demam" harus dibaca sebagai satu kalimat utuh
        if rest and not re.match(r"\s*(?:[,.;:]|(?:tapi|tetapi|cuma|saya)\b)",
                                 text.strip()[_prefix_end(text):]):
            if any(st in (POSITIVE, NEGATIVE) for st in analyze(text).status.values()):
                answer_key = None

        if answer_key is not None and qid:
            ans_map = {"ya": True, "tidak": False, "tidak_yakin": None}
            state["evidence"][qid] = ans_map[answer_key]
            state["asked"].append(qid)

            if rest:
                extra = analyze(rest)
                for sid, st in extra.status.items():
                    if sid == qid:
                        continue
                    if st == POSITIVE:
                        state["evidence"][sid] = True
                    elif st == NEGATIVE:
                        state["evidence"][sid] = False

            ev_flags = check_evidence(state["evidence"])
            if ev_flags:
                state["stage"] = "darurat"
                state["chat_messages"].append({
                    "role": "bot",
                    "kind": "emergency",
                    "text": "Berdasarkan jawabanmu, ditemukan tanda bahaya yang perlu penanganan medis segera.",
                    "emergency": {
                        "tanda": [RED_FLAGS[f][0] for f in ev_flags],
                        "jiwa": "self_harm" in ev_flags,
                        "medis": any(f != "self_harm" for f in ev_flags),
                        "sumber": [{"name": n, "url": u} for n, u in SOURCES],
                    },
                })
                return {"state": state, "emergency": True}

            _advance_chat(state)
            return {"state": state}

        # Jika pengguna mengetik gejala tambahan alih-alih menjawab ya/tidak
        extra = analyze(text)
        extra_pos = [sid for sid, st in extra.status.items() if st == POSITIVE]
        extra_neg = [sid for sid, st in extra.status.items() if st == NEGATIVE]
        if extra_pos or extra_neg:
            for sid in extra_pos:
                state["evidence"][sid] = True
                if sid == qid and qid not in state["asked"]:
                    state["asked"].append(qid)
            for sid in extra_neg:
                state["evidence"][sid] = False
                if sid == qid and qid not in state["asked"]:
                    state["asked"].append(qid)

            ev_flags = check_evidence(state["evidence"])
            if ev_flags:
                state["stage"] = "darurat"
                state["chat_messages"].append({
                    "role": "bot",
                    "kind": "emergency",
                    "text": "Berdasarkan gejala tambahan tersebut, ditemukan tanda bahaya yang perlu segera ditangani.",
                    "emergency": {
                        "tanda": [RED_FLAGS[f][0] for f in ev_flags],
                        "jiwa": "self_harm" in ev_flags,
                        "medis": any(f != "self_harm" for f in ev_flags),
                        "sumber": [{"name": n, "url": u} for n, u in SOURCES],
                    },
                })
                return {"state": state, "emergency": True}

            added_labels = ", ".join(label_of(k) for k in (extra_pos + extra_neg))
            state["chat_messages"].append({
                "role": "bot",
                "kind": "text",
                "text": f"Baik, informasi tambahan ({added_labels}) sudah saya catat.",
            })
            _advance_chat(state)
            return {"state": state}

        # Jika pertanyaan di luar kesehatan saat sesi tanya berlangsung
        if not _is_health_related(text):
            state["chat_messages"].append({
                "role": "bot",
                "kind": "question",
                "kicker": f"PERTANYAAN LANJUTAN {len(state['asked']) + 1} DARI MAKS. {MAX_QUESTIONS}",
                "text": (
                    "Maaf, CekSehat hanya memiliki pengetahuan tentang skrining kesehatan. "
                    f"Untuk melanjutkan skriningmu, apakah kamu mengalami hal ini: {followup_questions[qid]}"
                ),
                "qid": qid,
                "nomor": len(state["asked"]) + 1,
                "maksimum": MAX_QUESTIONS,
            })
            return {"state": state}

        # Jawaban kurang jelas
        state["chat_messages"].append({
            "role": "bot",
            "kind": "question",
            "kicker": f"PERTANYAAN LANJUTAN {len(state['asked']) + 1} DARI MAKS. {MAX_QUESTIONS}",
            "text": (
                "Maaf, saya belum yakin dengan jawabanmu. Kamu bisa menjawab dengan "
                "\"Ya\", \"Tidak\", atau \"Tidak yakin\" untuk pertanyaan ini: "
                f"{followup_questions[qid]}"
            ),
            "qid": qid,
            "nomor": len(state["asked"]) + 1,
            "maksimum": MAX_QUESTIONS,
        })
        return {"state": state}

    return {"state": state}
