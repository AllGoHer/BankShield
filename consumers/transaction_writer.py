"""Idempotent raw transaction persistence to PostgreSQL."""

import json
import os
import time

import psycopg
from kafka import KafkaConsumer
from kafka.structs import OffsetAndMetadata, TopicPartition


BOOT = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")

DB = {
    "host": os.getenv("POSTGRES_HOST", "localhost"),
    "port": int(os.getenv("POSTGRES_PORT", "5432")),
    "dbname": os.getenv("POSTGRES_DB", "bankshield"),
    "user": os.getenv("POSTGRES_USER", "bankshield"),
    "password": os.getenv("POSTGRES_PASSWORD", "bankshield"),
}

SQL = """
INSERT INTO core.transactions (
    event_id,
    transaction_id,
    customer_id,
    account_id,
    channel,
    transaction_type,
    amount,
    currency,
    country,
    city,
    event_timestamp,
    transaction_status,
    channel_metadata,
    ground_truth_is_fraud
)
VALUES (
    %s, %s, %s, %s, %s, %s, %s,
    %s, %s, %s, %s, %s, %s::jsonb, %s
)
ON CONFLICT DO NOTHING
RETURNING event_id
"""


def main():
    while True:
        consumer = None

        try:
            with psycopg.connect(**DB) as conn:
                conn.execute("SELECT 1 FROM core.transactions LIMIT 0")

            consumer = KafkaConsumer(
                "bank.transactions.v1",
                bootstrap_servers=BOOT,
                group_id="bankshield-postgres-transactions-v1",
                auto_offset_reset="earliest",
                enable_auto_commit=False,
                value_deserializer=lambda b: json.loads(b.decode("utf-8")),
            )

            print("Transaction writer online", flush=True)

            for message in consumer:
                event = message.value

                # Persist the event before confirming its Kafka offset.
                with psycopg.connect(**DB) as conn:
                    result = conn.execute(
                        SQL,
                        (
                            event["event_id"],
                            event["transaction_id"],
                            event["customer_id"],
                            event["account_id"],
                            event["channel"],
                            event["transaction_type"],
                            event["amount"],
                            event["currency"],
                            event["country"],
                            event.get("city"),
                            event["event_timestamp"],
                            event["transaction_status"],
                            json.dumps(event.get("channel_metadata", {})),
                            event.get("ground_truth_is_fraud"),
                        ),
                    )
                    inserted = result.fetchone() is not None

                # Confirm only this message's partition and offset.
                partition = TopicPartition(
                    message.topic,
                    message.partition,
                )

                consumer.commit({
                    partition: OffsetAndMetadata(
                        message.offset + 1,
                        "",
                    )
                })

                if inserted:
                    print(
                        f"Transaction persisted: {event['transaction_id']} "
                        f"(partition={message.partition}, offset={message.offset})",
                        flush=True,
                    )
                else:
                    print(
                        f"Duplicate transaction ignored: {event['transaction_id']} "
                        f"(partition={message.partition}, offset={message.offset})",
                        flush=True,
                    )

        except Exception as exc:
            print(
                f"Transaction writer error; reconnecting without advancing "
                f"unconfirmed offsets: {exc}",
                flush=True,
            )
            time.sleep(5)

        finally:
            if consumer is not None:
                try:
                    consumer.close()
                except Exception as exc:
                    print(
                        f"Consumer close warning: {exc}",
                        flush=True,
                    )


if __name__ == "__main__":
    main()
