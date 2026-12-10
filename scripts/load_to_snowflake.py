import os
from pathlib import Path
import pandas as pd
import snowflake.connector
from snowflake.connector.pandas_tools import write_pandas

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

raw_dir = Path("data/raw")

tables = {
    "LOYALTY_PROFILES": pd.read_csv(raw_dir / "loyalty_profiles.csv"),
    "FINANCE_TARGETS": pd.read_csv(raw_dir / "finance_targets.csv"),
    "POS_TRANSACTIONS": pd.read_json(raw_dir / "pos_transactions.json"),
    "ECOM_ORDERS": pd.read_json(raw_dir / "ecom_orders.jsonl", lines=True),
    "LOYALTY_EVENTS": pd.read_json(raw_dir / "loyalty_events.jsonl", lines=True),
}

conn = snowflake.connector.connect(
    account=os.environ["SNOWFLAKE_ACCOUNT"],
    user=os.environ["SNOWFLAKE_USER"],
    password=os.environ["SNOWFLAKE_PASSWORD"],
    warehouse="RETAIL_WH",
    database="RAW",
    schema="RETAIL",
)

try:
    for table_name, df in tables.items():
        df.columns = [col.upper() for col in df.columns]
        write_pandas(conn, df, table_name, auto_create_table=True, overwrite=True)
        print(f"Loaded {len(df)} rows -> RAW.RETAIL.{table_name}")
finally:
    conn.close()
