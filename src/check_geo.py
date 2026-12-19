import json
import sqlite3
import pandas as pd

geo = json.load(open("data/india_states.geojson", encoding="utf-8"))
props = geo["features"][0]["properties"]
print("GeoJSON properties:", props)

# Pick the property that holds the state name
KEY = next(k for k in props if "nm" in k.lower() or "name" in k.lower())
geo_states = {f["properties"][KEY] for f in geo["features"]}

conn = sqlite3.connect("data/phonepe.db")
db_states = set(pd.read_sql("SELECT DISTINCT state FROM map_transaction", conn)["state"])

print("\nKey used:", KEY)
print("In DB, not in map:", sorted(db_states - geo_states))
print("In map, not in DB:", sorted(geo_states - db_states))