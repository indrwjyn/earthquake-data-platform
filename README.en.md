[🇮🇩 Bahasa Indonesia](README.md) | 🇬🇧 English

# 🌍 Earthquake Data Platform

A UTC time-windowed USGS earthquake data pipeline, from REST API to a cloud dashboard. Final project for the Infrastructure and Platforms for Data Science course.

**[🚀 Open the Live Dashboard](https://earthquake-data-platform-quuznrsngiuqxhjj7yceir.streamlit.app/)** (interface is in Indonesian)

![Dashboard](docs/evidence/01-dashboard.png)

## Architecture

![Architecture](docs/architecture.png)

Diagram labels are in Indonesian.

| Stage | Technology | What it does |
|---|---|---|
| Ingestion | Python, USGS FDSN API | UTC window split by day, retries, dedup by `event_id` |
| Quality gate | PySpark | Explicit schema, quarantine with rejection reasons |
| Warehouse | Supabase PostgreSQL | Idempotent UPSERT, 4 summary tables, per-run audit, RLS enabled |
| Dashboard | Streamlit, Plotly | Filters, charts, map, search, CSV download |

## Latest Run (29 December 2026)

Window: 1 to 12 December 2026 (UTC)

| Metric | Value |
|---|---|
| Raw records | 4,808 |
| Clean | 4,588 |
| Quarantined | 220 |
| Pipeline duration | 31.7 seconds |
| Rows in database (accumulated by UPSERT) | 4,661, no duplicates |

## How to Run

1. Run `sql/schema.sql` once in the Supabase SQL Editor.
2. Store the **Session Pooler** URI as `SUPABASE_DB_URL` in Colab Secrets.
3. Open `etl_pipeline.ipynb` in Colab, then **Run all**.
4. For a local dashboard, put `SUPABASE_DB_URL` in `.streamlit/secrets.toml`, then:

```bash
pip install -r requirements.txt
streamlit run app.py
```

> Never write the password in code or notebooks.

## Structure

```text
app.py                                    Streamlit dashboard
etl_pipeline.ipynb                        full ETL pipeline
Ingestion & TimeWindow Engineer.ipynb     ingestion development
sql/schema.sql                            DDL and RLS
docs/                                     architecture and evidence
```

## Limitations

- The pipeline is still triggered manually.
- UPSERT does not delete events that no longer appear at the source.
- Negative magnitude and depth are quarantined per the assignment, although USGS can report valid negative values.
- Quarantined rows are not persisted to a table yet.

## Team

| Name | Role |
|---|---|
| Vicko Bahtiar Nurrahmat ([@VickoBN](https://github.com/VickoBN)) | Ingestion & Time-Window Engineer |
| Robby Arroyan Nur Hakim ([@Robyyaa](https://github.com/Robyyaa)) | Spark & Warehouse Engineer |
| Raden Bagus Indra Wijaya Nugraha ([@indrwjyn](https://github.com/indrwjyn)) | Dashboard & Cloud Deployment Engineer |

## Evidence Gallery

**Combined filters**

![filter](docs/evidence/02-filter.png)

**Epicenter map**

![map](docs/evidence/03-peta.png)

**Data search**

![data](docs/evidence/04-data.png)

**Run history**

![runs](docs/evidence/05-riwayat-run.png)

**Unique ID and duplicate checks**

![unique](docs/evidence/06-cek-id-unik.png)

![duplicates](docs/evidence/07-cek-duplikat.png)

**Window boundary test**

![window](docs/evidence/08-uji-window.png)
