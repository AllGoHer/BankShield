import json, os, time
import psycopg
from kafka import KafkaConsumer
BOOT=os.getenv("KAFKA_BOOTSTRAP_SERVERS","localhost:9092")
DB={"host":os.getenv("POSTGRES_HOST","localhost"),"port":int(os.getenv("POSTGRES_PORT","5432")),"dbname":os.getenv("POSTGRES_DB","bankshield"),"user":os.getenv("POSTGRES_USER","bankshield"),"password":os.getenv("POSTGRES_PASSWORD","bankshield")}

def main():
  while True:
    try:
      with psycopg.connect(**DB) as conn:
        conn.execute("SELECT 1 FROM risk.decisions LIMIT 0")
      consumer=KafkaConsumer("bank.decisions.v1",bootstrap_servers=BOOT,group_id="bankshield-postgres-writer-v1",auto_offset_reset="earliest",enable_auto_commit=False,value_deserializer=lambda b:json.loads(b.decode()))
      print("Decision writer online",flush=True)
      for m in consumer:
        d=m.value
        try:
          with psycopg.connect(**DB) as conn:
            conn.execute("""INSERT INTO risk.decisions(decision_id,signal_id,customer_id,account_id,channel,risk_score,risk_level,decision,triggered_rules,explanation,window_start,window_end,transaction_count,total_amount,rule_version) VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s::jsonb,%s,%s,%s,%s,%s,%s) ON CONFLICT(decision_id) DO NOTHING""",(d["decision_id"],d["signal_id"],d["customer_id"],d["account_id"],d["channel"],d["risk_score"],d["risk_level"],d["decision"],json.dumps(d["triggered_rules"]),d["explanation"],d.get("window_start"),d.get("window_end"),d.get("transaction_count",0),d.get("total_amount",0),d["rule_version"]))
          consumer.commit()
        except Exception as exc: print(f"DB write failed; offset retained: {exc}",flush=True)
    except Exception as exc: print(f"Decision writer reconnecting: {exc}",flush=True); time.sleep(5)
if __name__=="__main__": main()
