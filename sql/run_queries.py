import sqlite3
import pandas as pd

DB_PATH = "data/warehouse.db"
SQL_PATH = "sql/queries.sql"

with open(SQL_PATH) as f:
    text = f.read()

blocks = text.split("-- name:")[1:]
conn = sqlite3.connect(DB_PATH)

for block in blocks:
    title, query = block.split("\n", 1)
    print("\n=== " + title.strip() + " ===")
    print(pd.read_sql_query(query, conn).to_string(index=False))

conn.close()