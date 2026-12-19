"""Data access and filtering helpers for the PhonePe Pulse dashboard."""
import json
import sqlite3

import pandas as pd
import streamlit as st

DB_PATH = "data/phonepe.db"
GEO_PATH = "data/india_states.geojson"
STATE_ALL = "All India"

# PhonePe state names -> names used in the GeoJSON file
GEO_NAMES = {
    "Andaman & Nicobar Islands": "Andaman & Nicobar",
    "Dadra & Nagar Haveli & Daman & Diu": "Dadra and Nagar Haveli and Daman and Diu",
}

# data type -> {label shown in the dropdown: column name}
METRICS = {
    "Transactions": {"Amount": "amount", "Count": "count"},
    "Users": {"Registered users": "registered_users"},
    "Merchants": {"Registered merchants": "registered_merchants"},
}

# data type -> (state-level table, district-level table)
TABLES = {
    "Transactions": ("map_transaction", "map_transaction"),
    "Users": ("agg_user", "map_user"),
    "Merchants": ("agg_merchant", "map_merchant"),
}


@st.cache_data
def load_table(table: str) -> pd.DataFrame:
    """Read one table from SQLite and add a sortable 'period' label."""
    with sqlite3.connect(DB_PATH) as conn:
        df = pd.read_sql(f"SELECT * FROM {table}", conn)
    df["period"] = df["year"].astype(str) + " Q" + df["quarter"].astype(str)
    return df


@st.cache_data
def load_geo() -> dict:
    with open(GEO_PATH, encoding="utf-8") as f:
        return json.load(f)


def available_years() -> list:
    return sorted(int(y) for y in load_table("map_transaction")["year"].unique())


def state_names() -> list:
    return sorted(load_table("map_transaction")["state"].unique())


def category_names() -> list:
    return sorted(load_table("agg_transaction")["category"].unique())


def is_cumulative(data_type: str) -> bool:
    """Users and merchants are running totals; transactions are flows."""
    return data_type != "Transactions"


def period_slice(df: pd.DataFrame, year: int, quarter, cumulative: bool) -> pd.DataFrame:
    """Rows for the chosen period. 'All' sums flows but takes the latest
    quarter for running totals, so totals are never double counted."""
    d = df[df["year"] == year]
    if quarter == "All":
        return d[d["quarter"] == d["quarter"].max()] if cumulative and not d.empty else d
    return d[d["quarter"] == quarter]


def with_state_filter(df: pd.DataFrame, state: str) -> pd.DataFrame:
    return df if state == STATE_ALL else df[df["state"] == state]


def summarize(data_type: str, level: str, year: int, quarter) -> pd.DataFrame:
    """One row per state (or district) with the metric columns and a label."""
    state_table, district_table = TABLES[data_type]
    df = load_table(state_table if level == "State" else district_table)
    d = period_slice(df, year, quarter, is_cumulative(data_type))
    keys = ["state"] if level == "State" else ["state", "district"]
    cols = list(METRICS[data_type].values())
    out = d.groupby(keys, as_index=False)[cols].sum()
    if level == "District":
        out["label"] = out["district"] + " (" + out["state"] + ")"
    else:
        out["label"] = out["state"]
    return out


def kpis(year: int, quarter, state: str) -> dict:
    """Headline numbers for the selected period (and state, if chosen)."""
    def total(data_type, col):
        df = with_state_filter(summarize(data_type, "State", year, quarter), state)
        return df[col].sum()

    return {
        "count": total("Transactions", "count"),
        "amount": total("Transactions", "amount"),
        "users": total("Users", "registered_users"),
        "merchants": total("Merchants", "registered_merchants"),
    }


def trend(data_type: str, value_col: str, state: str) -> pd.DataFrame:
    """Metric per quarter across all years, optionally for one state."""
    df = with_state_filter(load_table(TABLES[data_type][0]), state)
    return df.groupby("period", as_index=False)[value_col].sum()


def category_mix(year: int, quarter, state: str) -> pd.DataFrame:
    df = period_slice(load_table("agg_transaction"), year, quarter, False)
    df = with_state_filter(df, state)
    return df.groupby("category", as_index=False)["count"].sum()


def category_by_state(category: str, year: int, quarter) -> pd.DataFrame:
    df = period_slice(load_table("agg_transaction"), year, quarter, False)
    if category != "All":
        df = df[df["category"] == category]
    out = df.groupby("state", as_index=False)["count"].sum()
    out["label"] = out["state"]
    return out


def compare_table(data_type: str, value_col: str, year: int, previous_year: int, quarter) -> pd.DataFrame:
    """Per-state metric for two years side by side, with % change."""
    current = summarize(data_type, "State", year, quarter)[["state", value_col]]
    previous = summarize(data_type, "State", previous_year, quarter)[["state", value_col]]
    merged = current.merge(previous, on="state", how="outer", suffixes=("_current", "_previous")).fillna(0)
    merged = merged.rename(columns={f"{value_col}_current": "current", f"{value_col}_previous": "previous"})
    base = merged["previous"].where(merged["previous"] > 0)
    merged["change_pct"] = ((merged["current"] - merged["previous"]) / base * 100).round(1)
    return merged
