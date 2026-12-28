-- Membuat tabel fact_events
CREATE TABLE fact_events (
  event_id TEXT PRIMARY KEY,
  event_time_utc TIMESTAMPTZ NOT NULL,
  event_date DATE,
  event_hour INT,
  day_of_week TEXT,
  magnitude DOUBLE PRECISION,
  magnitude_category TEXT,
  depth_km DOUBLE PRECISION,
  depth_category TEXT,
  latitude DOUBLE PRECISION,
  longitude DOUBLE PRECISION,
  place TEXT,
  region TEXT,
  tsunami INT,
  alert TEXT,
  significance INT,
  event_type TEXT
);

-- Membuat tabel pipeline_runs
CREATE TABLE pipeline_runs (
  run_id UUID PRIMARY KEY,
  window_start_utc TIMESTAMPTZ,
  window_end_utc TIMESTAMPTZ,
  raw_count INT,
  clean_count INT,
  rejected_count INT,
  execution_duration_sec DOUBLE PRECISION,
  status TEXT,
  run_at TIMESTAMPTZ DEFAULT NOW()
);

-- Membuat tabel summary
CREATE TABLE summary_magnitude (
  magnitude_category TEXT PRIMARY KEY,
  total BIGINT
);

CREATE TABLE summary_depth (
  depth_category TEXT PRIMARY KEY,
  total BIGINT
);

CREATE TABLE summary_hourly (
  event_date DATE,
  event_hour INT,
  total BIGINT,
  PRIMARY KEY (event_date, event_hour)
);

CREATE TABLE summary_region (
  region TEXT PRIMARY KEY,
  total BIGINT
);

-- Mengaktifkan Row Level Security (RLS)
ALTER TABLE fact_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE pipeline_runs ENABLE ROW LEVEL SECURITY;
ALTER TABLE summary_magnitude ENABLE ROW LEVEL SECURITY;
ALTER TABLE summary_depth ENABLE ROW LEVEL SECURITY;
ALTER TABLE summary_hourly ENABLE ROW LEVEL SECURITY;
ALTER TABLE summary_region ENABLE ROW LEVEL SECURITY;
