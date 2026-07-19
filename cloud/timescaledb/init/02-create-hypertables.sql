-- Industrial IoT - TimescaleDB Hypertables
-- This script creates hypertables for time-series data

-- Connect to the iiot database
\c iiot

-- Set schema
SET search_path TO iiot;

-- Create asset_metrics hypertable
-- This table stores time-series data for all assets
CREATE TABLE IF NOT EXISTS asset_metrics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    asset_id UUID NOT NULL,
    metric_name VARCHAR(255) NOT NULL,
    value DOUBLE PRECISION NOT NULL,
    unit VARCHAR(50),
    metadata JSONB,
    timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Convert to hypertable
SELECT create_hypertable(
    'iiot.asset_metrics',
    'timestamp',
    chunk_time_interval => INTERVAL '1 day',
    if_not_exists => TRUE
);

-- Create indexes for asset_metrics
CREATE INDEX IF NOT EXISTS idx_asset_metrics_asset_id ON iiot.asset_metrics(asset_id);
CREATE INDEX IF NOT EXISTS idx_asset_metrics_metric_name ON iiot.asset_metrics(metric_name);
CREATE INDEX IF NOT EXISTS idx_asset_metrics_timestamp ON iiot.asset_metrics(timestamp);
CREATE INDEX IF NOT EXISTS idx_asset_metrics_asset_metric ON iiot.asset_metrics(asset_id, metric_name);

-- Create asset_health hypertable
-- This table stores health status history for assets
CREATE TABLE IF NOT EXISTS asset_health (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    asset_id UUID NOT NULL,
    status VARCHAR(50) NOT NULL,
    score DOUBLE PRECISION NOT NULL,
    metrics JSONB,
    alerts JSONB DEFAULT '[]',
    recommendations JSONB DEFAULT '[]',
    timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Convert to hypertable
SELECT create_hypertable(
    'iiot.asset_health',
    'timestamp',
    chunk_time_interval => INTERVAL '7 days',
    if_not_exists => TRUE
);

-- Create indexes for asset_health
CREATE INDEX IF NOT EXISTS idx_asset_health_asset_id ON iiot.asset_health(asset_id);
CREATE INDEX IF NOT EXISTS idx_asset_health_status ON iiot.asset_health(status);
CREATE INDEX IF NOT EXISTS idx_asset_health_timestamp ON iiot.asset_health(timestamp);

-- Create asset_events hypertable
-- This table stores events related to assets (start, stop, errors, etc.)
CREATE TABLE IF NOT EXISTS asset_events (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    asset_id UUID NOT NULL,
    event_type VARCHAR(100) NOT NULL,
    severity VARCHAR(50) DEFAULT 'info',
    message TEXT,
    details JSONB,
    timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Convert to hypertable
SELECT create_hypertable(
    'iiot.asset_events',
    'timestamp',
    chunk_time_interval => INTERVAL '1 day',
    if_not_exists => TRUE
);

-- Create indexes for asset_events
CREATE INDEX IF NOT EXISTS idx_asset_events_asset_id ON iiot.asset_events(asset_id);
CREATE INDEX IF NOT EXISTS idx_asset_events_type ON iiot.asset_events(event_type);
CREATE INDEX IF NOT EXISTS idx_asset_events_severity ON iiot.asset_events(severity);
CREATE INDEX IF NOT EXISTS idx_asset_events_timestamp ON iiot.asset_events(timestamp);

-- Create retention policies
-- Keep asset_metrics for 2 years
SELECT add_retention_policy('asset_metrics', INTERVAL '2 years');

-- Keep asset_health for 1 year
SELECT add_retention_policy('asset_health', INTERVAL '1 year');

-- Keep asset_events for 6 months
SELECT add_retention_policy('asset_events', INTERVAL '6 months');

-- Create continuous aggregates for common queries
-- Daily aggregates for asset_metrics
CREATE MATERIALIZED VIEW IF NOT EXISTS asset_metrics_daily
WITH (timescaledb.continuous) AS
SELECT 
    asset_id,
    metric_name,
    time_bucket('1 day', timestamp) AS bucket,
    avg(value) as avg_value,
    max(value) as max_value,
    min(value) as min_value,
    count(*) as count
FROM iiot.asset_metrics
GROUP BY asset_id, metric_name, bucket;

-- Refresh policy for continuous aggregate
SELECT add_continuous_aggregate_policy('asset_metrics_daily',
    start_offset => INTERVAL '1 day',
    end_offset => INTERVAL '1 day',
    schedule_interval => INTERVAL '1 hour');

-- Grant permissions
GRANT ALL PRIVILEGES ON SCHEMA iiot TO postgres;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA iiot TO postgres;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA iiot TO postgres;
