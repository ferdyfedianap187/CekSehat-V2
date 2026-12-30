# Laporan Audit & Peningkatan Kualitas Dataset CekSehat (Sebelum & Sesudah)

> **Catatan Transparansi Medis:** Dataset `Training.csv` dan `Testing.csv` pada proyek ini berisi pola gejala terstruktur yang disusun dari referensi medis publik (MedlinePlus, WHO, NHS) untuk keperluan skrining awal berbasis aturan/ML. Data tambahan hasil kurasi **bukan** catatan pasien nyata dan tidak menggantikan validasi klinis maupun pemeriksaan dokter.

---

## 1. Ringkasan Perbandingan (20 Penyakit CekSehat)

| Metrik Audit | Sebelum Perbaikan | Sesudah Perbaikan | Keterangan |
|---|---:|---:|---|
| Total baris `Training.csv` (41 label) | 4.920 | 2.738 | 21 label di luar cakupan tidak diubah |
| Baris 20 penyakit di `Training.csv` | 2.400 | 218 | Duplikasi masif (120 baris/penyakit) dihapus |
| Pola unik 20 penyakit (kolom asli) | 155 | 218 | +63 pola unik (+40,6%) |
| Pola unik setelah penggabungan 76 fitur (`IDS`) | 130 | 218 | +88 pola unik (+67,7%) |
| Duplikat yang dibuang saat `load_unique()` | 2.270 | **0** | 0% duplikasi pada 20 penyakit |
| Pola identik dengan label berbeda | 0 | **0** | Tidak ada konflik label |
| Baris `Testing.csv` (20 penyakit) | 21 | 60 | 3 pola uji terpisah per penyakit |
| **Kebocoran `Testing.csv` ke `Training.csv`** | **20 dari 21 (95,2%)** | **0 dari 60 (0%)** | Tidak ada baris uji yang identik dengan data latih |

---

## 2. Temuan Masalah Sebelum Perbaikan

1. **Duplikasi Ekstrem**: 2.400 baris untuk 20 penyakit hanya terdiri dari **130 pola unik** setelah penggabungan 76 fitur (`2.270` baris adalah duplikat persis).
2. **Kebocoran Data Uji (*Data Leakage*)**: 20 dari 21 baris `Testing.csv` untuk 20 penyakit **100% identik** dengan `Training.csv`, sehingga tidak dapat dipakai sebagai bukti generalisasi.
3. **Pola Terlalu Seragam**: Setiap penyakit hanya memiliki 5–9 pola unik yang hampir seragam, dengan beberapa ketidaksesuaian klinis bawaan dataset publik (misalnya Asma didominasi demam, Selesma selalu memiliki 15–16 gejala termasuk nyeri dada).

---

## 3. Perbaikan yang Dilakukan ([curate_dataset.py](file:///c:/Users/Lenovo/Downloads/CekSehat/scripts/curate_dataset.py))

1. **Deduplikasi Penuh**: Menghapus seluruh duplikat pada 20 penyakit di `Training.csv`.
2. **Peningkatan Variasi Klinis Terstruktur**: Menambahkan variasi presentasi gejala per penyakit berdasarkan referensi **MedlinePlus**, **WHO**, dan **NHS** (tetap mempertahankan 132 kolom fitur asli dan kompatibilitas 76 fitur `app/symptoms.py`), tanpa membuat data acak.
3. **Isolasi Total `Testing.csv`**: Menyusun 60 pola uji (`3` per penyakit) yang seluruhnya diperiksa agar **0 baris** tumpang tindih dengan `Training.csv`.
4. **Pelatihan Ulang & Verifikasi**:
   - `python -m scripts.train` memilih `EvidenceNB(alpha=0.1)` dengan Holdout F1 (`lengkap`): **0.986**, `5 gejala`: **0.961**, `4 gejala`: **0.929**, `3 gejala`: **0.878**.
   - `python -m pytest -q`: **115 passed** (seluruh tes ML, NLP, keamanan, dan alur web lulus).

---

## 4. Distribusi Pola Unik per Penyakit (Sebelum vs Sesudah)

| Penyakit | Pola Unik Sebelum | Pola Unik Sesudah | Gejala/Pola (Sebelum -> Sesudah) |
|---|---:|---:|---|
| Asma | 6 | 11 | 4-6 -> 3-6 |
| Selesma (batuk pilek biasa) | 7 | 12 | 15-16 -> 4-16 |
| Pneumonia (radang paru) | 6 | 12 | 9-10 -> 5-10 |
| Tuberkulosis (TBC) | 7 | 12 | 13-14 -> 6-14 |
| GERD (refluks asam lambung) | 7 | 12 | 5-6 -> 4-6 |
| Gastroenteritis | 5 | 11 | 3-4 -> 3-5 |
| Tukak lambung / usus dua belas jari | 6 | 11 | 4-5 -> 4-5 |
| Demam dengue / demam berdarah | 8 | 12 | 12-13 -> 6-13 |
| Malaria | 8 | 12 | 7-8 -> 6-8 |
| Demam tifoid (tipes) | 6 | 12 | 8-9 -> 6-9 |
| Cacar air | 6 | 12 | 7-8 -> 5-8 |
| Hepatitis A | 9 | 12 | 10-11 -> 6-11 |
| Jerawat (acne) | 5 | 6 | 3-4 -> 2-4 |
| Psoriasis | 7 | 12 | 5-6 -> 4-6 |
| Impetigo | 6 | 6 | 4-5 -> 4-5 |
| Infeksi jamur kulit | 5 | 8 | 3-4 -> 3-4 |
| Diabetes | 6 | 12 | 7-8 -> 4-8 |
| Hipertensi | 6 | 9 | 4-5 -> 4-5 |
| Hipotiroidisme | 6 | 12 | 11-12 -> 5-12 |
| Migrain | 8 | 12 | 7-8 -> 4-8 |
