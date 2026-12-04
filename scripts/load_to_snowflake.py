import os
from pathlib import Path
import pandas as pd
import snowflake.connector
from snowflake.connector.pandas_tools import write_pandas

RAW_DIR = Path("data/raw")

if __name__ == "__main__":
    sources = {
        "LOYALTY_PROFILES": pd.read_csv(RAW_DIR / "loyalty_profiles.csv"),
        "FINANCE_TARGETS": pd.read_csv(RAW_DIR / "finance_targets.csv"),
        "POS_TRANSACTIONS": pd.read_json(RAW_DIR / "pos_transactions.json"),
        "ECOM_ORDERS": pd.read_json(RAW_DIR / "ecom_orders.jsonl", lines=True),
        "LOYALTY_EVENTS": pd.read_json(RAW_DIR / "loyalty_events.jsonl", lines=True),
    }

    conn = snowflake.connector.connect(
        account=os.environ["SNOWFLAKE_ACCOUNT"],
        user=os.environ["SNOWFLAKE_USER"],
        password=os.environ["SNOWFLAKE_PASSWORD"],
        warehouse="RETAIL_WH",
        database="RAW",
        schema="RETAIL",
    )

    for table_name, df in sources.items():
        df.columns = [c.upper() for c in df.columns]
        write_pandas(conn, df, table_name, auto_create_table=True, overwrite=True)
        print(f"Loaded {len(df)} rows into RAW.RETAIL.{table_name}")

    conn.close()
