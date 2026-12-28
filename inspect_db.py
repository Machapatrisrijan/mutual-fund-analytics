
import sqlite3
import pandas as pd

DB_PATH = "data/bluestock_mf.db"

conn = sqlite3.connect(DB_PATH)

tables = pd.read_sql("""
    SELECT name
    FROM sqlite_master
    WHERE type='table'
    ORDER BY name
""", conn)

print("\n========== DATABASE TABLES ==========")
print(tables.to_string(index=False))

for table in tables["name"]:

    print("\n" + "=" * 60)
    print("TABLE:", table)
    print("=" * 60)

    columns = pd.read_sql(
        f'PRAGMA table_info("{table}")',
        conn
    )

    print("\nCOLUMNS:")
    print(columns[["name", "type"]].to_string(index=False))

    sample = pd.read_sql(
        f'SELECT * FROM "{table}" LIMIT 3',
        conn
    )

    print("\nSAMPLE DATA:")
    print(sample.to_string(index=False))

conn.close()
