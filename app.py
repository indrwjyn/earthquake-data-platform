import pandas as pd, plotly.express as px, streamlit as st

st.set_page_config(page_title="Dashboard Gempa", layout="wide")

@st.cache_data(ttl=300)
def load():
    """Mengembalikan (fact, riwayat run, sumber). Sumber: 'db' atau 'dummy'."""
    try:
        url = st.secrets["SUPABASE_DB_URL"]
    except (KeyError, FileNotFoundError):
        # Hanya dipakai kalau secret memang belum diisi. Error koneksi TIDAK ditangkap di sini.
        return pd.read_csv("data/sample_fact_events.csv"), pd.DataFrame(), "dummy"
    import psycopg2
    conn = psycopg2.connect(url)
    try:
        def q(sql):
            with conn.cursor() as cur:
                cur.execute(sql)
                return pd.DataFrame(cur.fetchall(), columns=[d[0] for d in cur.description])
        return (q("select * from fact_events"),
                q("select * from pipeline_runs order by run_at desc"),
                "db")
    finally:
        conn.close()

df, runs, sumber = load()
st.title("Dashboard Gempa Bumi")
st.caption("Semua waktu dalam UTC")
if sumber == "dummy":
    st.warning("Memakai DATA DUMMY: secret DB_URL belum diisi di Settings → Secrets.")
if df.empty:
    st.info("Belum ada data")
    st.stop()
df["event_time_utc"] = pd.to_datetime(df["event_time_utc"], utc=True)

# Filter
s = st.sidebar
s.header("Filter")
lo, hi = df.event_time_utc.min().date(), df.event_time_utc.max().date()
dates = s.date_input("Tanggal (UTC)", (lo, hi), lo, hi)
f = df.copy()
if len(dates) == 2:
    f = f[f.event_time_utc.dt.date.between(*dates)]
labels = {"region": "Wilayah", "magnitude_category": "Kategori magnitudo",
          "depth_category": "Kategori kedalaman", "alert": "Level alert (risiko)",
          "event_type": "Jenis kejadian", "tsunami": "Penanda tsunami (0/1)"}
for col, label in labels.items():
    pick = s.multiselect(label, sorted(df[col].dropna().unique()))
    if pick:
        f = f[f[col].isin(pick)]
for col, label in {"magnitude": "Magnitudo", "depth_km": "Kedalaman (km)"}.items():
    a, b = float(df[col].min()), float(df[col].max())
    if a < b:
        x, y = s.slider(label, a, b, (a, b))
        f = f[f[col].between(x, y)]

# Ringkasan angka
a, b, c, d = st.columns(4)
a.metric("Hasil filter", len(f))
b.metric("Total database", len(df))
c.metric("Magnitudo maks", "-" if f.empty else f"{f.magnitude.max():.1f}")
d.metric("Rata-rata kedalaman", "-" if f.empty else f"{f.depth_km.mean():.0f} km")

ringkasan, peta, data, riwayat = st.tabs(["Ringkasan", "Peta", "Data", "Riwayat run"])

if f.empty:
    for tab in (ringkasan, peta, data):
        tab.info("Tidak ada data untuk filter ini. Longgarkan filter di sidebar.")
else:
    with ringkasan:
        harian = f.groupby(f.event_time_utc.dt.date).size().rename_axis("Tanggal").reset_index(name="Jumlah")
        st.plotly_chart(px.line(harian, x="Tanggal", y="Jumlah", markers=True, title="Tren harian"))
        l, r = st.columns(2)
        l.plotly_chart(px.histogram(f, x="magnitude", title="Sebaran magnitudo",
                                    labels={"magnitude": "Magnitudo"}).update_yaxes(title="Jumlah"))
        r.plotly_chart(px.histogram(f, x="depth_km", title="Sebaran kedalaman",
                                    labels={"depth_km": "Kedalaman (km)"}).update_yaxes(title="Jumlah"))
        top = f.region.value_counts().head(10).rename_axis("Wilayah").reset_index(name="Jumlah")
        st.plotly_chart(px.bar(top, x="Jumlah", y="Wilayah", orientation="h", title="10 wilayah teratas")
                        .update_yaxes(autorange="reversed"))
    with peta:
        fig = px.scatter_geo(f, lat="latitude", lon="longitude", color="magnitude", hover_name="place",
                             hover_data=["depth_km", "event_time_utc"],
                             color_continuous_scale="YlOrRd", projection="natural earth",
                             title="Lokasi gempa")
        st.plotly_chart(fig.update_layout(height=600))
    with data:
        term = st.text_input("Cari lokasi")
        hasil = f[f.place.str.contains(term, case=False, na=False, regex=False)] if term else f
        hasil = hasil.sort_values("event_time_utc", ascending=False)
        st.dataframe(hasil, hide_index=True)
        st.download_button("Unduh CSV", hasil.to_csv(index=False), "gempa_terfilter.csv", "text/csv")

with riwayat:
    if runs.empty:
        st.info("Belum ada riwayat run")
    else:
        st.dataframe(runs.astype({"run_id": str}), hide_index=True)
