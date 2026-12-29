🇮🇩 Bahasa Indonesia | [🇬🇧 English](README.en.md)

# 🌍 Earthquake Data Platform

Pipeline data gempa USGS berbasis time window UTC, dari REST API sampai dashboard di cloud. Proyek akhir mata kuliah Infrastruktur dan Platform Sains Data.

**[🚀 Buka Dashboard Live](https://earthquake-data-platform-quuznrsngiuqxhjj7yceir.streamlit.app/)** (antarmuka berbahasa Indonesia)

![Dashboard](docs/evidence/01-dashboard.png)

## Arsitektur

![Arsitektur](docs/architecture.png)

Label pada diagram berbahasa Indonesia.

| Tahap | Teknologi | Yang dilakukan |
|---|---|---|
| Ingestion | Python, USGS FDSN API | Window UTC dipotong per hari, retry, dedup berdasarkan `event_id` |
| Quality gate | PySpark | Skema eksplisit, karantina dengan alasan penolakan |
| Warehouse | Supabase PostgreSQL | UPSERT idempoten, 4 tabel ringkasan, audit tiap run, RLS aktif |
| Dashboard | Streamlit, Plotly | Filter, grafik, peta, pencarian, unduh CSV |

## Hasil Run Terakhir (29 Desember 2026)

Window: 1 sampai 12 Desember 2026 (UTC)

| Metrik | Nilai |
|---|---|
| Record mentah | 4.808 |
| Bersih | 4.588 |
| Dikarantina | 220 |
| Durasi pipeline | 31,7 detik |
| Total di database (akumulasi UPSERT) | 4.661, tanpa duplikat |

## Cara Menjalankan

1. Jalankan `sql/schema.sql` sekali di Supabase SQL Editor.
2. Simpan URI **Session Pooler** sebagai `SUPABASE_DB_URL` di Colab Secrets.
3. Buka `etl_pipeline.ipynb` di Colab, lalu **Run all**.
4. Untuk dashboard lokal, isi `.streamlit/secrets.toml` dengan `SUPABASE_DB_URL`, lalu:

```bash
pip install -r requirements.txt
streamlit run app.py
```

> Jangan pernah menulis password di kode atau notebook.

## Struktur

```text
app.py                                    dashboard Streamlit
etl_pipeline.ipynb                        pipeline ETL lengkap
Ingestion & TimeWindow Engineer.ipynb     pengembangan ingestion
sql/schema.sql                            DDL dan RLS
docs/                                     arsitektur dan bukti
```

## Keterbatasan

- Pipeline masih dijalankan manual.
- UPSERT tidak menghapus event yang tidak lagi muncul dari sumber.
- Magnitudo dan kedalaman negatif dikarantina sesuai spesifikasi tugas, walaupun bisa valid menurut USGS.
- Data karantina belum disimpan ke tabel.

## Tim

| Nama | Peran |
|---|---|
| Vicko Bahtiar Nurrahmat ([@VickoBN](https://github.com/VickoBN)) | Ingestion & Time-Window Engineer |
| Robby Arroyan Nur Hakim ([@Robyyaa](https://github.com/Robyyaa)) | Spark & Warehouse Engineer |
| Raden Bagus Indra Wijaya Nugraha ([@indrwjyn](https://github.com/indrwjyn)) | Dashboard & Cloud Deployment Engineer |

## Galeri Bukti

**Filter kombinasi**

![filter](docs/evidence/02-filter.png)

**Peta episentrum**

![map](docs/evidence/03-peta.png)

**Pencarian data**

![data](docs/evidence/04-data.png)

**Riwayat run**

![runs](docs/evidence/05-riwayat-run.png)

**Verifikasi ID unik dan duplikat**

![unique](docs/evidence/06-cek-id-unik.png)

![duplicates](docs/evidence/07-cek-duplikat.png)

**Uji batas window**

![window](docs/evidence/08-uji-window.png)
