"""Append-only Kafka raw landing with Kafka provenance metadata."""
import json, os, time
from datetime import datetime, timezone
from pathlib import Path
from kafka import KafkaConsumer
BOOT=os.getenv("KAFKA_BOOTSTRAP_SERVERS","localhost:9092")
ROOT=Path(os.getenv("BRONZE_DIR","data/bronze"))
def main():
  ROOT.mkdir(parents=True,exist_ok=True)
  while True:
    try:
      c=KafkaConsumer("bank.transactions.v1",bootstrap_servers=BOOT,group_id="bankshield-bronze-v1",auto_offset_reset="earliest",enable_auto_commit=False,value_deserializer=lambda b:json.loads(b.decode()))
      print("Bronze writer online",flush=True)
      for m in c:
        dt=datetime.now(timezone.utc); folder=ROOT/dt.strftime("year=%Y/month=%m/day=%d"); folder.mkdir(parents=True,exist_ok=True)
        row={"topic":m.topic,"partition":m.partition,"offset":m.offset,"kafka_timestamp_ms":m.timestamp,"ingested_at":dt.isoformat(),"payload":m.value}
        path=folder/"events.jsonl"
        with path.open("a",encoding="utf-8") as f: f.write(json.dumps(row,separators=(",",":"))+"\n"); f.flush(); os.fsync(f.fileno())
        c.commit()
    except Exception as exc: print(f"Bronze writer reconnecting: {exc}",flush=True); time.sleep(5)
if __name__=="__main__": main()
