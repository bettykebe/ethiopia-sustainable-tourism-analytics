"""Streamlit dashboard for the Ethiopia sustainable tourism portfolio."""
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
st.set_page_config(page_title="Ethiopia Sustainable Tourism", page_icon="🌍", layout="wide")
st.title("Ethiopia | Sustainable Tourism Data Explorer")
st.caption("Portfolio dashboard · public secondary data · definitions and limitations are documented")

@st.cache_data
def load_csv(name):
    return pd.read_csv(DATA / name)

arrivals = load_csv("ethiopia_owid_international_tourist_trips.csv")
receipts = load_csv("ethiopia_tourism_annual.csv")
context = load_csv("ethiopia_tourism_context_indicators.csv")
heritage = load_csv("ethiopia_unesco_heritage_sites.csv")
reconciliation = load_csv("indicator_definition_reconciliation.csv")
sources = load_csv("data_source_register.csv")
fiscal = load_csv("ethiopia_recent_fiscal_year_tourism_announcement.csv")
invest_chart = load_csv("ethiopia_arrivals_invest_in_ethiopia_2026.csv")

value_col = "Arrivals of tourists from abroad"
arrivals["arrivals_millions"] = arrivals[value_col] / 1_000_000
arrivals = arrivals.sort_values("Year")

st.info("The main demand series is OWID's annual arrivals indicator (1995–2024). Other arrival estimates with unclear or different definitions are shown only in the source-comparison section, not merged into this series.")

c1, c2, c3 = st.columns(3)
c1.metric("Years covered", f"{arrivals['Year'].min()}–{arrivals['Year'].max()}")
c2.metric("Annual observations", f"{len(arrivals):,}")
c3.metric("2024 OWID arrivals", f"{arrivals.loc[arrivals['Year'].eq(2024), 'arrivals_millions'].iloc[0]:.3f} million" if (arrivals['Year'] == 2024).any() else "Not available")

st.subheader("1. International tourist arrivals")
start, end = st.slider("Select year range", int(arrivals.Year.min()), int(arrivals.Year.max()), (int(arrivals.Year.min()), int(arrivals.Year.max())))
view = arrivals[arrivals.Year.between(start, end)]
fig = px.line(view, x="Year", y="arrivals_millions", markers=True,
              labels={"arrivals_millions": "Arrivals (millions)", "Year": "Year"},
              title="Annual arrivals of tourists from abroad")
st.plotly_chart(fig, use_container_width=True)

view = view.copy()
view["year_on_year_change_pct"] = view[value_col].pct_change() * 100
fig_yoy = px.bar(view.dropna(subset=["year_on_year_change_pct"]), x="Year", y="year_on_year_change_pct",
                 labels={"year_on_year_change_pct": "Change (%)"}, title="Year-on-year percentage change")
st.plotly_chart(fig_yoy, use_container_width=True)

st.subheader("2. Tourism receipts — separate source series")
st.caption("These values come from the UN Tourism destination factsheet and are not joined to OWID arrivals. The factsheet's arrival values are rounded and the underlying definitions may differ.")
rec = receipts.copy()
fig_rec = px.line(rec, x="year", y="international_tourism_receipts_usd_billions", markers=True,
                  labels={"year": "Year", "international_tourism_receipts_usd_billions": "Receipts (USD billions)"},
                  title="International tourism receipts")
st.plotly_chart(fig_rec, use_container_width=True)

st.subheader("3. Sustainability and tourism context indicators")
st.dataframe(context, use_container_width=True, hide_index=True)

st.subheader("4. UNESCO World Heritage properties")
fig_map = px.scatter_geo(heritage, lat="latitude_approx", lon="longitude_approx", color="heritage_type",
                         hover_name="site", hover_data={"administrative_area_label": True, "inscription_year": True,
                         "latitude_approx": ':.2f', "longitude_approx": ':.2f'},
                         scope="africa", title="Approximate representative coordinates of Ethiopia's UNESCO properties")
st.plotly_chart(fig_map, use_container_width=True)
st.caption("The coordinates are approximate representative points, not official property boundaries or visitor locations. The map shows heritage assets, not tourism flows.")

st.subheader("5. Alternative arrivals estimate — source comparison only")
st.caption("This approximate series was visually transcribed from the Invest in Ethiopia 2026 chart. It is displayed separately and is not used in the main analysis because its precise indicator definition is not specified in the chart caption.")
st.dataframe(invest_chart, use_container_width=True, hide_index=True)

st.subheader("6. Source-definition reconciliation")
st.dataframe(reconciliation, use_container_width=True, hide_index=True)
st.warning("Do not compare the 2024 OWID/UN Tourism overnight-arrival series directly with the approximate 1.30 million value visually transcribed from the Invest in Ethiopia chart or the fiscal-year headline. Their definitions, periods and coverage are not established as equivalent.")
st.subheader("7. Recent fiscal-year announcement — context only")
st.dataframe(fiscal, use_container_width=True, hide_index=True)

with st.expander("Data sources and limitations"):
    st.dataframe(sources, use_container_width=True, hide_index=True)
    st.markdown("""
    - Arrivals are annual trips/arrivals, not necessarily unique people.
    - OWID's selected indicator does not provide monthly, regional, purpose-of-travel, origin-market or accommodation detail.
    - Receipts are kept as a separate series; do not calculate receipts per OWID arrival from these files.
    - Context indicators refer to different reference years and definitions.
    - UNESCO points describe the heritage inventory, not visitor numbers, accessibility, conservation condition or local benefits.
    - This dashboard is descriptive. It does not establish causal relationships or provide a validated forecast.
    """)
