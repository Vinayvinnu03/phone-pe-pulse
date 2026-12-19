"""PhonePe Pulse dashboard. Run with: streamlit run app.py"""
import streamlit as st

from src import dashboard_charts as charts
from src import dashboard_data as data

st.set_page_config(page_title="PhonePe Pulse", layout="wide")


def sidebar_filters() -> dict:
    """Render the 10 dropdowns and return the selections."""
    years = data.available_years()
    st.sidebar.title("PhonePe Pulse")

    year = st.sidebar.selectbox(
        "Year", years, index=years.index(2025) if 2025 in years else len(years) - 1)
    quarter = st.sidebar.selectbox("Quarter", ["All", 1, 2, 3, 4])
    data_type = st.sidebar.selectbox("Data type", list(data.METRICS))
    metric_label = st.sidebar.selectbox(
        "Metric", list(data.METRICS[data_type]), key=f"metric_{data_type}")
    category = st.sidebar.selectbox(
        "Transaction category", ["All"] + data.category_names(),
        help="Used in the Categories tab (transaction counts only).")
    level = st.sidebar.selectbox(
        "Ranking level", ["State", "District"], help="Used in the Rankings tab.")
    state = st.sidebar.selectbox(
        "State", [data.STATE_ALL] + data.state_names(),
        help="Filters KPIs, district rankings, trends and category mix.")
    top_n = st.sidebar.selectbox("Top N", [5, 10, 15, 20], index=1)
    order = st.sidebar.selectbox("Sort order", ["Highest first", "Lowest first"])
    compare_year = st.sidebar.selectbox(
        "Compare with year", ["None"] + [y for y in years if y != year],
        help="Used in the Compare tab.")

    if year == max(years):
        st.sidebar.caption(f"{year} is a partial year.")

    return {
        "year": year, "quarter": quarter, "data_type": data_type,
        "metric_label": metric_label,
        "metric_col": data.METRICS[data_type][metric_label],
        "category": category, "level": level, "state": state,
        "top_n": top_n, "lowest_first": order == "Lowest first",
        "compare_year": compare_year,
    }


def period_text(f: dict) -> str:
    q = "all quarters" if f["quarter"] == "All" else f"Q{f['quarter']}"
    return f"{f['year']}, {q}"


def render_kpis(f: dict) -> None:
    k = data.kpis(f["year"], f["quarter"], f["state"])
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Transactions", charts.compact(k["count"]))
    c2.metric("Amount", charts.compact(k["amount"], "₹"))
    c3.metric("Avg. value", f"₹{k['amount'] / k['count']:,.0f}" if k["count"] else "n/a")
    c4.metric("Registered users", charts.compact(k["users"]))
    c5.metric("Registered merchants", charts.compact(k["merchants"]))
    st.caption(f"{f['state']} | {period_text(f)}")


def render_map(f: dict, geo: dict) -> None:
    df = data.summarize(f["data_type"], "State", f["year"], f["quarter"])
    st.subheader(f"{f['data_type']}: {f['metric_label']} by state")
    if data.is_cumulative(f["data_type"]) and f["quarter"] == "All":
        st.caption("Running totals: 'All' shows the latest quarter of the year.")
    if df.empty:
        st.info("No data for this selection.")
        return
    st.plotly_chart(charts.choropleth(df, geo, f["metric_col"]), width="stretch")


def render_rankings(f: dict) -> None:
    df = data.summarize(f["data_type"], f["level"], f["year"], f["quarter"])
    if f["level"] == "District" and f["state"] != data.STATE_ALL:
        df = df[df["state"] == f["state"]]
    elif f["level"] == "State" and f["state"] != data.STATE_ALL:
        st.caption("The State filter does not apply to the state ranking.")
    if df.empty:
        st.info("No data for this selection.")
        return
    side = "Lowest" if f["lowest_first"] else "Top"
    title = f"{side} {f['top_n']} {f['level'].lower()}s by {f['metric_label'].lower()} ({period_text(f)})"
    st.plotly_chart(
        charts.ranking_bar(df, f["metric_col"], f["top_n"], f["lowest_first"], title),
        width="stretch")


def render_trends(f: dict) -> None:
    df = data.trend(f["data_type"], f["metric_col"], f["state"])
    title = f"{f['metric_label']} per quarter: {f['state']}"
    st.plotly_chart(charts.trend_line(df, f["metric_col"], title), width="stretch")


def render_categories(f: dict) -> None:
    st.caption("Category data covers transaction counts only.")
    left, right = st.columns(2)

    mix = data.category_mix(f["year"], f["quarter"], f["state"])
    if mix.empty:
        left.info("No data for this selection.")
    else:
        left.plotly_chart(
            charts.category_bar(mix, f"Category mix: {f['state']} ({period_text(f)})"),
            width="stretch")

    by_state = data.category_by_state(f["category"], f["year"], f["quarter"])
    if by_state.empty:
        right.info("No data for this selection.")
    else:
        name = "all" if f["category"] == "All" else f["category"].lower()
        right.plotly_chart(
            charts.ranking_bar(by_state, "count", f["top_n"], f["lowest_first"],
                               f"States by {name} transactions"),
            width="stretch")


def render_compare(f: dict) -> None:
    if f["compare_year"] == "None":
        st.info("Pick a year in 'Compare with year' to see this tab.")
        return
    table = data.compare_table(
        f["data_type"], f["metric_col"], f["year"], f["compare_year"], f["quarter"])
    if f["lowest_first"]:
        ranked = table.nsmallest(f["top_n"], "current")
    else:
        ranked = table.nlargest(f["top_n"], "current")
    title = f"{f['metric_label']}: {f['year']} vs {f['compare_year']}"
    st.plotly_chart(
        charts.compare_bar(ranked, str(f["year"]), str(f["compare_year"]), title),
        width="stretch")
    shown = ranked.rename(columns={
        "state": "State", "current": str(f["year"]),
        "previous": str(f["compare_year"]), "change_pct": "Change %"})
    st.dataframe(shown, hide_index=True, width="stretch")


def main() -> None:
    geo = data.load_geo()
    f = sidebar_filters()

    if data.summarize("Transactions", "State", f["year"], f["quarter"]).empty:
        st.warning("No data for this year and quarter.")
        st.stop()

    st.title("PhonePe Pulse Dashboard")
    render_kpis(f)

    tabs = st.tabs(["Map", "Rankings", "Trends", "Categories", "Compare"])
    with tabs[0]:
        render_map(f, geo)
    with tabs[1]:
        render_rankings(f)
    with tabs[2]:
        render_trends(f)
    with tabs[3]:
        render_categories(f)
    with tabs[4]:
        render_compare(f)


main()