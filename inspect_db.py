import sqlite3
conn = sqlite3.connect("data/bluestock_mf.db")
cur = conn.cursor()
tables = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'")]
print("Tables:", tables)
for t in tables:
    print(f"\n--- {t} ---\n", [c[1] for c in cur.execute(f"PRAGMA table_info(\"{t}\")")])
