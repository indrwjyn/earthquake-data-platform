
import streamlit as st
import pandas as pd
import psycopg2
import plotly.express as px

st.set_page_config(
    page_title="Dashboard Gempa Bumi",
    layout="wide"
)

st.title("Dashboard Gempa Bumi")
st.caption("Semua waktu dalam UTC")

# KONEKSI SUPABASE
@st.cache_data(ttl=300)
def ambil_data(url):
    conn = psycopg2.connect(url, sslmode="require")

    df = pd.read_sql_query(
        "SELECT * FROM public.fact_events",
        conn
    )

    try:
        runs = pd.read_sql_query(
            "SELECT * FROM public.pipeline_runs ORDER BY run_at DESC",
            conn
        )
    except Exception:
        conn.rollback()
        runs = pd.DataFrame()

    conn.close()
    return df, runs


if "SUPABASE_DB_URL" not in st.secrets:
    st.error("SUPABASE_DB_URL belum ditemukan!")
    st.stop()

try:
    df, runs = ambil_data(st.secrets["SUPABASE_DB_URL"])
except Exception as e:
    st.error("Gagal mengambil data dari Supabase")
    st.exception(e)
    st.stop()

if df.empty:
    st.warning("Data gempa masih kosong.")
    st.stop()

# PERSIAPAN DATA
df["event_time_utc"] = pd.to_datetime(
    df["event_time_utc"], utc=True, errors="coerce"
)
df["event_date"] = pd.to_datetime(
    df["event_date"], errors="coerce"
).dt.date

# SIDEBAR FILTER
st.sidebar.header("Filter")

tanggal = st.sidebar.date_input(
    "Tanggal (UTC)",
    value=(
        df["event_date"].dropna().min(),
        df["event_date"].dropna().max()
    )
)

def filter_pilihan(nama, kolom):
    if kolom not in df.columns:
        return []
    pilihan = sorted(df[kolom].dropna().unique().tolist())
    return st.sidebar.multiselect(nama, pilihan)

wilayah = filter_pilihan("Wilayah", "region")
magnitudo = filter_pilihan("Kategori magnitudo", "magnitude_category")
kedalaman = filter_pilihan("Kategori kedalaman", "depth_category")
alert = filter_pilihan("Level alert", "alert")
jenis = filter_pilihan("Jenis kejadian", "event_type")
tsunami = filter_pilihan("Penanda tsunami", "tsunami")

# TERAPKAN FILTER
data = df.copy()

if len(tanggal) == 2:
    data = data[
        (data["event_date"] >= tanggal[0]) &
        (data["event_date"] <= tanggal[1])
    ]

if wilayah:
    data = data[data["region"].isin(wilayah)]
if magnitudo:
    data = data[data["magnitude_category"].isin(magnitudo)]
if kedalaman:
    data = data[data["depth_category"].isin(kedalaman)]
if alert:
    data = data[data["alert"].isin(alert)]
if jenis:
    data = data[data["event_type"].isin(jenis)]
if tsunami:
    data = data[data["tsunami"].isin(tsunami)]

for label, kolom in [("Magnitudo", "magnitude"), ("Kedalaman (km)", "depth_km")]:
    lo, hi = float(df[kolom].min()), float(df[kolom].max())
    bawah, atas = st.sidebar.slider(label, lo, hi, (lo, hi))
    data = data[data[kolom].between(bawah, atas)]

# KPI
a, b, c, d = st.columns(4)

a.metric("Hasil filter", f"{len(data):,}".replace(",", "."))
b.metric("Total database", f"{len(df):,}".replace(",", "."))

if not data.empty:
    c.metric("Magnitudo maks", round(data["magnitude"].max(), 1))
    d.metric("Rata-rata kedalaman", f"{data['depth_km'].mean():.0f} km")
else:
    c.metric("Magnitudo maks", "-")
    d.metric("Rata-rata kedalaman", "-")

# TAB DASHBOARD
tab1, tab2, tab3, tab4 = st.tabs(
    ["Ringkasan", "Peta", "Data", "Riwayat run"]
)

# RINGKASAN
with tab1:
    st.subheader("Tren harian")

    harian = (
        data.groupby("event_date")
        .size()
        .reset_index(name="Jumlah")
        .sort_values("event_date")
    )

    fig = px.line(
        harian,
        x="event_date",
        y="Jumlah",
        markers=True,
        labels={
            "event_date": "Tanggal (UTC)",
            "Jumlah": "Jumlah"
        }
    )
    st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Distribusi Magnitudo")
        if "magnitude_category" in data.columns:
            grafik = data["magnitude_category"].value_counts().reset_index()
            grafik.columns = ["Kategori", "Jumlah"]
            st.plotly_chart(
                px.bar(grafik, x="Kategori", y="Jumlah"),
                use_container_width=True
            )

    with col2:
        st.subheader("Distribusi Kedalaman")
        if "depth_category" in data.columns:
            grafik = data["depth_category"].value_counts().reset_index()
            grafik.columns = ["Kategori", "Jumlah"]
            st.plotly_chart(
                px.bar(grafik, x="Kategori", y="Jumlah"),
                use_container_width=True
            )

    col3, col4 = st.columns(2)

    with col3:
        st.subheader("10 Wilayah Terbanyak")
        if "region" in data.columns:
            grafik = data["region"].value_counts().head(10).reset_index()
            grafik.columns = ["Wilayah", "Jumlah"]
            st.plotly_chart(
                px.bar(grafik, x="Jumlah", y="Wilayah", orientation="h"),
                use_container_width=True
            )

    with col4:
        st.subheader("Kejadian per Jam")
        if "event_hour" in data.columns:
            grafik = data["event_hour"].value_counts().sort_index().reset_index()
            grafik.columns = ["Jam", "Jumlah"]
            st.plotly_chart(
                px.bar(grafik, x="Jam", y="Jumlah"),
                use_container_width=True
            )

# PETA
with tab2:
    st.subheader("Peta Persebaran Gempa")

    peta = data.dropna(subset=["latitude", "longitude"])

    if not peta.empty:
        fig = px.scatter_geo(
            peta,
            lat="latitude",
            lon="longitude",
            color="magnitude",
            size="magnitude",
            hover_name="place" if "place" in peta.columns else None,
            projection="natural earth"
        )
        fig.update_geos(fitbounds="locations")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Koordinat gempa tidak tersedia.")

# DATA
with tab3:
    st.subheader("Data Gempa")
    cari = st.text_input("Cari lokasi")
    tabel = data[data["place"].str.contains(cari, case=False, na=False, regex=False)] if cari else data
    st.dataframe(tabel, use_container_width=True)
    st.download_button(
        "Download CSV",
        data=tabel.to_csv(index=False).encode("utf-8-sig"),
        file_name="data_gempa.csv",
        mime="text/csv"
    )
    
# RIWAYAT PIPELINE
with tab4:
    st.subheader("Riwayat Pipeline Run")

    if runs.empty:
        st.info("Belum ada riwayat pipeline.")
    else:
        st.dataframe(runs, use_container_width=True)

st.divider()
st.caption("Sumber data: Supabase PostgreSQL")
