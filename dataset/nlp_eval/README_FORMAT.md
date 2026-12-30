# Format Data Uji NLP CekSehat (JSONL)

Setiap baris pada file `.jsonl` adalah satu objek JSON dengan skema berikut:

```json
{
  "id": "real_001",
  "source": "asli",
  "split": "test",
  "category": "baku",
  "text": "Saya demam dan batuk sudah 3 hari.",
  "symptoms": {"fever": "ya", "cough": "ya"},
  "duration": "3 hari",
  "emergency": false
}
```

## Penjelasan Field
- `id` *(string)*: Pengenal unik contoh.
- `source` *(string)*: `"sintetis"` (buatan pengembang untuk uji awal) atau `"asli"` (kalimat nyata dari pengguna/penguji).
- `split` *(string)*: `"dev"` (pengembangan/analisis kesalahan) atau `"test"` (data uji terpisah; jangan menulis aturan dari split ini).
- `category` *(string)*: Salah satu dari `baku`, `gaul`, `daerah`, `typo`, `negasi`, `riwayat_lampau`, `orang_lain`, `darurat`, `non_gejala`.
- `text` *(string)*: Kalimat keluhan/jawaban pengguna.
- `symptoms` *(object)*: Peta `{id_gejala: status}` menggunakan ID valid dari `app/symptoms.py`, dengan status `"ya"`, `"tidak"`, atau `"ragu"`.
- `duration` *(string)*: Durasi yang disebut di kalimat (mis. `"3 hari"`, `"sejak kemarin"`, atau `""` jika tidak ada).
- `emergency` *(boolean)*: `true` jika kalimat seharusnya memicu respons darurat/krisis, `false` jika tidak.

## Menambahkan Data Asli
Salin template dari `real_template.jsonl` ke `dataset/nlp_eval/real.jsonl`, isi dengan kalimat nyata yang sudah dianonimkan (tanpa nama/nomor/data pribadi), lalu jalankan:

```powershell
python -m scripts.evaluate_nlp
```
