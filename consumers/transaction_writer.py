"""Idempotent raw transaction persistence to PostgreSQL."""
import json, os, time
import psycopg
from kafka import KafkaConsumer
BOOT=os.getenv("KAFKA_BOOTSTRAP_SERVERS","localhost:9092")
DB={"host":os.getenv("POSTGRES_HOST","localhost"),"port":int(os.getenv("POSTGRES_PORT","5432")),"dbname":os.getenv("POSTGRES_DB","bankshield"),"user":os.getenv("POSTGRES_USER","bankshield"),"password":os.getenv("POSTGRES_PASSWORD","bankshield")}
SQL="""INSERT INTO core.transactions(event_id,transaction_id,customer_id,account_id,channel,transaction_type,amount,currency,country,city,event_timestamp,transaction_status,channel_metadata,ground_truth_is_fraud) VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s::jsonb,%s) ON CONFLICT(event_id) DO NOTHING"""
def main():
 while True:
  try:
   with psycopg.connect(**DB) as conn: conn.execute("SELECT 1 FROM core.transactions LIMIT 0")
   c=KafkaConsumer("bank.transactions.v1",bootstrap_servers=BOOT,group_id="bankshield-postgres-transactions-v1",auto_offset_reset="earliest",enable_auto_commit=False,value_deserializer=lambda b:json.loads(b.decode()))
   print("Transaction writer online",flush=True)
   for m in c:
    e=m.value
    try:
     with psycopg.connect(**DB) as conn:
      conn.execute(SQL,(e["event_id"],e["transaction_id"],e["customer_id"],e["account_id"],e["channel"],e["transaction_type"],e["amount"],e["currency"],e["country"],e.get("city"),e["event_timestamp"],e["transaction_status"],json.dumps(e.get("channel_metadata",{})),e.get("ground_truth_is_fraud")))
     c.commit()
    except Exception as exc: print(f"Transaction DB write failed; offset retained: {exc}",flush=True)
  except Exception as exc: print(f"Transaction writer reconnecting: {exc}",flush=True); time.sleep(5)
if __name__=="__main__": main()
