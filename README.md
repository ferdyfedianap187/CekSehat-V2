# CekSehat

Aplikasi Flask untuk skrining awal kesehatan berdasarkan gejala (Bahasa Indonesia, 20 penyakit, orang dewasa).
Hasil aplikasi merupakan informasi skrining, **bukan diagnosis medis**. Belum divalidasi secara klinis.

## Menjalankan aplikasi (Windows PowerShell)

Butuh Python 3.11. Dari folder proyek:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run.py
```

Buka http://127.0.0.1:5000. Di Linux/macOS: `python3.11 -m venv .venv && source .venv/bin/activate`.

| Variabel lingkungan (opsional) | Fungsi |
|---|---|
| `CEKSEHAT_SECRET_KEY` | Kunci cookie tetap; bila kosong dibuat acak tiap start |
| `CEKSEHAT_HTTPS=1` | Cookie hanya dikirim lewat HTTPS |
| `CEKSEHAT_DEBUG=1` | Mode debug; jangan dipakai di server yang bisa diakses orang lain |

`python run.py` adalah server pengembangan. Pengguna dapat memakai skrining sebagai tamu tanpa akun. Login/daftar bersifat opsional; setelah login, percakapan disimpan otomatis ke SQLite di `instance/ceksehat.sqlite3` dan dapat dibuka dari browser/perangkat lain yang mengakses instalasi server yang sama. Pengguna dapat mengubah nama, email, bio singkat, dan mengunggah foto profil dari halaman Profil. Tamu tidak memiliki riwayat lintas perangkat. Folder `instance/` dan berkas database diabaikan Git karena berisi data pribadi.

Untuk deployment multi-instance, gunakan database bersama (misalnya PostgreSQL) dan penyimpanan persisten. SQLite lokal ditujukan untuk pengembangan atau satu instance. Gunakan HTTPS, `CEKSEHAT_SECRET_KEY` yang tetap dan rahasia, backup terenkripsi, serta kebijakan retensi/penghapusan data sebelum menyimpan data pengguna sungguhan.

## Melatih ulang, audit, dan pengujian

```powershell
pip install -r requirements-dev.txt
python -m scripts.audit_dataset   # reports/dataset_audit.md
python -m scripts.train           # models/ + reports/evaluation.md + confusion matrix
python -m pytest
python -m examples.cli_screening
```

## Alur kerja

1. Keluhan diperiksa untuk tanda bahaya (`app/emergency.py`).
2. NLP mendeteksi gejala positif, negatif, dan belum pasti (`app/nlp.py`).
3. Pengguna mengisi daftar periksa tanda bahaya, lalu mengonfirmasi gejala.
4. Pertanyaan lanjutan dipilih adaptif (`app/followup_questions.py`).
5. Naive Bayes tiga-nilai mengurutkan kondisi (`app/ml/model.py`); gejala tak diketahui diabaikan.
6. Hasil ditahan bila informasi tidak memadai (`app/screening_validation.py`).

## Struktur folder

- `app/` — backend, konfigurasi penyakit (`diseases.py`) dan gejala (`symptoms.py`), template, CSS/JS.
- `models/` — model dan metadata (versi, fitur, hash).
- `dataset/` — data asli (tidak diubah).
- `scripts/` — audit dan training. `tests/` — pengujian. `reports/` — hasil audit dan evaluasi.
- `docs/` — laporan perubahan, cakupan label, catatan proyek.
- `backup/v1/` — salinan aplikasi sebelum perombakan.
- `notebooks/`, `examples/`, `assets/plots/` — eksplorasi dan contoh.

Model disimpan sebagai pickle (joblib). Hanya muat model yang kamu latih sendiri.
