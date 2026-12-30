# Audit SymbiPredict berdasarkan file yang diunggah

Tanggal audit: 30 Desember 2026

## File yang diperiksa
- Nama file unggahan: `symbipredict_2022(1).csv`
- Dataset: SymbiPredict
- Target: `prognosis`
- Pemeriksaan ini menggunakan file yang diunggah langsung pada percakapan, bukan hanya salinan GitHub yang diperiksa sebelumnya.

## Struktur dan kualitas dasar
- Ukuran: **4.961 baris × 133 kolom**.
- Kolom target: 1 (`prognosis`).
- Kolom gejala: 132; terdapat dua kolom bernama `fluid_overload` pada CSV mentah. Pandas menamai kolom kedua `fluid_overload.1`.
- Jumlah label: 41.
- Setiap label memiliki 121 baris.
- Nilai kosong: 0.
- Nilai fitur: seluruhnya biner 0/1.
- Duplikat baris penuh: 4.657.
- Pola gejala unik mentah: 304.
- Fitur `fluid_overload` pertama konstan 0 pada seluruh baris; kolom duplikat kedua memiliki 115 nilai 1. Kedua kolom harus dibedakan saat audit, jangan menghapus keduanya hanya karena nama awalnya sama.

## Proyeksi ke fitur aplikasi CekSehat
Pemetaan mengikuti 76 ID gejala yang didefinisikan pada `app/symptoms.py`, dengan penggabungan kolom alias menggunakan logika OR seperti `app/ml/data.py`.

Hasil proyeksi:
- 76 fitur gejala aplikasi.
- 233 pola unik untuk seluruh 41 penyakit setelah proyeksi.
- 145 baris seluruh dataset tidak memiliki satu pun gejala yang terpetakan ke 76 fitur aplikasi. Semua 145 baris berasal dari penyakit di luar 20 label CekSehat saat ini.
- Untuk 20 penyakit yang dipakai CekSehat: 2.420 baris menjadi **130 pola unik**.
- Tidak ditemukan pola fitur identik yang memiliki dua label berbeda di dalam subset 20 penyakit setelah proyeksi.
- Tidak ada baris subset 20 penyakit yang seluruh 76 fiturnya bernilai 0.

## Pola unik per penyakit CekSehat
| Penyakit | Baris mentah | Pola unik setelah proyeksi |
|---|---:|---:|
| Bronchial Asthma | 121 | 6 |
| Common Cold | 121 | 7 |
| Pneumonia | 121 | 6 |
| Tuberculosis | 121 | 7 |
| GERD | 121 | 7 |
| Gastroenteritis | 121 | 5 |
| Peptic Ulcer Disease | 121 | 6 |
| Dengue | 121 | 8 |
| Malaria | 121 | 8 |
| Typhoid | 121 | 6 |
| Chickenpox | 121 | 6 |
| Hepatitis A | 121 | 9 |
| Acne | 121 | 5 |
| Psoriasis | 121 | 7 |
| Impetigo | 121 | 6 |
| Fungal Infection | 121 | 5 |
| Diabetes | 121 | 6 |
| Hypertension | 121 | 6 |
| Hypothyroidism | 121 | 6 |
| Migraine | 121 | 8 |
| **Total** | **2.420** | **130** |

## Temuan tambahan
- Label `Diabetes ` dan `Hypertension ` memiliki spasi di akhir; aplikasi sebaiknya melakukan strip pada label sebelum pemetaan.
- Ada 22 pasangan kolom fitur yang nilainya identik pada seluruh baris. Hal ini perlu diperiksa sebelum menganggap semua kolom sebagai sinyal independen.
- Dataset memiliki banyak duplikasi. 121 baris per penyakit tidak berarti 121 contoh independen; setelah proyeksi, tiap penyakit hanya memiliki 5–9 pola unik.
- File yang diunggah memiliki 132 kolom gejala, sedangkan aplikasi menggunakan 76 ID gejala. Gejala sumber yang tidak terpetakan tidak boleh otomatis diabaikan bila berpotensi penting; namun jangan menambahkannya tanpa definisi, pertanyaan, dan validasi.

## Keputusan
**Belum digabungkan ke `Training.csv` dan belum ada perubahan model.**

Langkah berikut:
1. Bandingkan pola unik dari file unggahan ini dengan pola unik `Training.csv` versi branch aktif, setelah keduanya diproyeksikan ke 76 fitur aplikasi.
2. Tandai pola yang benar-benar baru, duplikat, dan konflik label.
3. Tinjau pola baru secara manual untuk penyakit yang paling membutuhkan variasi.
4. Simpan sumber dan provenance setiap pola tambahan.
5. Lakukan eksperimen pada branch terpisah dan evaluasi tanpa menyentuh `Testing.csv`.

## Batasan
Audit ini memeriksa struktur dan konsistensi pola, bukan validitas klinis. Dataset SymbiPredict tidak boleh dianggap sebagai rekam medis atau bukti akurasi diagnosis dunia nyata. Hasil model CekSehat tetap merupakan skrining akademik, bukan diagnosis.
