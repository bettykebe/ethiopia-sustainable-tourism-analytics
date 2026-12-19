# Data-Driven Insights for Sustainable Tourism in Ethiopia

**Portfolio project | Python, Pandas, Matplotlib, Seaborn, Plotly and Streamlit**

## Project overview

This project explores publicly available information about international tourism demand, tourism receipts, selected sustainability context indicators and Ethiopia's UNESCO World Heritage properties. It is designed as a transparent, reproducible exploratory data analysis (EDA) project relevant to sustainable destination planning.

### Research questions

1. How has the annual international tourist-arrival series for Ethiopia changed over time?
2. Which periods show substantial year-on-year changes?
3. What separate information is available about international tourism receipts and tourism's economic context?
4. What does the UNESCO World Heritage inventory reveal about the geographic distribution and type of recognized heritage assets?
5. What data gaps prevent stronger analysis of smart and sustainable destination management?

## Important analytical decision: one primary arrivals series

The primary tourist-arrivals series is **Our World in Data (OWID), “Arrivals of tourists from abroad,” sourced from UN Tourism**, covering 1995–2024 in the supplied CSV. It is used for the main historical trend and year-on-year analysis.

The project deliberately does **not** merge the following with the OWID series:

- The approximate arrival values visually transcribed from the *Invest in Ethiopia 2026* chart. Its precise indicator definition is not specified in the chart caption, and its 2024 value differs materially from the OWID/UN Tourism value.
- The Ethiopian fiscal-year visitor and revenue announcement reported by EBC in September 2026. It is a fiscal-year headline, and the article does not specify statistical coverage or definitions sufficiently for direct comparison with calendar-year indicators.

The UN Tourism destination-factsheet arrivals and receipts table is retained as a **separate source series**. Factsheet arrivals are rounded to 0.1 million, and the factsheet's indicator notes differ from the OWID indicator. Receipts are therefore visualized independently. The project does not join these receipts to OWID arrivals, calculate revenue per OWID arrival, or calculate a correlation between the two.

## Data inventory

| File | Use | Important limitation |
|---|---|---|
| `ethiopia_owid_international_tourist_trips.csv` | Primary annual arrivals series, 1995–2024 | Annual trips/arrivals; not unique people; no monthly, origin, purpose or regional breakdown in this indicator |
| `ethiopia_arrivals_invest_in_ethiopia_2026.csv` | Approximate chart-transcribed arrivals series, retained for source comparison only | Definition is not specified in chart caption; not merged with OWID data |
| `ethiopia_tourism_annual.csv` | Separate factsheet series for arrivals, receipts and expenditure, 2015–2024 | Arrivals rounded; receipts and arrivals are not merged with OWID series |
| `ethiopia_tourism_context_indicators.csv` | Economic and seasonality context indicators | Indicators refer to different years and definitions; not a single panel dataset |
| `ethiopia_unesco_heritage_sites.csv` | Heritage inventory and approximate coordinate map | Representative points only; not official boundaries or visitor data |
| `indicator_definition_reconciliation.csv` | Documents apparent differences between published indicators | Not used to create a combined numerical series |
| `ethiopia_recent_fiscal_year_tourism_announcement.csv` | Recent policy/industry context | Fiscal-year headline; not directly comparable with calendar-year series |
| `data_source_register.csv` | Source register and limitations | Some sources are potential follow-up sources, not datasets used in analysis |

## Project structure

```text
ethiopia_sustainable_tourism_complete/
├── app.py
├── README.md
├── requirements.txt
├── data/
│   ├── data_source_register.csv
│   ├── ethiopia_owid_international_tourist_trips.csv
│   ├── ethiopia_tourism_annual.csv
│   ├── ethiopia_tourism_context_indicators.csv
│   ├── ethiopia_unesco_heritage_sites.csv
│   ├── ethiopia_recent_fiscal_year_tourism_announcement.csv
│   └── indicator_definition_reconciliation.csv
├── notebooks/
│   └── 01_complete_analysis.ipynb
├── src/
│   └── run_analysis.py
└── outputs/
    ├── figures/
    └── tables/
```

## Setup on Windows using VS Code

### 1. Extract and open the project

1. Download and extract the ZIP file.
2. Open VS Code.
3. Select **File → Open Folder** and choose `ethiopia_sustainable_tourism_complete`.
4. Open **Terminal → New Terminal**. The terminal should be at the project root (the folder containing `README.md`).

### 2. Create a virtual environment (recommended)

In PowerShell, run:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If Python 3.12 is not installed, use the Python version selected in VS Code, for example `python -m venv .venv`, then activate it and install requirements. Select `.venv` as the Jupyter kernel in VS Code.

If PowerShell blocks activation, use this for the current terminal session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 3. Run the reproducible analysis

From the project root:

```powershell
python src/run_analysis.py
```

The script performs basic data-quality checks, prepares the OWID arrivals series and writes tables and charts to `outputs/`.

### 4. Open the Jupyter notebook

Open `notebooks/01_complete_analysis.ipynb` in VS Code. Select the `.venv` kernel and run the cells from top to bottom. If you have not created a virtual environment, select the Python interpreter where the requirements were installed.

### 5. Launch the interactive dashboard

From the project root:

```powershell
streamlit run app.py
```

Streamlit will print a local address (usually `http://localhost:8501`) for the dashboard.

## Methods

- Data inspection: dimensions, schema, missingness, duplicate rows/years, year continuity, negative and zero values.
- Preparation: numeric conversion, chronological sorting, explicit annual arrivals in millions and year-on-year percentage change.
- Descriptive analysis: summary statistics and period-level summaries.
- Visualization: annual arrivals trend, year-on-year changes, a separate tourism-receipts series, and a map of approximate UNESCO property coordinates.
- Contextual interpretation: source-definition reconciliation and documentation of data gaps.

## What this project does not claim

- It does not claim that UNESCO properties receive particular visitor volumes.
- It does not infer local economic benefits, employment effects, resident sentiment, conservation outcomes or environmental pressure from arrival counts.
- It does not make causal claims about why arrivals changed.
- It does not produce an operational forecast. The annual series is short and does not include explanatory variables suitable for a defensible predictive model.
- It does not treat the three different arrival/revenue reports as interchangeable.

## Key data gaps for future work

A stronger destination-management analysis would benefit from comparable monthly and regional arrivals, country of origin, purpose of visit, length of stay, accommodation occupancy, domestic tourism, tourism employment, local income distribution, protected-area visitation, water and energy use, waste, emissions, transport accessibility, and conservation-condition data. These should be added only when reliable sources, definitions and reference periods are available.

## Reproducibility and interpretation

The supplied CSV files are included in `data/`. The project does not download data automatically during analysis. Source URLs and known limitations are recorded in `data/data_source_register.csv`. If the source releases revised figures, preserve the original file, document the download date and update the source register before rerunning the analysis.

## Suggested portfolio description

> Developed a reproducible Python-based exploratory analysis of Ethiopia's international tourism trends using an annual UN Tourism series distributed by Our World in Data. Integrated separate tourism-receipts and sustainability-context indicators and mapped Ethiopia's UNESCO World Heritage inventory. Applied data-quality checks, trend analysis and interactive visualization while documenting indicator-definition differences and limitations to avoid misleading comparisons.
