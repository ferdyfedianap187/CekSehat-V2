# Evaluasi model

**Baca dulu:** dataset berisi pola gejala sintetis yang sangat rapi (tiap penyakit hampir selalu satu pola inti dengan 1-2 gejala dihilangkan). Angka tinggi di bawah mengukur kemampuan mengenali pola dataset ini, **bukan** akurasi pada pasien.

- Pola unik: 130; latih 91, holdout 39 (stratified, seed 42).
- Pola holdout yang identik dengan data latih: 0.
- Jarak pola holdout ke pola latih terdekat (jumlah gejala berbeda): median 1, maks 2. Pola uji sangat mirip pola latih walau tidak identik.
- Skenario `k gejala`: hanya k gejala positif diketahui; sisanya tidak diketahui.
- Precision/Recall/F1 = rata-rata makro 20 kelas.

## Cross-validation (3-fold x 10, hanya data latih)

| Model | Skenario | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|---|
| DecisionTree | lengkap | 0.783 | 0.768 | 0.765 | 0.740 |
| DecisionTree | 5 gejala | 0.517 | 0.631 | 0.526 | 0.509 |
| DecisionTree | 4 gejala | 0.432 | 0.548 | 0.440 | 0.424 |
| DecisionTree | 3 gejala | 0.351 | 0.523 | 0.362 | 0.357 |
| RandomForest | lengkap | 1.000 | 1.000 | 1.000 | 1.000 |
| RandomForest | 5 gejala | 0.875 | 0.910 | 0.892 | 0.873 |
| RandomForest | 4 gejala | 0.778 | 0.829 | 0.806 | 0.765 |
| RandomForest | 3 gejala | 0.666 | 0.689 | 0.696 | 0.627 |
| EvidenceNB(alpha=0.1) | lengkap | 1.000 | 1.000 | 1.000 | 1.000 |
| EvidenceNB(alpha=0.1) | 5 gejala | 0.961 | 0.968 | 0.962 | 0.959 |
| EvidenceNB(alpha=0.1) | 4 gejala | 0.925 | 0.943 | 0.923 | 0.920 |
| EvidenceNB(alpha=0.1) | 3 gejala | 0.859 | 0.892 | 0.864 | 0.857 |
| EvidenceNB(alpha=0.5) | lengkap | 0.999 | 0.999 | 0.999 | 0.999 |
| EvidenceNB(alpha=0.5) | 5 gejala | 0.961 | 0.969 | 0.962 | 0.960 |
| EvidenceNB(alpha=0.5) | 4 gejala | 0.924 | 0.943 | 0.922 | 0.920 |
| EvidenceNB(alpha=0.5) | 3 gejala | 0.858 | 0.892 | 0.863 | 0.857 |
| EvidenceNB(alpha=1.0) | lengkap | 0.928 | 0.912 | 0.932 | 0.913 |
| EvidenceNB(alpha=1.0) | 5 gejala | 0.960 | 0.969 | 0.961 | 0.959 |
| EvidenceNB(alpha=1.0) | 4 gejala | 0.921 | 0.943 | 0.919 | 0.918 |
| EvidenceNB(alpha=1.0) | 3 gejala | 0.856 | 0.893 | 0.861 | 0.855 |

**Dipilih: EvidenceNB(alpha=0.1)** (F1 rata-rata skenario parsial tertinggi: DecisionTree 0.430, RandomForest 0.755, EvidenceNB(alpha=0.1) 0.912, EvidenceNB(alpha=0.5) 0.912, EvidenceNB(alpha=1.0) 0.911).

## Holdout

| Model | Skenario | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|---|
| DecisionTree | lengkap | 0.667 | 0.790 | 0.650 | 0.668 |
| DecisionTree | 5 gejala | 0.408 | 0.629 | 0.418 | 0.439 |
| DecisionTree | 4 gejala | 0.318 | 0.544 | 0.333 | 0.345 |
| DecisionTree | 3 gejala | 0.269 | 0.568 | 0.287 | 0.309 |
| RandomForest | lengkap | 1.000 | 1.000 | 1.000 | 1.000 |
| RandomForest | 5 gejala | 0.874 | 0.905 | 0.884 | 0.872 |
| RandomForest | 4 gejala | 0.792 | 0.862 | 0.809 | 0.784 |
| RandomForest | 3 gejala | 0.656 | 0.774 | 0.682 | 0.631 |
| EvidenceNB(alpha=0.1) | lengkap | 1.000 | 1.000 | 1.000 | 1.000 |
| EvidenceNB(alpha=0.1) | 5 gejala | 0.974 | 0.980 | 0.975 | 0.975 |
| EvidenceNB(alpha=0.1) | 4 gejala | 0.936 | 0.955 | 0.938 | 0.938 |
| EvidenceNB(alpha=0.1) | 3 gejala | 0.908 | 0.940 | 0.910 | 0.912 |
| EvidenceNB(alpha=0.5) | lengkap | 1.000 | 1.000 | 1.000 | 1.000 |
| EvidenceNB(alpha=0.5) | 5 gejala | 0.974 | 0.980 | 0.975 | 0.975 |
| EvidenceNB(alpha=0.5) | 4 gejala | 0.923 | 0.947 | 0.925 | 0.925 |
| EvidenceNB(alpha=0.5) | 3 gejala | 0.905 | 0.939 | 0.907 | 0.911 |
| EvidenceNB(alpha=1.0) | lengkap | 1.000 | 1.000 | 1.000 | 1.000 |
| EvidenceNB(alpha=1.0) | 5 gejala | 0.977 | 0.982 | 0.978 | 0.978 |
| EvidenceNB(alpha=1.0) | 4 gejala | 0.921 | 0.945 | 0.922 | 0.921 |
| EvidenceNB(alpha=1.0) | 3 gejala | 0.905 | 0.939 | 0.907 | 0.911 |

Catatan: DecisionTree/RandomForest menganggap gejala tak diketahui sebagai 0. Itu kelemahan nyata untuk percakapan bertahap, bukan sekadar pengaturan.

## Simulasi percakapan pada holdout (mulai dari 2 gejala)

| Kondisi | kasus | rata_pertanyaan | cakupan_hasil | top1_semua | top3_semua | top1_saat_ditampilkan | salah_saat_ditampilkan |
|---|---|---|---|---|---|---|---|
| jawaban akurat | 117 | 6.991 | 1.000 | 1.000 | 1.000 | 1.000 | 0 |
| 20% 'tidak yakin' | 117 | 7.590 | 1.000 | 1.000 | 1.000 | 1.000 | 0 |

Jawaban simulasi diambil persis dari pola dataset, jadi ini batas atas yang optimistis.

## Penyakit di luar cakupan (21 label yang dikeluarkan)

| kasus | hasil_tetap_ditampilkan | ditahan |
|---|---|---|
| 264 | 0.231 | 0.769 |

Bagian `hasil_tetap_ditampilkan` adalah risiko nyata: sistem menampilkan salah satu dari 20 penyakit padahal polanya berasal dari penyakit lain.

## Analisis kesalahan (holdout, 3 gejala)

| Jumlah | Sebenarnya | Diprediksi |
|---|---|---|
| 8 | Asma | Tuberkulosis (TBC) |
| 4 | Pneumonia (radang paru) | Tuberkulosis (TBC) |
| 4 | Malaria | Demam tifoid (tipes) |
| 4 | Cacar air | Demam dengue / demam berdarah |
| 2 | Malaria | Hepatitis A |
| 2 | Malaria | Tuberkulosis (TBC) |
| 1 | Demam tifoid (tipes) | Hepatitis A |
| 1 | Pneumonia (radang paru) | Selesma (batuk pilek biasa) |
| 1 | Tukak lambung / usus dua belas jari | Hepatitis A |
| 1 | Malaria | Demam dengue / demam berdarah |
| 1 | GERD (refluks asam lambung) | Tuberkulosis (TBC) |
| 1 | Demam dengue / demam berdarah | Hepatitis A |

## Per penyakit (holdout, 3 gejala)

| Penyakit | Precision | Recall | F1 |
|---|---|---|---|
| Asma | 1.000 | 0.550 | 0.710 |
| Selesma (batuk pilek biasa) | 0.857 | 0.900 | 0.878 |
| Pneumonia (radang paru) | 1.000 | 0.750 | 0.857 |
| Tuberkulosis (TBC) | 0.541 | 1.000 | 0.702 |
| GERD (refluks asam lambung) | 1.000 | 0.950 | 0.974 |
| Gastroenteritis | 1.000 | 1.000 | 1.000 |
| Tukak lambung / usus dua belas jari | 1.000 | 0.950 | 0.974 |
| Demam dengue / demam berdarah | 0.783 | 0.900 | 0.837 |
| Malaria | 1.000 | 0.550 | 0.710 |
| Demam tifoid (tipes) | 0.760 | 0.950 | 0.844 |
| Cacar air | 1.000 | 0.700 | 0.824 |
| Hepatitis A | 0.857 | 1.000 | 0.923 |
| Jerawat (acne) | 1.000 | 1.000 | 1.000 |
| Psoriasis | 1.000 | 1.000 | 1.000 |
| Impetigo | 1.000 | 1.000 | 1.000 |
| Infeksi jamur kulit | 1.000 | 1.000 | 1.000 |
| Diabetes | 1.000 | 1.000 | 1.000 |
| Hipertensi | 1.000 | 1.000 | 1.000 |
| Hipotiroidisme | 1.000 | 1.000 | 1.000 |
| Migrain | 1.000 | 1.000 | 1.000 |

Gambar: `confusion_matrix_lengkap.png`, `confusion_matrix_3_gejala.png`.

## Probabilitas

Skor model tidak dikalibrasi terhadap data klinis (data seperti itu tidak tersedia), sehingga aplikasi tidak menampilkan persentase. Skor hanya dipakai internal untuk urutan dan penahanan hasil.
