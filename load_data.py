"""Create the tables and load the Kaggle/IBM Telco CSV once."""
import json, re
import pandas as pd
from sqlalchemy import text
from db import engine

df = pd.read_csv("data/telco.csv")
df.columns = [re.sub(r"(?<=[a-z])(?=[A-Z])", "_", c).lower() for c in df.columns]
df = df.rename(columns={"streaming_tv": "streaming_tv"})
df["total_charges"] = pd.to_numeric(df["total_charges"], errors="coerce")  # blanks -> NULL

with engine.begin() as con:
    con.exec_driver_sql(open("schema.sql", encoding="utf-8").read())
    for table in ["customers", "services", "contracts"]:
        cols = pd.read_sql(text(f"SELECT * FROM {table} LIMIT 0"), con).columns
        df[list(cols)].to_sql(table, con, if_exists="append", index=False)
    docs = [{"customer_id": r["customer_id"], "doc": json.dumps(r)}
            for r in json.loads(df.to_json(orient="records"))]
    con.execute(text("INSERT INTO customers_json VALUES (:customer_id, CAST(:doc AS JSONB))"), docs)
print(f"Loaded {len(df)} customers")
