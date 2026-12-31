# Penyelesaian Tahap 2 — CekSehat

Tanggal: 30 Desember 2026
Branch: `improve/tahap-2-screening-validation`
Basis: `fix/tahap-1-reliability`

## Ringkasan
Tahap 2 berfokus pada peningkatan kualitas skrining, validasi kecukupan bukti, pertanyaan lanjutan adaptif, audit dataset, dan evaluasi kesalahan. Perubahan kode dan pengujian regresi sudah ada pada branch ini. Laporan ini merangkum hasil yang tersedia dan membedakan hasil yang telah diuji dari batasan yang belum terselesaikan.

## Pekerjaan yang diselesaikan

### 1. Validasi skrining
- Menambahkan `evidence_fit` untuk mengukur kesesuaian jawaban yang diketahui dengan profil kandidat model.
- Hasil skrining ditahan jika jumlah informasi terlalu sedikit, gejala positif tidak cukup, gejala tidak cocok dengan profil kandidat, atau kecocokan keseluruhan rendah.
- Ambang `MIN_EVIDENCE_FIT = 0.55`.
- Nilai evidence fit adalah skor kecocokan internal model, bukan probabilitas klinis.
- Antarmuka lama `validate_symptoms` tetap dipertahankan.

### 2. Pertanyaan lanjutan adaptif
- Pertanyaan dipilih berdasarkan information gain, relevansi terhadap kandidat teratas, dan pemisahan kandidat.
- Menghindari pertanyaan yang sudah pernah dijawab.
- Mengabaikan fitur yang terlalu seragam di antara kandidat.
- Batas 5–16 pertanyaan lanjutan, dengan penghentian lebih awal saat bukti dinilai cukup.

### 3. Audit kesalahan dan dataset
- Menambahkan `scripts/analyze_followups.py` untuk menganalisis hasil simulasi dan pasangan penyakit yang tertukar.
- Menambahkan `scripts/audit_symptom_distribution.py` untuk mengaudit distribusi gejala per penyakit.
- Menambahkan audit referensi gejala klinis dan audit kompatibilitas SymbiPredict.
- SymbiPredict **tidak digabungkan** ke dataset utama. Dataset unggahan menunjukkan 4.961 baris, 41 label, 132 kolom gejala, dan 4.657 baris duplikat penuh. Sebagian besar pengulangan tidak menambah pola independen.
- `Training.csv`, `Testing.csv`, dan model tidak diubah dalam audit SymbiPredict.

## Hasil evaluasi yang tersedia

### Simulasi skrining holdout
Berdasarkan audit simulasi terhadap 66 pola holdout, diulang 10 kali (660 simulasi):
- Hasil ditampilkan: 615.
- Prediksi salah di antara hasil yang ditampilkan: 8.
- Rata-rata pertanyaan: 8,305.

Pasangan kesalahan yang paling sering terlihat:
- Bronchial Asthma diprediksi sebagai Pneumonia: 6 kasus.
- Malaria diprediksi sebagai Dengue: 2 kasus.

### Simulasi dengan jawaban akurat dan tidak pasti
Hasil terakhir yang tercatat pada eksperimen algoritma:
- Jawaban akurat: 198 kasus; rata-rata 8,379 pertanyaan; coverage 0,914; top-1 seluruh kasus 0,960; top-3 0,995.
- 20% jawaban tidak pasti: 198 kasus; rata-rata 9,672 pertanyaan; coverage 0,934; top-1 seluruh kasus 0,939; top-3 0,985.

### Skrining di luar cakupan
- Simulasi out-of-scope terakhir masih menampilkan hasil pada sekitar 51,9% kasus dan menahan sekitar 48,1%.
- Artinya, penolakan kasus di luar 20 penyakit **belum cukup andal**. Ini harus tetap dicatat sebagai keterbatasan, bukan diklaim sudah terselesaikan.

## Pengujian perangkat lunak
- Hasil pytest terakhir yang dilaporkan pada sesi pengembangan: **151 passed**.
- Setelah hasil tersebut, commit berikutnya hanya menambahkan/memperbarui laporan audit; tidak mengubah kode aplikasi atau pengujian.
- Pengujian ulang dari GitHub Actions belum tersedia pada branch ini. Karena itu, 151 passed adalah hasil pengujian lokal yang dilaporkan, bukan hasil CI yang diverifikasi pada commit terakhir.

## Keputusan dataset
SymbiPredict tidak digabungkan. Dataset memiliki banyak baris berulang dan hanya sedikit pola unik setelah dipetakan ke fitur CekSehat. Penggabungan tanpa audit lebih lanjut berisiko memberi bobot berlebih pada pola berulang. Dataset pengujian eksternal CekSehat harus tetap terpisah.

## Batasan penting
1. Data sumber CekSehat bersifat terstruktur/sintetis dan jumlah pola unik per penyakit masih kecil.
2. Simulasi menggunakan pola dataset, bukan rekam medis pasien nyata.
3. Evidence fit dan skor model bukan probabilitas penyakit atau kepastian diagnosis.
4. Deteksi out-of-scope masih lemah pada simulasi yang tersedia.
5. Kesalahan Asthma/Pneumonia dan Malaria/Dengue masih perlu ditinjau.
6. Sistem ini hanya alat skrining akademik. Bukan alat diagnosis dan belum divalidasi tenaga medis.

## Kesimpulan
Perbaikan rekayasa Tahap 2 telah diterapkan: validasi bukti, pertanyaan lanjutan adaptif, tes regresi, serta audit dataset dan kesalahan. Tahap 2 dapat ditutup sebagai **penyelesaian pengembangan perangkat lunak akademik dengan keterbatasan yang terdokumentasi**, tetapi tidak boleh dinyatakan sebagai validasi klinis atau sistem yang sudah andal mengenali semua kasus di luar cakupan.
