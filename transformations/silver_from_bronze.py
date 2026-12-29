"""Convert append-only Bronze JSONL into validated Silver Parquet files."""
from __future__ import annotations
import argparse, json
from pathlib import Path
import polars as pl
REQUIRED=["event_id","transaction_id","customer_id","account_id","channel","transaction_type","amount","currency","event_timestamp"]
def main():
 p=argparse.ArgumentParser(); p.add_argument("--bronze",default="data/bronze"); p.add_argument("--silver",default="data/silver"); args=p.parse_args()
 files=sorted(Path(args.bronze).rglob("*.jsonl"))
 if not files: print("No Bronze JSONL files found."); return
 rows=[]
 for file in files:
  with file.open(encoding="utf-8") as f:
   for line in f:
    try:
     envelope=json.loads(line); payload=envelope["payload"]; row={**payload,"kafka_topic":envelope.get("topic"),"kafka_partition":envelope.get("partition"),"kafka_offset":envelope.get("offset"),"ingested_at":envelope.get("ingested_at")}
     missing=[k for k in REQUIRED if row.get(k) is None or row.get(k)==""]
     row["quality_status"]="INVALID" if missing else "VALID"; row["quality_errors"]=";".join(missing); rows.append(row)
    except Exception as exc: rows.append({"quality_status":"INVALID","quality_errors":f"malformed_json:{type(exc).__name__}"})
 if not rows: print("No rows found."); return
 df=pl.from_dicts(rows,infer_schema_length=None,strict=False)
 if "event_timestamp" in df.columns:
  df=df.with_columns(pl.col("event_timestamp").str.to_datetime(strict=False, time_zone="UTC").alias("event_timestamp_utc"))
 out=Path(args.silver); out.mkdir(parents=True,exist_ok=True)
 df.write_parquet(out/"bank_transactions_silver.parquet",compression="zstd")
 print(f"Silver rows={df.height}; valid={df.filter(pl.col('quality_status')=='VALID').height}; invalid={df.filter(pl.col('quality_status')=='INVALID').height}")
if __name__=="__main__": main()
