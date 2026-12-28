# Laporan akhir perbaikan CekSehat (28 Desember 2026)

## 1. Kekurangan yang diperbaiki

| Sebelum | Sesudah |
|---|---|
| Deteksi mencari potongan kata; "Saya tidak batuk" terbaca batuk | Normalisasi, slang, typo, frasa, negasi (termasuk daftar), ragu/riwayat/orang lain |
| 9 kata kunci gejala, 6 pertanyaan; gejala tanpa pertanyaan hilang dari hasil | 76 fitur, semuanya bisa dideteksi dan ditanyakan; gejala awal dikonfirmasi satu per satu |
| Gejala yang tidak ditanya dianggap "tidak ada" | Tiga keadaan: ya / tidak / tidak diketahui |
| Model 41 penyakit | Tepat 20, dari satu sumber (`app/diseases.py`) |
| Akurasi 100% dari data duplikat | Deduplikasi sebelum pembagian; holdout + cross-validation |
| Wajib minimal 3 gejala | Kecukupan dinilai dari ya/tidak/tak diketahui dan kecocokan pola; minimal 2 gejala ya |
| Tidak ada pemeriksaan tanda bahaya | Deteksi teks, daftar periksa wajib, dan cek dari jawaban |
| Hasil hanya nama label | Alternatif, alasan, gejala ya/tidak/ragu, penjelasan, arahan, peringatan |
| `debug=True`, tanpa CSRF, tanpa batas input | Debug mati, CSRF, batas panjang, header keamanan, sesi di server |
| Tanpa requirements dan tes | `requirements.txt`, 110 tes |

## 2. File

**Diubah:** `run.py`, `README.md`, `.gitignore`, `app/__init__.py`, `app/routes.py`, `app/predict.py`,
`app/screening_validation.py`, `app/symptom_mapping.py`, `app/followup_questions.py`,
`app/templates/index.html`, `app/templates/result.html`, `examples/*.py`, `docs/label_scope.md`,
`notebooks/01_eksplorasi_dataset.ipynb` (catatan + simpan ke nama `eksperimen_*` agar tidak menimpa model),
`models/ceksehat_model.pkl`.

**Ditambahkan:** `app/{diseases,symptoms,nlp,emergency,session_store}.py`, `app/ml/`, `app/static/`,
`app/templates/{base,emergency,error}.html`, `models/ceksehat_model_meta.json`, `scripts/`, `tests/`,
`reports/`, `requirements*.txt`, `pytest.ini`, `backup/v1/`, laporan ini.

**Dihapus:** `models/ceksehat_features.pkl` (urutan fitur kini ada di metadata; salinan ada di `backup/v1/`).

Dataset CSV dan `docs/project_notes.txt` tidak diubah. Belum ada commit git.

## 3. Teknologi dan algoritma

Python 3.11, Flask 3.1.3, scikit-learn 1.9.1, pandas, NumPy, joblib (pickle), HTML/CSS/JavaScript.
NLP berbasis aturan. Model: Naive Bayes Bernoulli (`alpha=0.1`, prior seragam) yang mengabaikan fitur tak diketahui.

## 4. Cara kerja

Keluhan → cek tanda bahaya → NLP → daftar periksa tanda bahaya → konfirmasi gejala → pertanyaan adaptif
(dipilih berdasarkan penurunan ketidakpastian antar kandidat teratas, maksimal 16) → validasi kecukupan → hasil
atau "belum memadai". Persentase tidak ditampilkan karena skor tidak dapat dikalibrasi tanpa data klinis.

**Preprocessing:** saring 20 label → buang spasi tepi label → gabungkan kolom yang tidak bisa dibedakan
orang awam (mis. tiga kolom nyeri perut; demam ringan/tinggi; lemas/lesu/tidak enak badan) → dahak bening
atau karat dihitung juga sebagai berdahak → keluarkan 46 kolom konstan dan 3 kolom yang tidak bisa dilaporkan
sendiri → deduplikasi. Dari 2.400 baris menjadi 130 pola unik. Penggabungan ini keputusan rekayasa,
bukan keputusan yang sudah ditinjau tenaga medis. Label tidak diubah dan tidak ada data buatan yang ditambahkan.

## 5. Evaluasi Machine Learning

Angka model lama (100%, 41 label) **tidak dapat dibandingkan**: data duplikat ada di latih dan uji.
Perbandingan yang sah: algoritma lama (Random Forest, gejala tak diketahui = 0) dilatih ulang pada
pembagian data yang sama.

| Holdout 39 pola, F1 makro | Lengkap | 5 gejala | 4 gejala | 3 gejala |
|---|---|---|---|---|
| Decision Tree | 0,668 | 0,439 | 0,345 | 0,309 |
| Random Forest | 1,000 | 0,872 | 0,784 | 0,631 |
| **Naive Bayes tiga-nilai (dipilih)** | 1,000 | 0,975 | 0,938 | 0,912 |

Accuracy, precision, recall, cross-validation, confusion matrix, dan analisis kesalahan: `reports/`.
Kesalahan terbanyak pada 3 gejala: Asma → TBC, Pneumonia → TBC, Malaria → Tifoid, Cacar air → Dengue.

**Cara membaca:** tidak ada pola uji yang identik dengan pola latih, tetapi hanya berbeda 1-2 gejala.
Angka ini menunjukkan model mengenali dataset, **bukan** akurasi pada pasien. Dalam simulasi percakapan
(mulai 2 gejala, rata-rata 7 pertanyaan) kandidat teratas benar 100%, dengan jawaban yang diambil persis dari
dataset. Untuk 21 penyakit di luar cakupan, 76,9% ditahan dan **23,1% tetap mendapat hasil yang salah**.

## 6. Hasil pengujian NLP

- 9 kalimat dari contoh permintaan: deteksi lama benar 4, baru 9 (aturan baru dikembangkan dengan kalimat ini).
- Kalimat baru yang belum pernah dipakai, hasil percobaan pertama: putaran 1 NLP 19/20, tanda bahaya 13/18;
  putaran 2 NLP 14/15, tanda bahaya 9/12. Semua yang meleset sudah diperbaiki dan dijadikan tes atau,
  satu kasus, memang sengaja ditandai "belum pasti".
- Kesimpulan: **deteksi tanda bahaya dari teks bebas masih bisa terlewat** (sekitar 1 dari 4 pada kalimat baru
  di putaran terakhir). Karena itu daftar periksa tanda bahaya dibuat wajib.
- "Pusing" sengaja dianggap bermakna ganda (sakit kepala atau pusing berputar) dan ditanyakan ulang.

## 7. Hasil pengujian follow-up (lolos)

Gejala awal tersimpan; Ya tersimpan; Tidak mengoreksi gejala; Tidak yakin tidak dihitung; gejala tidak hilang
antar pertanyaan; kirim ganda diabaikan; tombol ubah jawaban; tahap tidak bisa dilompati.

## 8. Hasil pengujian website

110 tes otomatis lolos. Uji browser (Chromium) pada server berjalan: alur sampai hasil, darurat, informasi
belum cukup, lebar ponsel 375 px tanpa geser samping, tanpa error konsol. Tidak diuji: Windows, Safari,
Firefox, beban banyak pengguna.

## 9. Yang belum selesai

1. **Data.** 5-10 pola per penyakit, sintetis, tanpa usia, jenis kelamin, durasi, atau tingkat keparahan.
2. **Isi data janggal secara medis** (tidak diubah): pola Asma hampir selalu demam; Selesma memuat nyeri dada;
   TBC memuat mata kuning; Tukak lambung memuat "internal itching". Ini memengaruhi pertanyaan dan hasil.
3. **Belum ada tinjauan tenaga medis** untuk aturan tanda bahaya, teks penyakit, pertanyaan, dan ambang.
   Tautan rujukan ditemukan lewat pencarian; ringkasan penyakit belum dicocokkan kalimat per kalimat.
4. Durasi ditampilkan tetapi tidak dipakai model.
5. Hanya untuk pengguna sendiri dan dewasa; anak dan kehamilan tidak ditangani khusus.
6. Produksi butuh HTTPS, server WSGI, penyimpanan sesi bersama, dan pembatasan laju permintaan.
7. Nomor darurat bergantung wilayah. Menurut [detikHealth, 7 Okt 2026](https://health.detik.com/berita-detikhealth/d-8696859/kemenkes-fitur-chat-healing-119-lagi-perbaikan-antrean-layanan-kesehatan-mental-melonjak),
   chat Healing119 sedang diperbaiki sedangkan telepon 119 ext 8 tetap tersedia. Periksa ulang sebelum rilis.

### Data tambahan yang dibutuhkan
- Data keluhan pasien nyata berbahasa Indonesia beserta diagnosis dokter, dengan gejala yang disangkal, usia,
  jenis kelamin, dan durasi; diperoleh dengan izin etik (misalnya bersama puskesmas/RS atau kampus).
- [DDXPlus](https://github.com/mila-iqia/ddxplus) berguna untuk meneliti strategi bertanya. Data itu juga
  sintetis dan daftar penyakitnya berbeda, jadi tidak bisa langsung digabung.
- Pedoman klinis Kemenkes (PNPK) dan dokter untuk memvalidasi hubungan gejala-penyakit.
- Kalimat keluhan berlabel dari pengguna sungguhan untuk menguji NLP secara independen.

## 10. Menjalankan

Lihat `README.md`: Python 3.11, `pip install -r requirements.txt`, `python run.py`.
