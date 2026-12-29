CREATE SCHEMA IF NOT EXISTS core;
CREATE SCHEMA IF NOT EXISTS risk;
CREATE SCHEMA IF NOT EXISTS analytics;
CREATE SCHEMA IF NOT EXISTS audit;
CREATE TABLE IF NOT EXISTS core.transactions (
  event_id TEXT PRIMARY KEY, transaction_id TEXT NOT NULL UNIQUE, customer_id TEXT NOT NULL,
  account_id TEXT NOT NULL, channel TEXT NOT NULL CHECK(channel IN ('CARD','TRANSFER','DIGITAL')),
  transaction_type TEXT NOT NULL, amount NUMERIC(18,2) NOT NULL CHECK(amount >= 0), currency CHAR(3) NOT NULL,
  country CHAR(2) NOT NULL, city TEXT, event_timestamp TIMESTAMPTZ NOT NULL,
  transaction_status TEXT NOT NULL, channel_metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
  ground_truth_is_fraud SMALLINT CHECK(ground_truth_is_fraud IN (0,1)), ingested_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS ix_transactions_customer_time ON core.transactions(customer_id,event_timestamp DESC);
CREATE INDEX IF NOT EXISTS ix_transactions_channel_time ON core.transactions(channel,event_timestamp DESC);
CREATE TABLE IF NOT EXISTS risk.decisions (
  decision_id TEXT PRIMARY KEY, signal_id TEXT NOT NULL, customer_id TEXT NOT NULL, account_id TEXT NOT NULL,
  channel TEXT NOT NULL, risk_score SMALLINT NOT NULL CHECK(risk_score BETWEEN 0 AND 100),
  risk_level TEXT NOT NULL, decision TEXT NOT NULL, triggered_rules JSONB NOT NULL,
  explanation TEXT NOT NULL, window_start TIMESTAMPTZ, window_end TIMESTAMPTZ,
  transaction_count BIGINT NOT NULL DEFAULT 0, total_amount NUMERIC(18,2) NOT NULL DEFAULT 0,
  rule_version TEXT NOT NULL, created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS ix_decisions_created ON risk.decisions(created_at DESC);
CREATE INDEX IF NOT EXISTS ix_decisions_level ON risk.decisions(risk_level);
CREATE TABLE IF NOT EXISTS audit.kafka_offsets(topic TEXT NOT NULL, partition_id INT NOT NULL, last_offset BIGINT NOT NULL, updated_at TIMESTAMPTZ NOT NULL DEFAULT now(), PRIMARY KEY(topic,partition_id));
