"""Read the PhonePe Pulse JSON files and turn them into DataFrames."""
import json
from pathlib import Path

import pandas as pd

BASE = Path("data/pulse/data")


def clean_state(name):
    return name.replace("-", " ").title()


def clean_district(name):
    name = name.strip()
    if name.endswith(" district"):
        name = name[: -len(" district")]
    return name.title()


def _walk(section):
    """Yield (state, year, quarter, parsed_json) for every state-level file."""
    root = BASE / section / "country" / "india" / "state"
    for f in sorted(root.glob("*/*/*.json")):
        state = clean_state(f.parent.parent.name)
        year = int(f.parent.name)
        quarter = int(f.stem)
        with open(f, encoding="utf-8") as fh:
            yield state, year, quarter, json.load(fh)


def agg_transaction():
    rows = []
    for state, y, q, d in _walk("aggregated/transaction"):
        for t in d["data"]["transactionData"]:
            count = t["paymentInstruments"][0]["count"]
            rows.append([state, y, q, t["name"], count])
    return pd.DataFrame(rows, columns=["state", "year", "quarter", "category", "count"])


def agg_user():
    rows = []
    for state, y, q, d in _walk("aggregated/user"):
        rows.append([state, y, q, d["data"]["aggregated"]["registeredCount"]])
    return pd.DataFrame(rows, columns=["state", "year", "quarter", "registered_users"])


def agg_merchant():
    rows = []
    for state, y, q, d in _walk("aggregated/merchant"):
        rows.append([state, y, q, d["data"]["aggregated"]["registeredCount"]])
    return pd.DataFrame(rows, columns=["state", "year", "quarter", "registered_merchants"])


def map_transaction():
    rows = []
    for state, y, q, d in _walk("map/transaction/hover"):
        for item in d["data"]["hoverDataList"]:
            m = item["metric"][0]
            rows.append([state, y, q, clean_district(item["name"]), m["count"], m["amount"]])
    return pd.DataFrame(rows, columns=["state", "year", "quarter", "district", "count", "amount"])


def _map_registered(section, column):
    rows = []
    for state, y, q, d in _walk(section):
        for district, v in d["data"]["hoverData"].items():
            rows.append([state, y, q, clean_district(district), v["registeredCount"]])
    return pd.DataFrame(rows, columns=["state", "year", "quarter", "district", column])


def map_user():
    return _map_registered("map/user/hover", "registered_users")


def map_merchant():
    return _map_registered("map/merchant/hover", "registered_merchants")


def top_transaction():
    rows = []
    for state, y, q, d in _walk("top/transaction"):
        for item in d["data"]["districts"] or []:
            rows.append([state, y, q, clean_district(item["entityName"]), item["metric"]["count"]])
    return pd.DataFrame(rows, columns=["state", "year", "quarter", "district", "count"])


def _top_registered(section, column):
    rows = []
    for state, y, q, d in _walk(section):
        for item in d["data"]["districts"] or []:
            rows.append([state, y, q, clean_district(item["name"]), item["registeredCount"]])
    return pd.DataFrame(rows, columns=["state", "year", "quarter", "district", column])


def top_user():
    return _top_registered("top/user", "registered_users")


def top_merchant():
    return _top_registered("top/merchant", "registered_merchants")


def clean(df):
    """Drop duplicate and fully empty rows."""
    return df.drop_duplicates().dropna(how="all").reset_index(drop=True)