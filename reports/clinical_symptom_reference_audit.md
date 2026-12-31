# Audit Referensi Gejala Klinis CekSehat (v1)

Tanggal: 30 Desember 2026  
Cakupan: 20 label penyakit pada `app/diseases.py`  
Tujuan: memeriksa apakah kelompok gejala dan fitur model sejalan dengan referensi kesehatan publik. Dokumen ini bukan validasi klinis dan tidak menambahkan data ke dataset.

## Prinsip audit

- Gejala pada referensi tidak berarti gejala tersebut wajib muncul pada setiap pasien.
- Gejala umum yang tumpang tindih tidak boleh dianggap sebagai pembeda kuat.
- Gejala tanda bahaya harus dipakai untuk eskalasi keselamatan, bukan sekadar menaikkan skor prediksi.
- Diagnosis hipertensi, diabetes, malaria, tifoid, TB, dan beberapa kondisi lain memerlukan pemeriksaan klinis/laboratorium; gejala saja tidak cukup.
- Fitur yang tidak ada di model dicatat sebagai celah, bukan dibuat seolah-olah sudah tersedia.

## Matriks referensi 20 penyakit

| Label dataset | Gejala yang didukung referensi | Celah / catatan untuk dataset dan skrining |
|---|---|---|
| Bronchial Asthma | Batuk, sesak napas, mengi, dada terasa ketat; gejala dapat dipicu aktivitas dan bervariasi. | Fitur model belum memiliki mengi/wheezing, pola episodik, pemicu aktivitas, atau riwayat asma. Jangan menyamakan semua batuk/sesak dengan asma. |
| Common Cold | Hidung meler, hidung tersumbat, bersin; dapat disertai sakit tenggorokan, batuk, sakit kepala. | Fitur saat ini cukup dekat, tetapi gejala-gejala ini juga tumpang tindih dengan kondisi pernapasan lain. |
| Pneumonia | Batuk, demam, menggigil, sesak, dahak, nyeri dada, lelah. | Dahak berwarna karat bukan syarat umum pneumonia. Perlu menekankan sesak/nyeri dada dan pemeriksaan tenaga kesehatan; diagnosis dapat memerlukan pemeriksaan fisik dan rontgen. |
| Tuberculosis | Batuk ≥3 minggu, nyeri dada, dahak/darah, lelah, berat badan turun, nafsu makan turun, demam, keringat malam. | Model tidak membedakan keringat malam dari berkeringat umum dan tidak menanyakan durasi batuk. Perlu pertanyaan durasi dan riwayat paparan; gejala perlu ditindaklanjuti dengan tes TB. |
| GERD | Heartburn/rasa terbakar di dada atau ulu hati akibat refluks. | Fitur `acidity` menangkap sebagian konsep, tetapi regurgitasi asam/makanan, hubungan dengan makan/berbaring, dan kesulitan menelan belum terwakili jelas. Nyeri dada tidak boleh otomatis dianggap GERD. |
| Gastroenteritis | Diare dan muntah; dapat menyebabkan dehidrasi. | Model perlu mengumpulkan durasi, frekuensi BAB/muntah, kemampuan minum, dan tanda dehidrasi. Mual saja tidak cukup membedakan. |
| Peptic ulcer diseae | Nyeri/perih ulu hati atau perut atas; dapat disertai mual/muntah. Sebagian kasus mengalami perdarahan. | Hubungan nyeri dengan makan/waktu malam, tinja hitam, dan muntah darah belum terwakili memadai. Tanda perdarahan perlu jalur keselamatan tersendiri. |
| Dengue | Demam tinggi, sakit kepala, nyeri belakang mata, nyeri otot/sendi, mual/muntah, ruam, pembengkakan kelenjar. | Gejala-gejala ini tumpang tindih dengan malaria/tifoid. Tanda bahaya dengue (nyeri perut berat, muntah terus, perdarahan, napas cepat, sangat lemas) harus menjadi eskalasi, bukan fitur pembeda biasa. |
| Malaria | Gejala awal yang umum: demam, menggigil, sakit kepala; gejala tidak spesifik. | Perlu konteks perjalanan/tinggal di daerah endemis dan tes darah. Jangan membedakan malaria hanya dari demam, menggigil, atau berkeringat. |
| Typhoid | Demam berkepanjangan, lelah, sakit kepala, mual, nyeri perut, konstipasi atau diare; kadang ruam. | Model belum menanyakan durasi demam atau paparan makanan/air berisiko. Konfirmasi memerlukan pemeriksaan medis/laboratorium. |
| Chicken pox | Ruam gatal yang berkembang menjadi lepuh berisi cairan lalu keropeng; dapat diawali demam, lelah, nafsu makan turun, sakit kepala. | Fitur lepuh/ruam/gatal ada, tetapi bentuk ruam bertahap dan riwayat kontak belum terwakili. |
| hepatitis A | Lelah, demam, nyeri sendi, nafsu makan turun, mual, nyeri perut, urine gelap, kulit/mata kuning; dapat diare. | Fitur utama relatif terwakili. Jaundice/urine gelap memerlukan tindak lanjut medis dan bukan diagnosis mandiri. |
| Acne | Komedo putih/hitam, jerawat meradang, papul/nodul/kista. | Fitur komedo dan jerawat bernanah ada, tetapi jenis lesi, lokasi, dan tingkat keparahan belum terwakili. Bekas luka bukan gejala utama untuk skrining awal. |
| Psoriasis | Plak merah tebal bersisik keperakan, kulit gatal/kering; dapat disertai nyeri sendi dan perubahan kuku. | Fitur sisik keperakan, ruam, gatal, nyeri sendi, dan lekukan kuku tersedia; perlu memperjelas lokasi dan bentuk plak. |
| Impetigo | Luka/lepuh yang dapat pecah, mengeluarkan cairan, lalu membentuk keropeng kuning seperti madu. | Fitur lepuh dan keropeng kuning tersedia. Lokasi, penyebaran, dan cairan/oozing belum dipisahkan. |
| Fungal infection | Infeksi jamur kulit dapat menyebabkan ruam bersisik, gatal, mengelupas; bentuk/lokasi tergantung jenis tinea. | Fitur umum ada, tetapi pola melingkar dengan tepi aktif dan lokasi tubuh belum terwakili. Jangan menganggap semua gatal/ruam sebagai jamur. |
| Diabetes | Sering buang air kecil, haus/lapar meningkat, berat badan turun tanpa sebab, lelah, penglihatan kabur. | Fitur haus meningkat belum tersedia. Gejala tidak cukup untuk memastikan diabetes; perlu pemeriksaan gula darah. |
| Hypertension | Sering tidak menimbulkan gejala; diagnosis berdasarkan pengukuran tekanan darah berulang. | Ini celah konseptual besar: prediksi hipertensi dari gejala chatbot tidak dapat diandalkan. Perlu pengukuran tekanan darah; pertimbangkan membatasi hasil menjadi edukasi/anjuran cek tekanan darah, bukan prediksi berbasis gejala. |
| Hypothyroidism | Lelah, mudah kedinginan, konstipasi, berat badan naik, nyeri otot/sendi, kulit kering, murung, kuku rapuh, wajah sembap. | Sebagian besar fitur tersedia; kulit kering dan intoleransi dingin belum terwakili dengan tepat. Konfirmasi membutuhkan tes hormon tiroid. |
| Migraine | Nyeri kepala berdenyut, sering satu sisi; dapat disertai mual/muntah serta sensitif cahaya/suara atau gangguan visual. | Model belum membedakan sakit kepala satu sisi/berdenyut, durasi serangan, sensitivitas cahaya/suara, dan aura. |

## Referensi utama

1. MedlinePlus — Asthma: https://medlineplus.gov/ency/article/000141.htm
2. MedlinePlus — Common cold: https://medlineplus.gov/ency/article/000678.htm
3. MedlinePlus — Pneumonia: https://medlineplus.gov/ency/article/000145.htm
4. CDC — Tuberculosis signs and symptoms: https://www.cdc.gov/tb/signs-symptoms/index.html
5. MedlinePlus — GERD: https://medlineplus.gov/ency/article/000265.htm
6. MedlinePlus — Gastroenteritis: https://medlineplus.gov/gastroenteritis.html
7. MedlinePlus — Peptic ulcer: https://medlineplus.gov/pepticulcer.html
8. WHO — Dengue and severe dengue: https://www.who.int/news-room/fact-sheets/detail/dengue-and-severe-dengue
9. WHO — Malaria: https://www.who.int/news-room/fact-sheets/detail/malaria
10. WHO — Typhoid: https://www.who.int/news-room/fact-sheets/detail/typhoid
11. CDC — Chickenpox symptoms: https://www.cdc.gov/chickenpox/signs-symptoms/index.html
12. CDC — Hepatitis A symptoms: https://www.cdc.gov/hepatitis-a/signs-symptoms/index.html
13. MedlinePlus — Acne: https://medlineplus.gov/ency/article/000873.htm
14. MedlinePlus — Psoriasis: https://medlineplus.gov/ency/article/000434.htm
15. MedlinePlus — Impetigo: https://medlineplus.gov/ency/article/000860.htm
16. MedlinePlus — Ringworm of the body: https://medlineplus.gov/ency/article/000877.htm
17. CDC — Diabetes symptoms: https://www.cdc.gov/diabetes/signs-symptoms/index.html
18. MedlinePlus — High blood pressure: https://medlineplus.gov/ency/article/000468.htm
19. MedlinePlus — Hypothyroidism: https://medlineplus.gov/ency/article/000353.htm
20. MedlinePlus — Migraine: https://medlineplus.gov/ency/article/000709.htm

## Keputusan sementara

1. Belum ada perubahan pada CSV, fitur model, bobot, atau algoritma.
2. Prioritas celah fitur: mengi/pemicu asma; durasi batuk dan keringat malam TB; haus pada diabetes; pengukuran tekanan darah untuk hipertensi; gejala khas migrain; tanda bahaya perdarahan/dehidrasi.
3. Prioritas desain pertanyaan: durasi, frekuensi, tingkat keparahan, konteks paparan, dan tanda bahaya.
4. Setelah pemetaan ini, tahap berikutnya adalah mencocokkan setiap fitur dengan distribusi aktual pada 20 label dan memutuskan apakah fitur perlu ditambah, diubah, atau dikeluarkan.
5. Semua penambahan contoh harus memiliki sumber/provenance dan ditandai sebagai data asli, data publik tambahan, atau data sintetis terkontrol. Data sintetis tidak boleh menjadi pengganti validasi klinis.

## Batasan

Referensi ini merangkum gejala umum dari sumber publik, bukan pedoman diagnosis lengkap. Isi perlu ditinjau tenaga medis sebelum digunakan pada pengguna nyata. CekSehat adalah proyek skrining akademik, bukan alat diagnosis.
