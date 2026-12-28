# Audit dataset

| Pemeriksaan | Hasil |
|---|---|
| Training.csv | 4920 baris, 132 fitur, 41 label |
| Testing.csv | 42 baris |
| Missing values (di luar kolom kosong) | 0 |
| Duplikat, seluruh data | 4616 |
| Baris 20 penyakit | 2400 |
| Pola unik 20 penyakit (kolom asli) | 155 |
| Pola unik setelah penggabungan fitur | 130 (duplikat dibuang: 2270) |
| Pola identik dengan label berbeda | 0 |
| Kolom konstan pada 20 penyakit | 46 |
| Fitur yang dipakai model | 76 |
| Baris Testing.csv (20 penyakit) identik dengan training | 20 dari 21 |

`Testing.csv` tidak dipakai sebagai bukti generalisasi karena hampir seluruhnya ada di training.

## Distribusi per penyakit (ketidakseimbangan)

| Penyakit | Baris mentah | Pola unik | Gejala per pola (min-maks) |
|---|---:|---:|---|
| Asma | 120 | 6 | 4-6 |
| Selesma (batuk pilek biasa) | 120 | 7 | 15-16 |
| Pneumonia (radang paru) | 120 | 6 | 9-10 |
| Tuberkulosis (TBC) | 120 | 7 | 13-14 |
| GERD (refluks asam lambung) | 120 | 7 | 5-6 |
| Gastroenteritis | 120 | 5 | 3-4 |
| Tukak lambung / usus dua belas jari | 120 | 6 | 4-5 |
| Demam dengue / demam berdarah | 120 | 8 | 12-13 |
| Malaria | 120 | 8 | 7-8 |
| Demam tifoid (tipes) | 120 | 6 | 8-9 |
| Cacar air | 120 | 6 | 7-8 |
| Hepatitis A | 120 | 9 | 10-11 |
| Jerawat (acne) | 120 | 5 | 3-4 |
| Psoriasis | 120 | 7 | 5-6 |
| Impetigo | 120 | 6 | 4-5 |
| Infeksi jamur kulit | 120 | 5 | 3-4 |
| Diabetes | 120 | 6 | 7-8 |
| Hipertensi | 120 | 6 | 4-5 |
| Hipotiroidisme | 120 | 6 | 11-12 |
| Migrain | 120 | 8 | 7-8 |

Jumlah baris mentah seimbang karena pengulangan; pola unik tidak sepenuhnya seimbang. Model memakai prior seragam dan evaluasi memakai macro-F1.

## Gejala lazim per penyakit menurut dataset (>= 50% pola)

Ini isi data apa adanya, **bukan** pedoman medis.

- **Asma**: Demam, Lemas / tidak enak badan, Batuk, Berdahak, Dahak bening/putih kental, Sesak napas
- **Selesma (batuk pilek biasa)**: Demam, Menggigil, Lemas / tidak enak badan, Sakit kepala, Batuk, Berdahak, Nyeri dada, Pilek / hidung meler, Hidung tersumbat / dada penuh lendir, Sering bersin, Tenggorokan sakit / gatal, Rasa tertekan di sekitar hidung/pipi/dahi, Mata merah, Penciuman berkurang, Kelenjar getah bening bengkak, Nyeri otot
- **Pneumonia (radang paru)**: Demam, Menggigil, Berkeringat berlebihan, Lemas / tidak enak badan, Batuk, Berdahak, Dahak berwarna karat/kecokelatan, Sesak napas, Nyeri dada, Jantung berdebar cepat
- **Tuberkulosis (TBC)**: Demam, Menggigil, Berkeringat berlebihan, Lemas / tidak enak badan, Batuk, Berdahak, Dahak berdarah, Sesak napas, Nyeri dada, Kelenjar getah bening bengkak, Muntah, Nafsu makan turun, Berat badan turun, Mata menguning
- **GERD (refluks asam lambung)**: Batuk, Nyeri dada, Muntah, Nyeri perut, Asam lambung naik / perih lambung, Sariawan di lidah
- **Gastroenteritis**: Muntah, Diare, Tanda dehidrasi, Mata cekung
- **Tukak lambung / usus dua belas jari**: Muntah, Nyeri perut, Gangguan pencernaan / begah, Sering buang angin, Nafsu makan turun
- **Demam dengue / demam berdarah**: Demam, Menggigil, Lemas / tidak enak badan, Sakit kepala, Mual, Muntah, Nafsu makan turun, Nyeri di belakang mata, Nyeri otot, Nyeri sendi, Nyeri punggung, Ruam kulit, Bintik merah di tubuh
- **Malaria**: Demam, Menggigil, Berkeringat berlebihan, Sakit kepala, Mual, Muntah, Diare, Nyeri otot
- **Demam tifoid (tipes)**: Demam, Menggigil, Lemas / tidak enak badan, Sakit kepala, Mual, Muntah, Diare, Sembelit, Nyeri perut
- **Cacar air**: Demam, Lemas / tidak enak badan, Sakit kepala, Kelenjar getah bening bengkak, Nafsu makan turun, Gatal pada kulit, Ruam kulit, Bintik merah di tubuh
- **Hepatitis A**: Demam, Mual, Muntah, Diare, Nyeri perut, Nafsu makan turun, Nyeri otot, Nyeri sendi, Mata menguning, Kulit menguning, Urine berwarna gelap
- **Jerawat (acne)**: Ruam kulit, Jerawat bernanah, Komedo, Bekas luka pada kulit
- **Psoriasis**: Nyeri sendi, Ruam kulit, Kulit mengelupas, Sisik keperakan, Lekukan kecil pada kuku, Kuku/sekitar kuku meradang
- **Impetigo**: Demam, Ruam kulit, Lepuh, Keropeng/cairan kekuningan, Luka merah di sekitar hidung
- **Infeksi jamur kulit**: Gatal pada kulit, Ruam kulit, Benjolan kecil pada kulit, Bercak kulit berubah warna
- **Diabetes**: Lemas / tidak enak badan, Sering sangat lapar, Sering buang air kecil, Berat badan turun, Kegemukan (obesitas), Gula darah tidak stabil, Gelisah, Pandangan kabur / terganggu
- **Hipertensi**: Sakit kepala, Pusing berputar / melayang, Sulit menjaga keseimbangan, Sulit berkonsentrasi, Nyeri dada
- **Hipotiroidisme**: Lemas / tidak enak badan, Pusing berputar / melayang, Berat badan naik, Tangan/kaki dingin, Tangan/kaki bengkak, Wajah/mata sembap, Benjolan di leher depan (tiroid), Kuku rapuh, Haid tidak teratur, Suasana hati murung, Mudah marah, Suasana hati berubah-ubah
- **Migrain**: Sakit kepala, Leher kaku, Asam lambung naik / perih lambung, Gangguan pencernaan / begah, Sering sangat lapar, Pandangan kabur / terganggu, Suasana hati murung, Mudah marah

## Transformasi fitur

| Fitur | Kolom asli (digabung OR) |
|---|---|
| fever | high_fever, mild_fever |
| fatigue | fatigue, lethargy, malaise |
| phlegm | phlegm, mucoid_sputum, rusty_sputum |
| abdominal_pain | abdominal_pain, stomach_pain, belly_pain |
| excessive_hunger | excessive_hunger, increased_appetite |
| blurred_vision | blurred_and_distorted_vision, visual_disturbances |

Kolom tidak konstan yang sengaja dikeluarkan:

- `internal_itching`: Maknanya tidak jelas untuk pengguna awam.
- `toxic_look_(typhos)`: Penilaian klinis oleh tenaga medis, bukan laporan mandiri.
- `family_history`: Dataset tidak menjelaskan riwayat keluarga untuk penyakit apa.
