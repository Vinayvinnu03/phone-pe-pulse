import sqlite3
import pandas as pd

conn = sqlite3.connect("data/phonepe.db")

def q(sql):
    print(pd.read_sql(sql, conn).to_string(index=False), "\n")

# 1. Year/quarter coverage per map table
for t in ("map_transaction", "map_user", "map_merchant"):
    print(t)
    q(f"SELECT MIN(year) AS first_year, MAX(year) AS last_year, "
      f"COUNT(DISTINCT state) AS states, COUNT(DISTINCT district) AS districts "
      f"FROM {t}")

# 2. Total amount by year (sanity check on magnitude)
q("SELECT year, ROUND(SUM(amount)/1e7, 1) AS amount_crore "
  "FROM map_transaction GROUP BY year ORDER BY year")

# 3. Duplicate check on the grain
q("SELECT COUNT(*) AS dup_groups FROM ("
  "SELECT state, district, year, quarter FROM map_transaction "
  "GROUP BY 1,2,3,4 HAVING COUNT(*) > 1)")