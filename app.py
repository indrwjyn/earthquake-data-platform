
import pandas as pd
import streamlit as st
import psycopg2

st.set_page_config(
    page_title="Dashboard Gempa - Debug",
    layout="wide"
)

st.title("DEBUG KONEKSI SUPABASE")
st.write("Memeriksa konfigurasi dan koneksi database...")


# 1. Memeriksa Secrets
try:
    url = st.secrets["SUPABASE_DB_URL"]

    st.success("1. SUPABASE_DB_URL berhasil ditemukan!")
    st.write("Panjang connection string:", len(url))

except Exception as e:
    st.error("1. Secret tidak ditemukan!")
    st.exception(e)
    st.stop()


# 2. Memeriksa koneksi PostgreSQL
conn = None

try:
    conn = psycopg2.connect(
        url,
        sslmode="require",
        connect_timeout=15
    )

    st.success("2. Koneksi PostgreSQL berhasil!")

    # 3. Memeriksa tabel fact_events
    with conn.cursor() as cur:

        cur.execute("""
            SELECT COUNT(*)
            FROM public.fact_events
        """)

        total_gempa = cur.fetchone()[0]

        st.success("3. Tabel fact_events berhasil dibaca!")
        st.metric("Total Data Gempa", total_gempa)

        # 4. Memeriksa tabel pipeline_runs
        cur.execute("""
            SELECT COUNT(*)
            FROM public.pipeline_runs
        """)

        total_runs = cur.fetchone()[0]

        st.success("4. Tabel pipeline_runs berhasil dibaca!")
        st.metric("Total Pipeline Runs", total_runs)

        # 5. Menampilkan sampel data
        cur.execute("""
            SELECT *
            FROM public.fact_events
            LIMIT 5
        """)

        rows = cur.fetchall()
        columns = [desc[0] for desc in cur.description]

        df = pd.DataFrame(rows, columns=columns)

        st.subheader("Contoh Data Gempa dari Supabase")
        st.dataframe(df, use_container_width=True)

except Exception as e:
    st.error("Koneksi atau pembacaan database gagal!")
    st.exception(e)

finally:
    if conn is not None:
        conn.close()

st.divider()
st.caption("Supabase Connection Diagnostic")
