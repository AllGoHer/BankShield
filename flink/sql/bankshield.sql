-- BankShield hot-path signals. No ground-truth label is read by this job.
SET 'execution.checkpointing.interval' = '10 s';
SET 'parallelism.default' = '1';

CREATE TABLE transactions (
  event_id STRING,
  transaction_id STRING,
  customer_id STRING,
  account_id STRING,
  channel STRING,
  transaction_type STRING,
  amount DECIMAL(18,2),
  currency STRING,
  country STRING,
  city STRING,
  event_timestamp STRING,
  event_timestamp_ms BIGINT,
  transaction_status STRING,
  failed_auth_attempts INT,
  new_device BOOLEAN,
  event_time AS TO_TIMESTAMP_LTZ(event_timestamp_ms, 3),
  WATERMARK FOR event_time AS event_time - INTERVAL '5' SECOND
) WITH (
  'connector'='kafka', 'topic'='bank.transactions.v1',
  'properties.bootstrap.servers'='kafka:19092',
  'properties.group.id'='bankshield-flink-signals-v1',
  'scan.startup.mode'='earliest-offset', 'format'='json'
);

CREATE TABLE risk_signals (
  signal_id STRING,
  window_start TIMESTAMP_LTZ(3),
  window_end TIMESTAMP_LTZ(3),
  customer_id STRING,
  account_id STRING,
  channel STRING,
  transaction_count BIGINT,
  total_amount DECIMAL(18,2),
  max_amount DECIMAL(18,2),
  declined_count BIGINT,
  failed_auth_count BIGINT,
  new_device_count BIGINT,
  signal_velocity BOOLEAN,
  signal_high_amount BOOLEAN,
  signal_declines BOOLEAN,
  signal_account_takeover BOOLEAN
) WITH (
  'connector'='kafka', 'topic'='bank.risk-signals.v1',
  'properties.bootstrap.servers'='kafka:19092',
  'format'='json', 'json.timestamp-format.standard'='ISO-8601'
);

INSERT INTO risk_signals
SELECT
  CONCAT(CAST(window_start AS STRING), '-', customer_id, '-', channel) AS signal_id,
  window_start, window_end, customer_id, account_id, channel,
  COUNT(*) AS transaction_count,
  SUM(amount) AS total_amount,
  MAX(amount) AS max_amount,
  SUM(CASE WHEN transaction_status = 'DECLINED' THEN 1 ELSE 0 END) AS declined_count,
  SUM(COALESCE(failed_auth_attempts, 0)) AS failed_auth_count,
  SUM(CASE WHEN new_device THEN 1 ELSE 0 END) AS new_device_count,
  COUNT(*) >= 4 AS signal_velocity,
  MAX(amount) >= 1800 AS signal_high_amount,
  SUM(CASE WHEN transaction_status = 'DECLINED' THEN 1 ELSE 0 END) >= 3 AS signal_declines,
  SUM(COALESCE(failed_auth_attempts, 0)) >= 3 AND SUM(CASE WHEN new_device THEN 1 ELSE 0 END) > 0 AS signal_account_takeover
FROM TABLE(TUMBLE(TABLE transactions, DESCRIPTOR(event_time), INTERVAL '10' SECOND))
GROUP BY window_start, window_end, customer_id, account_id, channel;
