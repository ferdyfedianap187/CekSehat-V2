# Audit Kompatibilitas Dataset SymbiPredict

Tanggal audit: 30 Desember 2026

## Sumber
- Dataset: SymbiPredict, Jay Tucker (2024), Mendeley Data, Version 1.
- DOI: https://doi.org/10.17632/dv5z3v2xyd.1
- Lisensi yang tercantum pada halaman Mendeley: CC BY 4.0.
- File: `symbipredict_2022.csv`
- Catatan: pemeriksaan struktur dilakukan pada salinan CSV publik di repositori GitHub `iAmVendetta1/MedInsight`. Salinan ini perlu diverifikasi terhadap file unduhan resmi Mendeley sebelum dipakai dalam eksperimen final.

## Ringkasan struktur
- 4.961 baris data.
- 132 kolom: 131 kolom gejala dan 1 kolom target `Prognosis`.
- 41 label penyakit.
- Setiap label memiliki 121 baris.
- Setelah deduplikasi per label, hanya tersisa sekitar 5–10 pola gejala unik per penyakit.

## Kecocokan dengan CekSehat
- Daftar penyakit CekSehat: 20 label.
- 19 label cocok secara langsung setelah normalisasi huruf besar/kecil dan spasi.
- Label tukak lambung perlu pemetaan eksplisit: CekSehat menggunakan `Peptic ulcer diseae`, sedangkan SymbiPredict menggunakan `Peptic Ulcer Disease`.
- Dari 83 kolom sumber gejala yang dirujuk oleh `app/symptoms.py`, 81 tersedia pada CSV.
- Dua kolom yang tidak ditemukan: `diarrhoea` dan `cold_hands_and_feets`. Kolom diare pada CSV bernama `Diarrhea`; pemetaan ejaan dapat dilakukan setelah diverifikasi. Kolom tangan/kaki dingin perlu ditinjau karena nama pada CSV adalah `ColdHandsAndFeet` dan perbedaan tersebut perlu diperiksa terhadap parser audit, bukan langsung dianggap tidak tersedia.

## Temuan kualitas
Setiap penyakit memiliki 121 baris, tetapi sebagian besar baris merupakan pengulangan pola yang sama. Setelah deduplikasi, jumlah pola unik per label hanya 5–10. Jadi, jumlah baris mentah tidak mencerminkan variasi gejala yang sebanding.

Konsekuensi:
1. Dataset berpotensi menambah jumlah baris tanpa menambah banyak informasi baru.
2. Menggabungkan semua baris langsung dapat memberi bobot berlebih pada pola yang berulang.
3. Diperlukan pemeriksaan pola unik, distribusi fitur, dan konflik label sebelum penggabungan.
4. Dataset Testing.csv milik CekSehat harus tetap terpisah dan tidak boleh dipakai untuk menyusun data training tambahan.

## Keputusan
**Belum digabungkan ke dataset utama dan belum ada perubahan model.**

Langkah sebelum integrasi:
1. Unduh file resmi dari halaman Mendeley dan verifikasi checksum/struktur terhadap salinan yang diaudit.
2. Buat tabel pemetaan label dan kolom gejala secara eksplisit.
3. Bandingkan pola unik per penyakit dengan Training.csv CekSehat.
4. Identifikasi pola duplikat lintas sumber dan konflik label.
5. Jalankan evaluasi terpisah sebelum memutuskan apakah data layak ditambahkan.

Dataset ini merupakan data penelitian untuk pemodelan gejala-penyakit, bukan bukti validasi klinis. Hasil prediksi tetap tidak boleh diperlakukan sebagai diagnosis medis.
