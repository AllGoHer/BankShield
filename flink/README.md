# Flink SQL job

The SQL job consumes `bank.transactions.v1` using event time and a 5-second watermark, aggregates 10-second tumbling windows, and publishes risk signals to `bank.risk-signals.v1`. It deliberately does not read `ground_truth_is_fraud`. The SQL Client init container submits the statement after Kafka topics and the JobManager are healthy. Verify job status in the Flink UI before treating the hot path as active.
