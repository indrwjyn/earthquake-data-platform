
import streamlit as st
import psycopg2
import pandas as pd

st.set_page_config(page_title="Tes Supabase")
st.title("Pengujian Koneksi Supabase")

# 1. Periksa apakah Secrets terbaca
st.write("Memeriksa Secrets...")

if "SUPABASE_DB_URL" not in st.secrets:
    st.error("SUPABASE_DB_URL TIDAK DITEMUKAN!")
    st.stop()

st.success("SUPABASE_DB_URL berhasil ditemukan!")

# 2. Uji koneksi database
conn = None

try:
    url = st.secrets["SUPABASE_DB_URL"]

    conn = psycopg2.connect(
        url,
        sslmode="require",
        connect_timeout=15
    )

    st.success("Koneksi PostgreSQL berhasil!")

    # 3. Periksa tabel fact_events
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM public.fact_events")
        total_gempa = cur.fetchone()[0]

        st.success("Tabel fact_events berhasil dibaca!")
        st.metric("Total Data Gempa", total_gempa)

        cur.execute("SELECT * FROM public.fact_events LIMIT 5")
        rows = cur.fetchall()
        columns = [desc[0] for desc in cur.description]

        df = pd.DataFrame(rows, columns=columns)

        st.subheader("Contoh Data dari Supabase")
        st.dataframe(df, use_container_width=True)

except Exception as e:
    st.error("Koneksi atau pembacaan database gagal!")
    st.exception(e)

finally:
    if conn is not None:
        conn.close()
