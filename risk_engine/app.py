"""Explainable rules-based risk scoring. Ground-truth labels are never consumed."""
import json, os, time
from kafka import KafkaConsumer, KafkaProducer
BOOT=os.getenv("KAFKA_BOOTSTRAP_SERVERS","localhost:9092")

def score_signal(s):
    rules=[]; score=0
    if s.get("signal_velocity"):
        score += 30; rules.append({"rule_id":"FR-001","weight":30,"reason":"4 or more transactions in a 10-second event-time window"})
    if s.get("signal_high_amount"):
        score += 25; rules.append({"rule_id":"FR-004","weight":25,"reason":"Transaction amount reached the high-amount threshold"})
    if s.get("signal_declines"):
        score += 20; rules.append({"rule_id":"FR-002","weight":20,"reason":"3 or more declined attempts in the window"})
    if s.get("signal_account_takeover"):
        score += 25; rules.append({"rule_id":"FR-003","weight":25,"reason":"Repeated failed authentication from a new device"})
    score=min(100,score)
    level="LOW" if score<30 else "MEDIUM" if score<60 else "HIGH" if score<80 else "CRITICAL"
    decision="APPROVE" if score<30 else "REVIEW" if score<60 else "CHALLENGE" if score<80 else "BLOCK"
    return {"decision_id":s["signal_id"],"signal_id":s["signal_id"],"customer_id":s["customer_id"],"account_id":s["account_id"],"channel":s["channel"],"risk_score":score,"risk_level":level,"decision":decision,"triggered_rules":rules,"explanation":"; ".join(x["reason"] for x in rules) if rules else "No configured risk rule was triggered","window_start":s.get("window_start"),"window_end":s.get("window_end"),"transaction_count":s.get("transaction_count",0),"total_amount":str(s.get("total_amount",0)),"rule_version":"1.0.0"}

def main():
    while True:
        try:
            c=KafkaConsumer("bank.risk-signals.v1",bootstrap_servers=BOOT,group_id="bankshield-risk-engine-v1",auto_offset_reset="earliest",enable_auto_commit=False,value_deserializer=lambda b:json.loads(b.decode()))
            p=KafkaProducer(bootstrap_servers=BOOT,acks="all",retries=10,value_serializer=lambda v:json.dumps(v,separators=(",",":")).encode())
            print("Risk engine online",flush=True)
            for msg in c:
                try:
                    decision=score_signal(msg.value)
                    p.send("bank.decisions.v1",key=decision["account_id"].encode(),value=decision).get(timeout=15)
                    c.commit()
                except Exception as exc:
                    print(f"Risk processing failed; offset not committed: {exc}",flush=True)
        except Exception as exc:
            print(f"Risk engine reconnecting: {exc}",flush=True); time.sleep(5)
if __name__=="__main__": main()
