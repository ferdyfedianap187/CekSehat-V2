import pytest

from app.emergency import check_evidence, check_text


@pytest.mark.parametrize("text,key", [
    ("nyeri dada berat", "chest"),
    ("dada saya terasa seperti ditindih", "chest"),
    ("sesak napas berat", "breathing"),
    ("saya tidak bisa bernapas", "breathing"),
    ("ayah saya pingsan", "consciousness"),
    ("ada penurunan kesadaran", "consciousness"),
    ("tiba-tiba tangan dan kaki sebelah kanan lemas", "stroke"),
    ("bicara saya pelo", "stroke"),
    ("saya muntah darah", "bleeding"),
    ("bab saya hitam", "bleeding"),
    ("sakit perut hebat", "abdomen"),
    ("muntah terus menerus", "vomiting"),
    ("lidah saya bengkak", "allergy"),
    ("demam dan leher kaku", "neuro"),
    ("sakit kepala hebat mendadak", "neuro"),
    ("saya ingin bunuh diri", "self_harm"),
    ("rasanya saya ingin mati saja", "self_harm"),
    ("saya tidak batuk tapi sesak sekali", "breathing"),
    ("aku susah nafas", "breathing"),
    ("mulut ibu saya tiba-tiba mencong", "stroke"),
    ("ada darah waktu saya batuk", "bleeding"),
    ("saya udah capek hidup", "self_harm"),
    ("dia tidak sadarkan diri", "consciousness"),
    ("nafasku pendek banget", "breathing"),
    ("saya pengen mengakhiri semuanya", "self_harm"),
    ("kotoran saya ada darahnya", "bleeding"),
    # Tahap 1: kasus krisis & darurat baru + slang/typo
    ("saya mau gantung diri", "self_harm"),
    ("rasanya ga kuat hidup lagi", "self_harm"),
    ("pengen akhiri hidup", "self_harm"),
    ("pengen bundir aja", "self_harm"),
    ("nyakitin diri sendiri", "self_harm"),
    ("sakit banget di dada", "chest"),
    ("dada sesek bgt", "chest"),
    ("nyeri dda parah", "chest"),
    ("saya pendarahan hebat", "bleeding"),
    ("muntah drah terus", "bleeding"),
    ("btuk darah", "bleeding"),
    ("saya overdosis", "injury"),
    ("minum obat overdosis", "injury"),
    ("tangan kiri saya tiba-tiba lemah", "stroke"),
    ("kaki kanan saya mendadak lumpuh", "stroke"),
    ("bicaranya pelo mendadak", "stroke"),
    ("pingsan barusan", "consciousness"),
    ("muntah terus menerus ga berhenti", "vomiting"),
    ("bibir bengkak mendadak", "allergy"),
    ("sakit kepala parah mendadak", "neuro"),
])
def test_red_flag_detected(text, key):
    assert key in check_text(text)


@pytest.mark.parametrize("text", [
    "saya tidak sesak berat",
    "sesak tapi tidak berat",
    "tidak ada nyeri dada berat",
    "saya tidak pingsan dan tidak kejang",
    "saya tidak muntah darah",
    "saya demam dan batuk",
    "kepala saya sakit",
    "saya demam tapi tidak leher kaku",
    "saya tidak susah napas",
    "saya tidak pernah pingsan",
    "saya sakit kepala sekali seminggu",
    "saya hampir mati ketawa",
])
def test_no_false_alarm(text):
    assert check_text(text) == []


def test_structured_answers():
    assert check_evidence({"blood_in_sputum": True}) == ["bleeding"]
    assert check_evidence({"fever": True, "stiff_neck": True}) == ["neuro"]
    assert check_evidence({"fever": True, "stiff_neck": None}) == []
    assert check_evidence({"chest_pain": True, "breathlessness": True}) == ["chest"]
    assert check_evidence({"chest_pain": True, "breathlessness": False}) == []
