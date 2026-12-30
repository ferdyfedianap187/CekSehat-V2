# Audit SymbiPredict berdasarkan file yang diunggah

Tanggal audit: 30 Desember 2026

## File yang diperiksa
- Nama file unggahan: `symbipredict_2022(1).csv`
- Target: `prognosis`
- Dibandingkan dengan `dataset/Training.csv` pada branch `improve/tahap-2-screening-validation`.
- Pemetaan fitur mengikuti 76 ID gejala pada `app/symptoms.py`; alias digabung dengan logika OR seperti `app/ml/data.py`.

## Struktur dan kualitas dasar
- Ukuran: **4.961 baris × 133 kolom**.
- 1 kolom target dan 132 kolom gejala; terdapat dua kolom bernama `fluid_overload` pada CSV mentah (kolom kedua terbaca sebagai `fluid_overload.1` oleh pandas).
- 41 label; masing-masing memiliki 121 baris.
- Nilai kosong: 0.
- Seluruh fitur biner 0/1.
- Duplikat baris penuh: 4.657.
- Pola gejala unik mentah: 304.
- `fluid_overload` pertama konstan 0; kolom kedua memiliki 115 nilai 1. Kedua kolom harus dibedakan saat audit.
- Label `Diabetes ` dan `Hypertension ` memiliki spasi akhir; lakukan strip sebelum pemetaan.

## Proyeksi ke fitur aplikasi
- 76 fitur gejala aplikasi digunakan.
- 233 pola unik untuk seluruh 41 penyakit setelah proyeksi.
- 145 baris dari seluruh dataset tidak memiliki gejala yang terpetakan ke 76 fitur aplikasi; semuanya berasal dari penyakit di luar 20 label CekSehat saat ini.
- Subset 20 penyakit CekSehat berisi 2.420 baris dan menjadi 130 pola unik setelah proyeksi.
- Tidak ditemukan pola identik dengan dua label berbeda dalam subset 20 penyakit setelah proyeksi.
- Tidak ada baris dari subset 20 penyakit yang seluruh 76 fiturnya bernilai 0.

## Perbandingan dengan Training.csv CekSehat
Pola sumber dibandingkan setelah kedua dataset diproyeksikan ke 76 fitur aplikasi dan dideduplikasi per label.

| Penyakit | Pola unik CekSehat | Pola unik sumber | Sudah ada di CekSehat | Tambahan baru |
|---|---:|---:|---:|---:|
| Asma | 11 | 6 | 6 | 0 |
| Selesma | 12 | 7 | 7 | 0 |
| Pneumonia | 12 | 6 | 6 | 0 |
| TBC | 12 | 7 | 7 | 0 |
| GERD | 12 | 7 | 7 | 0 |
| Gastroenteritis | 11 | 5 | 5 | 0 |
| Tukak lambung | 11 | 6 | 6 | 0 |
| Dengue | 12 | 8 | 8 | 0 |
| Malaria | 12 | 8 | 8 | 0 |
| Tifoid | 12 | 6 | 6 | 0 |
| Cacar air | 12 | 6 | 6 | 0 |
| Hepatitis A | 12 | 9 | 9 | 0 |
| Jerawat | 6 | 5 | 4 | 1 |
| Psoriasis | 12 | 7 | 7 | 0 |
| Impetigo | 6 | 6 | 4 | 2 |
| Infeksi jamur | 8 | 5 | 4 | 1 |
| Diabetes | 12 | 6 | 6 | 0 |
| Hipertensi | 9 | 6 | 6 | 0 |
| Hipotiroid | 12 | 6 | 6 | 0 |
| Migrain | 12 | 8 | 8 | 0 |
| **Total** | **218** | **130** | **126** | **4** |

Catatan: total pola unik CekSehat per label adalah 218; pola unik sumber per label adalah 130. SymbiPredict memberi **4 pola unik tambahan** pada proyeksi fitur ini: 1 untuk Acne, 2 untuk Impetigo, dan 1 untuk Fungal Infection. Sebanyak 126 pola sumber sudah ditemukan di Training.csv CekSehat.

## Keputusan
**SymbiPredict tidak direkomendasikan untuk digabungkan secara massal.** Dari 2.420 baris untuk 20 penyakit, hanya 4 pola baru yang tidak ditemukan pada Training.csv CekSehat setelah pemetaan fitur. Menambah 121 baris per kelas akan memberi kesan dataset membesar, padahal hampir semua polanya sudah ada.

Empat pola tambahan tersebut juga belum otomatis layak digunakan. Tinjau sumber, kelengkapan gejala, dan makna klinisnya terlebih dahulu. Jangan menambahkan data sintetis atau menganggap pola tersebut sebagai variasi klinis nyata tanpa bukti.

## Langkah berikut
1. Audit empat pola tambahan (Acne, Impetigo, Fungal Infection) terhadap referensi medis dan definisi gejala.
2. Periksa apakah pola tambahan tersebut masuk akal dan tidak berasal dari artefak pemetaan.
3. Jika lolos, lakukan eksperimen terpisah dengan provenance yang jelas.
4. Pertahankan `Testing.csv` sebagai evaluasi independen; jangan gunakan untuk menyusun training.
5. Bandingkan metrik baseline dengan eksperimen sebelum memutuskan perubahan model.

## Batasan
Audit ini memeriksa struktur dan konsistensi pola, bukan validitas klinis. Dataset SymbiPredict tidak membuktikan akurasi diagnosis dunia nyata. CekSehat tetap merupakan alat skrining akademik, bukan alat diagnosis.


## Pemeriksaan awal 4 pola tambahan

Perbandingan pola mengidentifikasi 4 pola yang belum ditemukan pada `Training.csv` setelah proyeksi fitur. Pola tersebut berasal dari tiga label.

| Label | Gejala pada pola baru | Penilaian awal |
|---|---|---|
| Acne | Jerawat bernanah, komedo, bekas/bopeng | Masuk akal sebagai kombinasi temuan acne. MedlinePlus mencantumkan pustules, blackheads, dan scarring sebagai kemungkinan perubahan kulit pada acne. |
| Impetigo | Demam, ruam, keropeng kuning, luka sekitar hidung | Sebagian besar sesuai: impetigo dapat bermula dari luka/lepuh dan meninggalkan keropeng kuning-keemasan, sering di sekitar hidung dan mulut. Demam bukan ciri inti yang harus selalu ada; jangan jadikan demam sebagai syarat atau penentu tunggal. |
| Impetigo | Demam, ruam, lepuh, keropeng kuning, luka sekitar hidung | Lepuh yang pecah dan menjadi keropeng cocok dengan gambaran impetigo. Demam tetap perlu diperlakukan sebagai gejala tambahan yang tidak spesifik. |
| Fungal infection | Gatal, ruam, bercak kulit berubah warna | Cocok secara umum dengan infeksi jamur kulit seperti ringworm yang dapat menimbulkan ruam gatal dan bersisik; namun pola ini terlalu umum untuk memastikan jenis infeksi jamur tanpa bentuk tepi/lingkaran, lokasi, dan pemeriksaan klinis. |

### Referensi klinis untuk peninjauan
- MedlinePlus, Acne: https://medlineplus.gov/ency/article/000873.htm
- NHS, Impetigo: https://www.nhs.uk/conditions/impetigo/
- CDC, Symptoms of Ringworm: https://www.cdc.gov/ringworm/signs-symptoms/index.html

**Keputusan:** keempat pola ini baru sebatas kandidat untuk ditinjau, bukan otomatis disetujui sebagai data training. Periksa kembali label sumber, arti setiap fitur, dan apakah pola berasal dari variasi yang masuk akal. Dataset ini tidak menyediakan bukti rekam medis pasien untuk memvalidasi kombinasi tersebut.
