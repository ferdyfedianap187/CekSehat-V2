# Audit kompatibilitas SymbiPredict dengan CekSehat

Tanggal: 30 Desember 2026

## Sumber dan batasan
- Dataset terdaftar: Jay Tucker (2024), *SymbiPredict*, Mendeley Data, Version 1.
- DOI: https://doi.org/10.17632/dv5z3v2xyd.1
- Halaman resmi: https://data.mendeley.com/datasets/dv5z3v2xyd/1
- Lisensi pada halaman resmi: CC BY 4.0.
- Pemeriksaan struktur dilakukan pada salinan CSV publik di GitHub: https://github.com/iAmVendetta1/MedInsight/blob/master/symbipredict_2022.csv.
- **Batasan penting:** file resmi yang diunduh langsung dari Mendeley belum diverifikasi byte-per-byte. Sebelum integrasi, file resmi harus diunduh dan dibandingkan dengan salinan yang diaudit.

## Struktur sumber
- 4.961 baris data.
- 132 kolom: 131 gejala dan 1 target `Prognosis`.
- 41 label penyakit.
- 121 baris per label.
- Deduplikasi berdasarkan 131 kolom sumber menghasilkan sekitar 5–10 pola unik per penyakit.

## Pemetaan ke CekSehat
- Seluruh 20 label CekSehat memiliki pasangan pada sumber setelah normalisasi nama.
- Label CekSehat `Peptic ulcer diseae` (salah eja pada label aplikasi) perlu dipetakan eksplisit ke `Peptic Ulcer Disease`.
- 76 ID gejala yang terdeteksi dari deklarasi `SYMPTOMS` dapat dipetakan ke kolom SymbiPredict setelah normalisasi nama kolom dan dua alias ejaan:
  - `diarrhoea` aplikasi ke `Diarrhea` sumber.
  - `cold_hands_and_feets` aplikasi ke `ColdHandsAndFeet` sumber.
- Pemetaan final tetap harus diverifikasi dari file resmi dan implementasi preprocessing.

## Perbandingan pola setelah proyeksi fitur aplikasi
Berikut hasil perbandingan awal setelah memetakan kolom sumber ke fitur gejala aplikasi dan menggabungkan kolom alias dengan logika OR.

| Penyakit | Pola unik CekSehat | Baris sumber | Pola unik sumber | Pola sumber baru |
|---|---:|---:|---:|---:|
| Asma | 11 | 121 | 6 | 0 |
| Selesma | 12 | 121 | 7 | 0 |
| Pneumonia | 12 | 121 | 6 | 0 |
| TBC | 12 | 121 | 7 | 0 |
| GERD | 12 | 121 | 7 | 0 |
| Gastroenteritis | 10 | 121 | 5 | 4 |
| Tukak lambung | 11 | 121 | 6 | 0 |
| Dengue | 12 | 121 | 8 | 0 |
| Malaria | 10 | 121 | 8 | 7 |
| Tifoid | 11 | 121 | 6 | 5 |
| Cacar air | 12 | 121 | 6 | 0 |
| Hepatitis A | 11 | 121 | 9 | 8 |
| Jerawat | 6 | 121 | 5 | 1 |
| Psoriasis | 12 | 121 | 7 | 0 |
| Impetigo | 6 | 121 | 6 | 2 |
| Infeksi jamur | 8 | 121 | 5 | 1 |
| Diabetes | 12 | 121 | 6 | 0 |
| Hipertensi | 9 | 121 | 6 | 0 |
| Hipotiroid | 11 | 121 | 6 | 5 |
| Migrain | 12 | 121 | 8 | 0 |

**Interpretasi:** dari 20 penyakit, hanya 7 yang memperoleh pola unik tambahan pada proyeksi fitur ini. Untuk 13 penyakit lain, pola SymbiPredict yang dipetakan sudah tercakup di pola CekSehat. Jumlah baris mentah 121 per kelas tidak berarti 121 contoh independen.

## Rekomendasi
1. Jangan gabungkan seluruh 4.961 baris mentah.
2. Unduh CSV resmi Mendeley dan verifikasi struktur/isi.
3. Pertahankan hanya pola unik setelah proyeksi fitur CekSehat.
4. Audit secara manual pola tambahan pada Gastroenteritis, Malaria, Typhoid, Hepatitis A, Acne, Impetigo, Fungal infection, dan Hypothyroidism.
5. Periksa konflik label lintas penyakit setelah proyeksi fitur.
6. Jangan menyentuh `Testing.csv`; gunakan hanya untuk evaluasi final yang independen.
7. Baru setelah lolos audit, lakukan eksperimen terpisah pada branch dan bandingkan metrik dengan baseline.

## Status
Belum ada perubahan pada `Training.csv`, `Testing.csv`, model, atau aplikasi. Ini hanya audit awal. Dataset ini bukan validasi klinis dan tidak boleh dipakai untuk menyatakan akurasi diagnosis di dunia nyata.
