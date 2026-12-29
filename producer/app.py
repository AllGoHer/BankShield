"""Deterministic, multichannel synthetic banking event producer."""
from __future__ import annotations
import json, os, random, signal, time, uuid
from datetime import datetime, timezone
from decimal import Decimal
from kafka import KafkaProducer
from kafka.errors import KafkaError

BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
TOPIC = os.getenv("KAFKA_TOPIC_TRANSACTIONS", "bank.transactions.v1")
INTERVAL = max(10, int(os.getenv("GENERATOR_INTERVAL_MS", "250"))) / 1000
CUSTOMERS = max(20, int(os.getenv("GENERATOR_CUSTOMERS", "250")))
SEED = int(os.getenv("GENERATOR_SEED", "42"))
CHANNELS = ("CARD", "TRANSFER", "DIGITAL")
CITIES = ("LIMA", "AREQUIPA", "CUSCO", "TRUJILLO", "PIURA")

class BankingSimulator:
    def __init__(self):
        self.rng = random.Random(SEED)
        self.customers = [f"CUS-{i:05d}" for i in range(1, CUSTOMERS + 1)]
        self.accounts = {c: f"ACC-{i:05d}" for i, c in enumerate(self.customers, 1)}
        # Transaction IDs are globally unique across producer restarts.
        self.attack_customer = self.rng.choice(self.customers)
        self.attack_until = time.monotonic() + 25

    def next_event(self) -> dict:
        now = time.time()
        if time.monotonic() > self.attack_until:
            self.attack_customer = self.rng.choice(self.customers)
            self.attack_until = time.monotonic() + self.rng.uniform(20, 40)

        channel = self.rng.choices(CHANNELS, weights=(0.50, 0.30, 0.20), k=1)[0]
        is_attack = self.rng.random() < 0.16
        customer = self.attack_customer if is_attack else self.rng.choice(self.customers)
        amount = round(self.rng.uniform(15, 450), 2)
        status = "APPROVED"
        transaction_type = {"CARD":"CARD_PAYMENT", "TRANSFER":"BANK_TRANSFER", "DIGITAL":"DIGITAL_PAYMENT"}[channel]
        meta = {}
        if channel == "CARD":
            meta = {"card_id": f"CARD-{customer[-5:]}", "merchant_id": f"MER-{self.rng.randint(1,35):03d}", "payment_method":"POS"}
        elif channel == "TRANSFER":
            meta = {"beneficiary_id": f"BEN-{self.rng.randint(1,120):04d}", "transfer_type": self.rng.choice(["INTERNAL","THIRD_PARTY"])}
        else:
            meta = {"session_id": str(uuid.uuid4()), "device_id": f"DEV-{self.rng.randint(1,500):04d}", "login_method": self.rng.choice(["PASSWORD","BIOMETRIC","OTP"])}
        # Inject suspicious patterns without leaking ground truth into risk features.
        failed_auth_attempts = 0
        new_device = False
        if is_attack:
            amount = round(self.rng.uniform(1800, 9500), 2)
            if channel == "CARD":
                status = self.rng.choice(["DECLINED", "APPROVED"])
            if channel == "DIGITAL":
                failed_auth_attempts = self.rng.randint(3, 7)
                new_device = True
                meta["failed_auth_attempts"] = failed_auth_attempts
                meta["new_device"] = new_device
        event = {
            "event_id": str(uuid.uuid4()), "schema_version":"1.0",
            "transaction_id": f"TX-{uuid.uuid4().hex.upper()}", "customer_id": customer,
            "account_id": self.accounts[customer], "channel": channel,
            "transaction_type": transaction_type, "amount": amount, "currency":"PEN",
            "country":"PE", "city": self.rng.choice(CITIES),
            "event_timestamp": datetime.fromtimestamp(now, timezone.utc).isoformat(),
            "event_timestamp_ms": int(now * 1000),
            "transaction_status": status, "failed_auth_attempts": failed_auth_attempts,
            "new_device": new_device, "channel_metadata": meta,
            "ground_truth_is_fraud": int(is_attack)
        }
        return event

def main():
    simulator = BankingSimulator()
    producer = None
    while producer is None:
        try:
            producer = KafkaProducer(bootstrap_servers=BOOTSTRAP, acks="all", retries=10,
                max_in_flight_requests_per_connection=1,
                compression_type="gzip", linger_ms=10,
                value_serializer=lambda v: json.dumps(v, separators=(",", ":")).encode("utf-8"),
                key_serializer=lambda v: v.encode("utf-8"))
        except Exception as exc:
            print(f"Kafka not ready ({exc}); retry in 5s", flush=True); time.sleep(5)
    print(f"BankShield producer started -> {BOOTSTRAP}/{TOPIC}", flush=True)
    try:
        while True:
            event = simulator.next_event()
            try:
                producer.send(TOPIC, key=event["account_id"], value=event).get(timeout=15)
            except KafkaError as exc:
                print(f"Publish failed: {exc}", flush=True)
            time.sleep(INTERVAL)
    except KeyboardInterrupt:
        pass
    finally:
        producer.flush(10); producer.close(10)
if __name__ == "__main__": main()
