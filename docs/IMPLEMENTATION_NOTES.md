# BankShield implementation notes — 0.1

## Scope in this increment
- Replaced the original single-channel producer with one synthetic producer for CARD, TRANSFER and DIGITAL.
- Kafka topics: `bank.transactions.v1`, `bank.risk-signals.v1`, `bank.decisions.v1`, `bank.dlq.v1`.
- Flink SQL event-time aggregation (10-second tumbling windows, 5-second watermark) produces signals.
- Python rules engine scores signals; a separate consumer persists idempotently to PostgreSQL.
- Independent Bronze consumer stores original JSON payloads with topic/partition/offset/timestamp metadata.
- A Polars batch transformation creates a first Silver Parquet output with explicit VALID/INVALID quality flags.
- Grafana datasource provisioning and PowerShell lifecycle scripts included.

## Important boundaries
- This is a local synthetic banking simulation, not connected to banks or payment rails.
- `ground_truth_is_fraud` is included only for later offline evaluation. The Flink SQL and online risk engine do not consume it.
- A single Kafka broker is a local development topology, not a highly available cluster.
- Kafka producer idempotence and PostgreSQL unique keys do not establish end-to-end exactly-once semantics. Consumer commit follows the corresponding write.
- The decision writer persists decisions. The original transaction event is preserved in Bronze; normalized transaction ingestion into `core.transactions` and Silver/Gold processing are subsequent increments.
- `BLOCK` is a simulated analytical decision only; no real payment is blocked.

## Configuration approach borrowed from AtlasFlow
- Externalize secrets and tunables in `.env`; `.env.example` is committed.
- Pin container tags; avoid `latest`.
- Use healthchecks and dependency conditions rather than fixed startup sleeps.
- Use named volumes for stateful services and do not remove volumes during routine stop/start.
- Use explicit topic initialization, stable KRaft cluster ID, persistent Kafka log directory, and separate internal/external listeners.
- Initialize Flink checkpoint-volume ownership before starting the Flink cluster.
- Use repeatable PowerShell start/stop/healthcheck scripts.
- Keep SQL/config mounted read-only where possible.

## Validation status
Python modules are syntax-checked during packaging. Container builds, connector download, SQL submission, Windows Docker startup, and end-to-end event flow still require execution on the user's Docker Desktop environment; this package must not be described as runtime-validated until those checks pass.
