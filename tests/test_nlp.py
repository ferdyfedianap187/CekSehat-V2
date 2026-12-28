import pytest

from app.nlp import analyze
from app.symptom_mapping import detect_symptoms

P, N, U = "positive", "negative", "uncertain"

CASES = [
    # contoh wajib
    ("Saya demam.", {"fever": P}),
    ("Badan terasa panas.", {"fever": P}),
    ("Badan saya terasa panas.", {"fever": P}),
    ("Kepala saya pusing.", {"headache": U, "dizziness": U}),
    ("Saya tidak batuk.", {"cough": N}),
    ("Saya tidak mengalami batuk.", {"cough": N}),
    ("Saya mengalami batuk dan demam.", {"cough": P, "fever": P}),
    ("Tenggorokan terasa sakit.", {"throat_irritation": P}),
    ("Saya merasa mual tetapi tidak muntah.", {"nausea": P, "vomiting": N}),
    ("Kepala terasa berat dan berdenyut.", {"headache": P}),
    ("Saya demam, batuk, dan mual.", {"fever": P, "cough": P, "nausea": P}),
    # slang, typo, pengulangan huruf, reduplikasi
    ("aku gak batuk tp demam bgt", {"cough": N, "fever": P}),
    ("sy batukk dan demaaam", {"cough": P, "fever": P}),
    ("saya bantuk terus", {"cough": P}),
    ("tengorokan saya gatel", {"throat_irritation": P}),
    ("muncul bintik-bintik merah di badan", {"red_spots": P}),
    ("kepalaku sakit sekali", {"headache": P}),
    # negasi pada daftar dan pemutusnya
    ("tidak demam, batuk, atau pilek", {"fever": N, "cough": N, "runny_nose": N}),
    ("saya tidak batuk, saya demam", {"cough": N, "fever": P}),
    ("tanpa mual dan muntah", {"nausea": N, "vomiting": N}),
    ("batuk tidak ada", {"cough": N}),
    ("batuknya sudah hilang", {"cough": N}),
    ("demam tidak turun turun", {"fever": P}),
    ("bukan batuk, hanya pilek", {"cough": N, "runny_nose": P}),
    ("tidak hanya batuk tapi juga demam", {"cough": P, "fever": P}),
    # "tidak" sebagai bagian gejala
    ("saya tidak nafsu makan", {"loss_of_appetite": P}),
    ("badan tidak enak", {"fatigue": P}),
    ("tidak bisa bab sudah tiga hari", {"constipation": P}),
    # ketidakpastian, konteks
    ("mungkin saya demam", {"fever": U}),
    ("saya tidak yakin apakah demam", {"fever": U}),
    ("apakah saya demam?", {"fever": U}),
    ("dulu saya pernah batuk", {"cough": U}),
    ("ibu saya batuk", {"cough": U}),
    # frasa vs kata
    ("saya sering buang air kecil dan cepat lapar", {"polyuria": P, "excessive_hunger": P}),
    ("mata saya kuning dan urine berwarna gelap seperti teh", {"yellow_eyes": P, "dark_urine": P}),
    ("pusing berputar", {"dizziness": P}),
    ("suhu badan saya 39 derajat", {"fever": P}),
    ("saya belum muntah", {"vomiting": N}),
    ("tidak ada keluhan batuk maupun sesak", {"cough": N, "breathlessness": N}),
    ("demamnya udah turun", {"fever": U}),
    # bukan gejala
    ("saya takut kena demam berdarah", {}),
    ("saya panas dalam", {}),
    ("cuaca hari ini panas", {}),
    ("halo apa kabar", {}),
    ("", {}),
]


@pytest.mark.parametrize("text,expected", CASES)
def test_analyze(text, expected):
    assert analyze(text).status == expected


def test_legacy_interface_returns_only_positive():
    assert detect_symptoms("saya demam tapi tidak batuk") == ["fever"]


def test_duration_extracted():
    assert analyze("demam sudah 3 hari").duration == "3 hari"
