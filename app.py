
@st.cache_data(ttl=300)
def load():
    import psycopg2

    url = st.secrets["SUPABASE_DB_URL"]

    conn = psycopg2.connect(url, connect_timeout=15)

    try:
        def q(sql):
            with conn.cursor() as cur:
                cur.execute(sql)
                return pd.DataFrame(
                    cur.fetchall(),
                    columns=[d[0] for d in cur.description]
                )

        fact = q("SELECT * FROM public.fact_events")
        runs = q("""
            SELECT * FROM public.pipeline_runs
            ORDER BY run_at DESC
        """)

        return fact, runs, "db"

    finally:
        conn.close()
