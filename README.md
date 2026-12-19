# PhonePe Pulse Data Visualization and Exploration

An end-to-end data project: clone the open [PhonePe Pulse](https://github.com/PhonePe/pulse) data, clean it with Python and Pandas, store it in SQLite, and explore it in an interactive Streamlit dashboard with a live India map built with Plotly.

**Live demo:**https://phone-pe-pulse-bxoogiidkciba6kkpzmqpv.streamlit.app/
**Demo video:** _add your LinkedIn post link here_

![Dashboard overview](docs/screenshots/overview.png)

## Features

- Interactive India choropleth map by state
- 10 dropdown filters: year, quarter, data type, metric, transaction category, ranking level, state, top N, sort order, compare-with-year
- KPI cards: transactions, amount, average value, registered users, registered merchants
- Five views: **Map**, **Rankings** (state or district), **Trends** (quarter by quarter), **Categories**, **Compare** (two years side by side with % change)
- All numbers are read from a local SQLite database

## Tech stack

Python, Pandas, SQLite, Streamlit, Plotly, Git.

## Data available in this version

| Section                  | Transactions      | Users            | Merchants            |
| ------------------------ | ----------------- | ---------------- | -------------------- |
| Aggregated (state level) | count by category | registered users | registered merchants |
| Map (district level)     | count and amount  | registered users | registered merchants |
| Top (districts)          | count             | registered users | registered merchants |

Not present in this version of the Pulse data, so not in the dashboard: insurance, app opens, device brands, pincode-level data, and transaction amount by category (aggregated transactions carry counts only).

Notes:

- Registered users and merchants are running totals. When Quarter is set to "All", the dashboard shows the latest quarter of the selected year instead of adding quarters together.
- The latest year in the data is a partial year.

## Project structure

```
phonepe-pulse/
├── app.py                    # Streamlit dashboard (UI and tabs)
├── requirements.txt
├── data/
│   ├── pulse/                # cloned PhonePe Pulse data (git-ignored)
│   ├── india_states.geojson  # state boundaries for the map
│   └── phonepe.db            # SQLite database built by load_db
└── src/
    ├── extract.py            # clones the Pulse repository
    ├── inspect_keys.py       # explores the JSON structure
    ├── transform.py          # cleans the JSON into DataFrames
    ├── test_transform.py     # checks the transformations
    ├── load_db.py            # writes the DataFrames to SQLite
    ├── get_geo.py            # downloads the India GeoJSON
    ├── check_geo.py          # compares state names with the map
    ├── verify_db.py          # sanity checks on the database
    ├── show_schema.py        # prints table columns
    ├── queries.py            # SQL queries
    ├── dashboard_data.py     # data access and filtering for the app
    └── dashboard_charts.py   # Plotly chart builders
```

## Workflow

1. **Extract** - `extract.py` clones the Pulse repository into `data/pulse`.
2. **Transform** - `transform.py` walks the state-level JSON files and builds nine tables (aggregated, map and top, each for transactions, users and merchants). State and district names are cleaned, and duplicate and empty rows are dropped. `test_transform.py` checks shapes, nulls and state names.
3. **Load** - `load_db.py` writes the tables to `data/phonepe.db`.
4. **Visualize** - `app.py` reads from SQLite through `dashboard_data.py` and draws charts with `dashboard_charts.py`.

State names are mapped to the GeoJSON names in `dashboard_data.py` (for example "Andaman & Nicobar Islands" is drawn as "Andaman & Nicobar") so the map colours every state.

## Getting started

Requires Python 3.10 or newer and Git.

```bash
git clone https://github.com/Vinayvinnu03/phone-pe-pulse.git
cd phone-pe-pulse

python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
```

Build the data (run from the project root):

```bash
python -m src.extract      # clone the Pulse data
python -m src.get_geo      # download the India GeoJSON (set the URL in the file first)
python -m src.load_db      # transform and load into data/phonepe.db
```

Optional checks:

```bash
python -m src.test_transform
python -m src.verify_db
python -m src.check_geo
```

Start the dashboard:

```bash
streamlit run app.py
```

Then open http://localhost:8501.

## Database tables

| Table           | Columns                                              |
| --------------- | ---------------------------------------------------- |
| agg_transaction | state, year, quarter, category, count                |
| agg_user        | state, year, quarter, registered_users               |
| agg_merchant    | state, year, quarter, registered_merchants           |
| map_transaction | state, year, quarter, district, count, amount        |
| map_user        | state, year, quarter, district, registered_users     |
| map_merchant    | state, year, quarter, district, registered_merchants |
| top_transaction | state, year, quarter, district, count                |
| top_user        | state, year, quarter, district, registered_users     |
| top_merchant    | state, year, quarter, district, registered_merchants |

## Deployment

The app can be hosted free on [Streamlit Community Cloud](https://streamlit.io/cloud): push the repo to GitHub, choose `app.py` as the entry point, and make sure `data/phonepe.db` and `data/india_states.geojson` are committed so the app has its data.

## Data source and credits

Data from the open-source [PhonePe Pulse](https://github.com/PhonePe/pulse) repository. This is an independent learning project and is not affiliated with PhonePe.
