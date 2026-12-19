import sqlite3
from pathlib import Path

from . import transform as t

DB_PATH = Path("data") / "phonepe.db"

TABLES = {
    "agg_transaction": t.agg_transaction,
    "agg_user": t.agg_user,
    "agg_merchant": t.agg_merchant,
    "map_transaction": t.map_transaction,
    "map_user": t.map_user,
    "map_merchant": t.map_merchant,
    "top_transaction": t.top_transaction,
    "top_user": t.top_user,
    "top_merchant": t.top_merchant,
}


def main():
    DB_PATH.parent.mkdir(exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        for name, fn in TABLES.items():
            df = fn()
            df.to_sql(name, conn, if_exists="replace", index=False)
            print(f"{name}: {len(df):,} rows")


if __name__ == "__main__":
    main()
    