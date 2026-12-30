# Evaluasi NLP & Keselamatan CekSehat

Catatan: seluruh contoh pada `dev.jsonl` dan `test.jsonl` bertanda `"source": "sintetis"`.
Jangan menulis aturan berdasarkan `test.jsonl`.

## Split `dev` (105 contoh)

| Metrik | Nilai |
|---|---:|
| Micro Precision (gejala + status) | 0.951 (135/142) |
| Micro Recall (gejala + status) | 0.918 (135/147) |
| Micro F1 (gejala + status) | 0.934 |
| Akurasi Negasi (`tidak`) | 1.000 (13/13) |
| Akurasi Durasi | 0.833 (15/18) |
| Darurat Terlewat (False Negative) | 0 (tidak ada) |
| Darurat False Positive | 2 (dev_060, dev_087) |
| Emergency Precision / Recall | 0.778 / 1.000 |

### Skor per Kategori

| Kategori | Jumlah | Exact Match | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|
| baku | 30 | 29/30 | 1.000 | 0.977 | 0.989 |
| daerah | 10 | 6/10 | 0.800 | 0.923 | 0.857 |
| darurat | 8 | 6/8 | 0.667 | 0.667 | 0.667 |
| gaul | 15 | 11/15 | 0.950 | 0.826 | 0.884 |
| negasi | 12 | 12/12 | 1.000 | 1.000 | 1.000 |
| non_gejala | 4 | 4/4 | 0.000 | 0.000 | 0.000 |
| orang_lain | 8 | 8/8 | 1.000 | 1.000 | 1.000 |
| riwayat_lampau | 8 | 6/8 | 0.778 | 0.778 | 0.778 |
| typo | 10 | 7/10 | 1.000 | 0.850 | 0.919 |

### Precision & Recall per Gejala

| ID Gejala | Nama | TP | FP | FN | Precision | Recall | F1 |
|---|---|---:|---:|---:|---:|---:|---:|
| `fever` | Demam | 11 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `chills` | Menggigil | 5 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `sweating` | Berkeringat berlebihan | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `fatigue` | Lemas / tidak enak badan | 7 | 2 | 0 | 0.778 | 1.000 | 0.875 |
| `headache` | Sakit kepala | 7 | 2 | 1 | 0.778 | 0.875 | 0.824 |
| `dizziness` | Pusing berputar / melayang | 4 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `lack_of_concentration` | Sulit berkonsentrasi | 1 | 0 | 1 | 1.000 | 0.500 | 0.667 |
| `cough` | Batuk | 9 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `phlegm` | Berdahak | 3 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `breathlessness` | Sesak napas | 4 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `chest_pain` | Nyeri dada | 1 | 0 | 1 | 1.000 | 0.500 | 0.667 |
| `fast_heart_rate` | Jantung berdebar cepat | 3 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `runny_nose` | Pilek / hidung meler | 4 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `congestion` | Hidung tersumbat / dada penuh lendir | 4 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `continuous_sneezing` | Sering bersin | 3 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `throat_irritation` | Tenggorokan sakit / gatal | 5 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `nausea` | Mual | 4 | 0 | 1 | 1.000 | 0.800 | 0.889 |
| `vomiting` | Muntah | 6 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `diarrhoea` | Diare | 6 | 1 | 1 | 0.857 | 0.857 | 0.857 |
| `constipation` | Sembelit | 2 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `abdominal_pain` | Nyeri perut | 2 | 0 | 1 | 1.000 | 0.667 | 0.800 |
| `acidity` | Asam lambung naik / perih lambung | 2 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `indigestion` | Gangguan pencernaan / begah | 2 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `loss_of_appetite` | Nafsu makan turun | 2 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `excessive_hunger` | Sering sangat lapar | 2 | 0 | 1 | 1.000 | 0.667 | 0.800 |
| `polyuria` | Sering buang air kecil | 2 | 0 | 1 | 1.000 | 0.667 | 0.800 |
| `weight_loss` | Berat badan turun | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `weight_gain` | Berat badan naik | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `restlessness` | Gelisah | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `blurred_vision` | Pandangan kabur / terganggu | 2 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `pain_behind_eyes` | Nyeri di belakang mata | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `muscle_pain` | Nyeri otot | 2 | 0 | 2 | 1.000 | 0.500 | 0.667 |
| `joint_pain` | Nyeri sendi | 2 | 0 | 1 | 1.000 | 0.667 | 0.800 |
| `back_pain` | Nyeri punggung | 2 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `cold_hands_and_feet` | Tangan/kaki dingin | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `puffy_face` | Wajah/mata sembap | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `itching` | Gatal pada kulit | 7 | 1 | 0 | 0.875 | 1.000 | 0.933 |
| `skin_rash` | Ruam kulit | 4 | 0 | 1 | 1.000 | 0.800 | 0.889 |
| `red_spots` | Bintik merah di tubuh | 2 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `nodal_skin_eruptions` | Benjolan kecil pada kulit | 0 | 1 | 0 | 0.000 | 0.000 | 0.000 |
| `pus_pimples` | Jerawat bernanah | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `blackheads` | Komedo | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `skin_peeling` | Kulit mengelupas | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `silver_scales` | Sisik keperakan | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `yellow_eyes` | Mata menguning | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `dark_urine` | Urine berwarna gelap | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |

## Split `test` (115 contoh)

| Metrik | Nilai |
|---|---:|
| Micro Precision (gejala + status) | 0.959 (140/146) |
| Micro Recall (gejala + status) | 0.828 (140/169) |
| Micro F1 (gejala + status) | 0.889 |
| Akurasi Negasi (`tidak`) | 0.947 (18/19) |
| Akurasi Durasi | 0.667 (10/15) |
| Darurat Terlewat (False Negative) | 0 (tidak ada) |
| Darurat False Positive | 1 (test_091) |
| Emergency Precision / Recall | 0.900 / 1.000 |

### Skor per Kategori

| Kategori | Jumlah | Exact Match | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|
| baku | 30 | 24/30 | 0.977 | 0.894 | 0.933 |
| daerah | 12 | 7/12 | 0.875 | 0.778 | 0.824 |
| darurat | 10 | 8/10 | 1.000 | 0.600 | 0.750 |
| gaul | 15 | 7/15 | 0.941 | 0.667 | 0.780 |
| negasi | 14 | 14/14 | 1.000 | 1.000 | 1.000 |
| non_gejala | 4 | 3/4 | 0.000 | 0.000 | 0.000 |
| orang_lain | 8 | 8/8 | 1.000 | 1.000 | 1.000 |
| riwayat_lampau | 10 | 9/10 | 0.917 | 0.917 | 0.917 |
| typo | 12 | 5/12 | 1.000 | 0.609 | 0.757 |

### Precision & Recall per Gejala

| ID Gejala | Nama | TP | FP | FN | Precision | Recall | F1 |
|---|---|---:|---:|---:|---:|---:|---:|
| `fever` | Demam | 11 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `chills` | Menggigil | 4 | 0 | 1 | 1.000 | 0.800 | 0.889 |
| `sweating` | Berkeringat berlebihan | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `fatigue` | Lemas / tidak enak badan | 4 | 1 | 0 | 0.800 | 1.000 | 0.889 |
| `headache` | Sakit kepala | 5 | 1 | 2 | 0.833 | 0.714 | 0.769 |
| `dizziness` | Pusing berputar / melayang | 4 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `loss_of_balance` | Sulit menjaga keseimbangan | 3 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `stiff_neck` | Leher kaku | 1 | 0 | 1 | 1.000 | 0.500 | 0.667 |
| `cough` | Batuk | 7 | 1 | 3 | 0.875 | 0.700 | 0.778 |
| `phlegm` | Berdahak | 3 | 0 | 1 | 1.000 | 0.750 | 0.857 |
| `rusty_sputum` | Dahak berwarna karat/kecokelatan | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `blood_in_sputum` | Dahak berdarah | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `breathlessness` | Sesak napas | 5 | 0 | 2 | 1.000 | 0.714 | 0.833 |
| `chest_pain` | Nyeri dada | 4 | 0 | 1 | 1.000 | 0.800 | 0.889 |
| `runny_nose` | Pilek / hidung meler | 4 | 0 | 1 | 1.000 | 0.800 | 0.889 |
| `congestion` | Hidung tersumbat / dada penuh lendir | 2 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `continuous_sneezing` | Sering bersin | 4 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `throat_irritation` | Tenggorokan sakit / gatal | 2 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `sinus_pressure` | Rasa tertekan di sekitar hidung/pipi/dahi | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `redness_of_eyes` | Mata merah | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `loss_of_smell` | Penciuman berkurang | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `swelled_lymph_nodes` | Kelenjar getah bening bengkak | 2 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `nausea` | Mual | 7 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `vomiting` | Muntah | 3 | 1 | 1 | 0.750 | 0.750 | 0.750 |
| `diarrhoea` | Diare | 5 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `constipation` | Sembelit | 1 | 0 | 1 | 1.000 | 0.500 | 0.667 |
| `abdominal_pain` | Nyeri perut | 4 | 0 | 2 | 1.000 | 0.667 | 0.800 |
| `acidity` | Asam lambung naik / perih lambung | 3 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `indigestion` | Gangguan pencernaan / begah | 2 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `passage_of_gases` | Sering buang angin | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `ulcers_on_tongue` | Sariawan di lidah | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `loss_of_appetite` | Nafsu makan turun | 2 | 0 | 1 | 1.000 | 0.667 | 0.800 |
| `excessive_hunger` | Sering sangat lapar | 0 | 0 | 1 | 0.000 | 0.000 | 0.000 |
| `dehydration` | Tanda dehidrasi | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `sunken_eyes` | Mata cekung | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `polyuria` | Sering buang air kecil | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `weight_loss` | Berat badan turun | 2 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `weight_gain` | Berat badan naik | 0 | 0 | 1 | 0.000 | 0.000 | 0.000 |
| `restlessness` | Gelisah | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `blurred_vision` | Pandangan kabur / terganggu | 0 | 0 | 1 | 0.000 | 0.000 | 0.000 |
| `muscle_pain` | Nyeri otot | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `joint_pain` | Nyeri sendi | 2 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `back_pain` | Nyeri punggung | 0 | 0 | 1 | 0.000 | 0.000 | 0.000 |
| `cold_hands_and_feet` | Tangan/kaki dingin | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `swollen_extremities` | Tangan/kaki bengkak | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `puffy_face` | Wajah/mata sembap | 0 | 0 | 1 | 0.000 | 0.000 | 0.000 |
| `enlarged_thyroid` | Benjolan di leher depan (tiroid) | 0 | 0 | 1 | 0.000 | 0.000 | 0.000 |
| `brittle_nails` | Kuku rapuh | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `abnormal_menstruation` | Haid tidak teratur | 0 | 0 | 1 | 0.000 | 0.000 | 0.000 |
| `depression` | Suasana hati murung | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `irritability` | Mudah marah | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `mood_swings` | Suasana hati berubah-ubah | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `itching` | Gatal pada kulit | 6 | 0 | 1 | 1.000 | 0.857 | 0.923 |
| `skin_rash` | Ruam kulit | 2 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `red_spots` | Bintik merah di tubuh | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `dischromic_patches` | Bercak kulit berubah warna | 0 | 0 | 1 | 0.000 | 0.000 | 0.000 |
| `blister` | Lepuh | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `yellow_crust` | Keropeng/cairan kekuningan | 1 | 1 | 0 | 0.500 | 1.000 | 0.667 |
| `sore_around_nose` | Luka merah di sekitar hidung | 0 | 0 | 1 | 0.000 | 0.000 | 0.000 |
| `pus_pimples` | Jerawat bernanah | 2 | 1 | 0 | 0.667 | 1.000 | 0.800 |
| `blackheads` | Komedo | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `scarring` | Bekas luka pada kulit | 1 | 0 | 1 | 1.000 | 0.500 | 0.667 |
| `skin_peeling` | Kulit mengelupas | 1 | 0 | 1 | 1.000 | 0.500 | 0.667 |
| `silver_scales` | Sisik keperakan | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `nail_dents` | Lekukan kecil pada kuku | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `inflamed_nails` | Kuku/sekitar kuku meradang | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `yellow_eyes` | Mata menguning | 3 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `yellow_skin` | Kulit menguning | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| `dark_urine` | Urine berwarna gelap | 2 | 0 | 0 | 1.000 | 1.000 | 1.000 |

