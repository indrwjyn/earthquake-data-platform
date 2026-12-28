import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Dashboard Gempa", layout="wide")

st.title("DEBUG SUPABASE")

st.write("Memeriksa konfigurasi Secrets...")

try:
    url = st.secrets["SUPABASE_DB_URL"]

    st.success("SUPABASE_DB_URL ditemukan!")

    st.write("Panjang connection string:", len(url))

except Exception as e:
    st.error("Secrets tidak ditemukan!")
    st.code(str(e))

@st.cache_data(ttl=300)
def load():
    """Mengambil data dari Supabase atau menggunakan data dummy."""

    try:
        url = st.secrets["SUPABASE_DB_URL"]
    except (KeyError, FileNotFoundError):
        return (
            pd.read_csv("data/sample_fact_events.csv"),
            pd.DataFrame(),
            "dummy"
        )

    import psycopg2

    conn = None

    try:
        conn = psycopg2.connect(
            url,
            sslmode="require",
            connect_timeout=15
        )

        def q(sql):
            with conn.cursor() as cur:
                cur.execute(sql)
                return pd.DataFrame(
                    cur.fetchall(),
                    columns=[d[0] for d in cur.description]
                )

        fact = q("SELECT * FROM public.fact_events")

        runs = q("""
            SELECT *
            FROM public.pipeline_runs
            ORDER BY run_at DESC
        """)

        return fact, runs, "db"

    except Exception as e:
        st.error(f"Koneksi Supabase gagal: {e}")
        return pd.DataFrame(), pd.DataFrame(), "error"

    finally:
        if conn is not None:
            conn.close()


# Memanggil fungsi load()
df, runs, sumber = load()


# Memeriksa status koneksi
if sumber == "error":
    st.error("Dashboard gagal mengambil data dari Supabase.")
    st.stop()

elif sumber == "dummy":
    st.warning("Dashboard sedang menggunakan DATA DUMMY.")

else:
    st.success("Berhasil terhubung ke Supabase!")


# Memeriksa ketersediaan data
if df.empty:
    st.info("Belum ada data gempa.")
    st.stop()


# Melanjutkan proses dashboard
df["event_time_utc"] = pd.to_datetime(
    df["event_time_utc"],
    utc=True
)

st.title("Dashboard Gempa Bumi")
st.caption("Semua waktu dalam UTC")

# Lanjutkan kode filter, grafik, peta, data,
# dan riwayat run dari kode dashboard sebelumnya.
