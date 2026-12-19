"""Plotly chart builders and number formatting for the PhonePe Pulse dashboard."""
import pandas as pd
import plotly.express as px

from .dashboard_data import GEO_NAMES


def compact(x: float, prefix: str = "") -> str:
    """Short number format: 1,234,567 -> 1.2M."""
    for div, suffix in ((1e12, "T"), (1e9, "B"), (1e6, "M"), (1e3, "K")):
        if abs(x) >= div:
            return f"{prefix}{x / div:,.1f}{suffix}"
    return f"{prefix}{x:,.0f}"


def choropleth(df: pd.DataFrame, geo: dict, value_col: str):
    """India state map coloured by value_col (df needs a 'state' column)."""
    d = df.assign(geo_state=df["state"].replace(GEO_NAMES))
    fig = px.choropleth(
        d, geojson=geo, locations="geo_state",
        featureidkey="properties.ST_NM", color=value_col,
        hover_name="state", color_continuous_scale="Purples",
    )
    fig.update_geos(fitbounds="locations", visible=False, bgcolor="rgba(0,0,0,0)")
    fig.update_layout(margin=dict(l=0, r=0, t=0, b=0), height=600,
                      paper_bgcolor="rgba(0,0,0,0)")
    return fig


def ranking_bar(df: pd.DataFrame, value_col: str, top_n: int, lowest_first: bool, title: str):
    """Horizontal bars with the first-ranked item at the top."""
    d = df.nsmallest(top_n, value_col) if lowest_first else df.nlargest(top_n, value_col)
    d = d.sort_values(value_col, ascending=not lowest_first)
    fig = px.bar(d, x=value_col, y="label", orientation="h", title=title)
    fig.update_layout(yaxis_title=None)
    return fig


def trend_line(df: pd.DataFrame, value_col: str, title: str):
    fig = px.line(df, x="period", y=value_col, markers=True, title=title)
    fig.update_layout(xaxis_title=None)
    return fig


def compare_bar(df: pd.DataFrame, current_label: str, previous_label: str, title: str):
    """Grouped bars of two years per state (df from compare_table)."""
    long = df.melt(id_vars="state", value_vars=["current", "previous"],
                   var_name="year", value_name="value")
    long["year"] = long["year"].map({"current": current_label, "previous": previous_label})
    fig = px.bar(long, x="state", y="value", color="year", barmode="group", title=title)
    fig.update_layout(xaxis_title=None)
    return fig


def category_bar(df: pd.DataFrame, title: str):
    d = df.sort_values("count")
    fig = px.bar(d, x="count", y="category", orientation="h", title=title)
    fig.update_layout(yaxis_title=None)
    return fig
