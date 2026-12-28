# Cakupan label CekSehat versi pertama

Status: **sudah diterapkan**. Sumber tunggal daftar penyakit adalah `app/diseases.py`; dataset disaring saat dimuat (file CSV tidak diubah). Tabel di bawah mencatat jumlah pola pada kolom asli.

Cakupan ini memilih 20 label yang tersedia persis di `dataset/Training.csv` dan mendekati kategori dalam catatan proyek. Nama label ditulis mengikuti nilai `prognosis` agar bisa dicocokkan ke dataset.

| Kategori | Label dataset | Baris mentah per label | Pola baris unik setelah duplikat dibuang |
|---|---|---:|---:|
| Pernapasan | Bronchial Asthma | 120 | 7 |
| Pernapasan | Common Cold | 120 | 9 |
| Pernapasan | Pneumonia | 120 | 9 |
| Pernapasan | Tuberculosis | 120 | 9 |
| Pencernaan | GERD | 120 | 7 |
| Pencernaan | Gastroenteritis | 120 | 5 |
| Pencernaan | Peptic ulcer diseae | 120 | 7 |
| Infeksi | Dengue | 120 | 10 |
| Infeksi | Malaria | 120 | 8 |
| Infeksi | Typhoid | 120 | 9 |
| Infeksi | Chicken pox | 120 | 10 |
| Infeksi | hepatitis A | 120 | 9 |
| Kulit | Acne | 120 | 5 |
| Kulit | Psoriasis | 120 | 7 |
| Kulit | Impetigo | 120 | 6 |
| Kulit | Fungal infection | 120 | 5 |
| Metabolik/kardiovaskular | Diabetes | 120 | 9 |
| Metabolik/kardiovaskular | Hypertension | 120 | 6 |
| Metabolik/endokrin | Hypothyroidism | 120 | 8 |
| Neurologi | Migraine | 120 | 10 |

## Catatan sebelum cakupan dikunci

- Dataset punya 41 label, dan `Testing.csv` memuat seluruh label tersebut. Pemilihan 20 berarti 21 label perlu dikeluarkan dari ruang lingkup model.
- Jumlah mentah 120 per label berasal dari pengulangan baris. Setelah duplikat dibuang, kandidat di atas hanya memiliki 5?10 pola gejala unik per label. Jumlah ini belum cukup untuk menyimpulkan bahwa model akan bekerja baik pada pengguna baru.
- `Common Cold` bukan sinonim `Influenza`. Dataset tidak menyediakan label Influenza atau Bronchitis.
- `GERD` dan `Peptic ulcer diseae` bukan label Gastritis. Dataset tidak menyediakan label Gastritis, Dermatitis, Eczema, atau Anemia.
- Nama `Peptic ulcer diseae` memiliki ejaan seperti di dataset. Nama tampilan aplikasi sebaiknya dibakukan terpisah tanpa mengubah nilai label dataset.
- Kondisi gawat seperti Heart attack dan Paralysis (brain hemorrhage) tidak masuk daftar kemungkinan rutin ini; gejala tanda bahaya tetap perlu diarahkan ke bantuan medis segera.

Setelah penggabungan fitur yang tidak dapat dibedakan pengguna, total pola unik menjadi 130 (lihat `reports/dataset_audit.md`).
