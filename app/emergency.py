"""Pemeriksaan tanda bahaya. Dijalankan SEBELUM skrining/prediksi.

Sumber: MedlinePlus "Recognizing medical emergencies", NHS "Symptoms of a stroke",
WHO "Dengue and severe dengue" (lihat SOURCES). Aturan sengaja dibuat hati-hati:
lebih baik menyuruh periksa daripada melewatkan kondisi gawat.
"""
import re

from .nlp import CONTRAST, _before, _negated_after, _negated_before, analyze, tokenize

SOURCES = (
    ("MedlinePlus: Recognizing medical emergencies", "https://medlineplus.gov/ency/article/001927.htm"),
    ("NHS: Symptoms of a stroke", "https://www.nhs.uk/conditions/stroke/symptoms/"),
    ("WHO: Dengue and severe dengue", "https://www.who.int/news-room/fact-sheets/detail/dengue-and-severe-dengue"),
)

SEVERE = r"(berat|hebat|parah|sekali(?!\s+(?:seminggu|sehari|sebulan|setahun|saja|aja|doang)\b)|banget|tidak tertahan(?:kan)?|luar biasa|amat sangat|sangat)"
GAP = r"(?:\w+ ){0,3}?"

# key: (teks pada daftar periksa, [pola regex pada teks yang sudah dinormalisasi])
RED_FLAGS = {
    "chest": ("Nyeri atau rasa tertekan di dada yang berat, menjalar, atau lebih dari beberapa menit", [
        rf"(?:nyeri|sakit) (?:dada|dda) {GAP}(?:{SEVERE}|menjalar|ditekan|ditindih|diremas)",
        rf"(?:nyeri|sakit) {GAP}{SEVERE} (?:di )?(?:dada|dda)",
        rf"(?:dada|dda) {GAP}(?:sakit|nyeri|sesek|sesak) {GAP}(?:{SEVERE}|menjalar)",
        r"(?:dada|dda) {GAP}(?:ditindih|diremas|ditekan|tertindih)",
        r"{SEVERE} (?:nyeri|sakit) (?:di )?(?:dada|dda)", r"serangan jantung",
    ]),
    "breathing": ("Sesak napas berat, sulit berbicara karena sesak, atau bibir kebiruan", [
        rf"sesak {GAP}{SEVERE}", rf"{SEVERE} sesak", r"tidak (?:bisa|dapat) (?:ber)?napas",
        rf"(?:sulit|susah) {GAP}(?:ber)?napas {GAP}{SEVERE}", rf"{SEVERE} (?:sulit|susah) (?:ber)?napas",
        r"(?:sulit|susah) (?:untuk )?(?:ber)?napas", rf"napas {GAP}(?:pendek|berat|sesak) {GAP}{SEVERE}", r"bibir (?:saya )?(?:ke)?(?:biru|biruan)", r"tercekik", r"tersedak",
    ]),
    "consciousness": ("Pingsan, penurunan kesadaran, linglung mendadak, atau kejang", [
        r"pingsan", r"tidak sadar(?:kan diri)?", r"(?:penurunan|hilang) kesadaran", r"kejang(?! otot)", r"linglung",
        r"(?:sulit|susah|tidak bisa) dibangunkan",
    ]),
    "stroke": ("Wajah mencong, lemah/mati rasa di satu sisi tubuh, atau bicara pelo mendadak", [
        rf"(?:lemah|lemas|lumpuh|mati rasa|kebas|kesemutan) {GAP}(?:sebelah|satu sisi|separuh)",
        rf"(?:sebelah|satu sisi|separuh) {GAP}(?:lemah|lemas|lumpuh|mati rasa|kebas|tidak bisa digerakkan)",
        rf"(?:tangan|kaki|lengan|tubuh|badan) (?:kiri|kanan) {GAP}(?:lemah|lemas|lumpuh|mati rasa|kebas|tidak bisa digerakkan)",
        rf"(?:lemah|lemas|lumpuh|mati rasa|kebas) {GAP}(?:tangan|kaki|lengan) (?:kiri|kanan)",
        rf"(?:wajah|muka|mulut|bibir) {GAP}(?:mencong|miring|perot|turun sebelah)",
        rf"(?:bicara|bicaranya|ngomong|ngomongnya) {GAP}(?:pelo|cadel|tidak jelas)",
        r"pelo", r"stroke", r"tidak (?:bisa|dapat) (?:bicara|berbicara)",
    ]),
    "bleeding": ("Muntah darah, batuk darah, BAB hitam/berdarah, gusi/hidung berdarah, atau perdarahan tidak berhenti", [
        r"muntah (?:ber)?d?a?rah", r"(?:batuk|btuk) (?:ber)?d?a?rah",
        rf"darah {GAP}(?:saat|waktu|ketika) {GAP}(?:batuk|muntah)", r"dahak {GAP}(?:ber)?darah",
        r"(?:bab|buang air besar|berak|tinja|feses|kotoran) {GAP}(?:ber)?(?:darah|hitam)",
        r"(?:gusi|hidung) {GAP}(?:ber)?darah", r"mimisan",
        rf"(?:perdarahan|pendarahan|pendarahn|darah) {GAP}(?:{SEVERE}|banyak|terus|deras|tidak (?:mau )?berhenti)",
    ]),
    "abdomen": ("Nyeri perut yang sangat hebat", [
        rf"(?:nyeri|sakit) (?:di )?perut {GAP}{SEVERE}", rf"perut {GAP}(?:sakit|nyeri) {GAP}{SEVERE}",
        rf"{SEVERE} (?:nyeri|sakit) perut",
    ]),
    "vomiting": ("Muntah terus-menerus atau tidak bisa minum sama sekali", [
        rf"muntah {GAP}(?:terus|tidak berhenti|berkali kali)", r"terus (?:menerus )?muntah", r"tidak bisa minum",
    ]),
    "allergy": ("Bengkak mendadak pada wajah, lidah, atau tenggorokan", [
        r"(?:wajah|muka|lidah|bibir|tenggorokan) {GAP}(?:bengkak|membengkak)",
    ]),
    "neuro": ("Sakit kepala mendadak yang sangat hebat, penglihatan hilang mendadak, atau demam dengan leher kaku", [
        rf"sakit kepala {GAP}(?:{SEVERE}|tiba tiba|mendadak)", rf"kepala {GAP}sakit {GAP}(?:{SEVERE}|tiba tiba|mendadak)",
        r"(?:tiba tiba|mendadak) {GAP}(?:buta|tidak (?:bisa )?melihat)", r"penglihatan {GAP}hilang",
    ]),
    "injury": ("Cedera kepala/tulang belakang, luka dalam, luka bakar luas, atau keracunan", [
        r"(?:kepala|tulang belakang) {GAP}(?:terbentur|cedera|kecelakaan)", r"kecelakaan", r"keracunan",
        r"over\s*dosis", r"kelebihan dosis",
        r"luka (?:bakar|tusuk|dalam)", r"(?:minum|menelan) {GAP}(?:racun|pestisida)",
    ]),
    "self_harm": ("Pikiran untuk menyakiti diri sendiri atau mengakhiri hidup", [
        r"bunuh\s*di?ri", r"bundir", r"gantung diri",
        r"(?:capek|lelah|bosan) (?:untuk )?(?:hidup|idup)",
        r"tidak kuat (?:untuk )?(?:hidup|idup)",
        r"(?:ingin|mau|pengen) {GAP}mati",
        r"(?:mengakhiri|akhiri) (?:hidup|idup|semua(?:nya)?)",
        r"(?:menyakiti|nyakiti|nyakitin|melukai) diri",
        r"tidak (?:ingin|mau) hidup",
    ]),
}
RED_FLAGS = {k: (label, [p.replace("{SEVERE}", SEVERE).replace("{GAP}", GAP) for p in patterns])
             for k, (label, patterns) in RED_FLAGS.items()}


def check_text(text):
    """Kunci tanda bahaya yang terdeteksi dan tidak disangkal."""
    tokens = tokenize(text)
    found = []
    clauses = {}
    for index, tok in enumerate(tokens):
        clauses.setdefault(tok.clause, []).append((index, "" if tok.text == "," else tok.text))
    for items in clauses.values():
        words = [(i, w) for i, w in items if w]
        sentence = " ".join(w for _, w in words)
        offsets, position = [], 0
        for index, word in words:
            offsets.append((position, position + len(word), index))
            position += len(word) + 1
        for key, (_, patterns) in RED_FLAGS.items():
            if key in found:
                continue
            for pattern in patterns:
                for match in re.finditer(rf"\b(?:{pattern})\b", sentence):
                    covered = [i for a, b, i in offsets if a < match.end() and b > match.start()]
                    hit = match.group(0)
                    # "sesak tapi tidak berat" / "nyeri dada tidak terlalu parah"
                    if re.search(rf"\b(?:tidak|bukan|belum) (?:terlalu |begitu )?{SEVERE}\b", hit) \
                            and "tidak tertahan" not in hit:
                        continue
                    if CONTRAST & set(hit.split()):
                        continue
                    before = _before(tokens, covered[0])
                    # pertahankan cakupan penyangkalan pada daftar "tidak X atau Y"
                    for cut, word in enumerate(before):
                        if word in CONTRAST:
                            before = before[:cut]
                            break
                    negated = _negated_before([w for w in before if w not in {",", "atau", "dan"}][:3]) \
                        or _negated_after(tokens, covered[-1])
                    # "tidak bisa ..." adalah bagian pola, bukan penyangkalan
                    if not negated and key not in found:
                        found.append(key)
    # kombinasi: demam + leher kaku
    if "neuro" not in found:
        status = analyze(text).status
        if status.get("fever") == "positive" and status.get("stiff_neck") == "positive":
            found.append("neuro")
    return found


def check_evidence(evidence):
    """Tanda bahaya dari jawaban terstruktur {id_gejala: True/False/None}."""
    found = []
    if evidence.get("blood_in_sputum") is True:
        found.append("bleeding")
    if evidence.get("fever") is True and evidence.get("stiff_neck") is True:
        found.append("neuro")
    # Kombinasi nyeri dada dan sesak napas perlu penilaian medis segera.
    if evidence.get("chest_pain") is True and evidence.get("breathlessness") is True:
        found.append("chest")
    return found
