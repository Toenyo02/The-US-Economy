# -*- coding: utf-8 -*-
"""GDP-EDA

Original file is located at
    https://colab.research.google.com/drive/15F28QyGzcLmxLoUFd9wcq56rGFzBbQnX

## **U.S. GDP and the business cycle**
---


**Research question**. How fast has U.S. real GDP grown since 2000, and how does growth differ across expansion and recession quarters?

**The notebook follows the workflow from Empirical Exercise 2:** inspect the FRED data, calculate percentage changes, reshape the data, summarize groups, and plot the distributions. In the dashboard, industrial production and consumer sentiment add context to the GDP results.

**Notes:**

Run in Jupyter or Google Colab. Run all cells in order. The default uses a built-in FRED snapshot so your numbers match the presentation. Set use_snapshot = False to download updated data. The snapshot supports a starting year of 2000 or later.

| Series | Source and units |
| --- | --- |
| [GDPC1](https://fred.stlouisfed.org/series/GDPC1) | BEA real GDP, billions of chained 2017 dollars at a seasonally adjusted annual rate |
| [GDP](https://fred.stlouisfed.org/series/GDP) | BEA nominal GDP, billions of current dollars at a seasonally adjusted annual rate |
| [USRECQ](https://fred.stlouisfed.org/series/USRECQ) | St. Louis Fed recession indicator based on NBER turning points, 1 = recession and 0 = expansion |
| [INDPRO](https://fred.stlouisfed.org/series/INDPRO) | Federal Reserve industrial production, monthly seasonally adjusted index, 2017 = 100 |
| [UMCSENT](https://fred.stlouisfed.org/series/UMCSENT) | Surveys of Consumers, University of Michigan, Consumer Sentiment ©, monthly index, 1966 Q1 = 100, not seasonally adjusted |

---

## **Data Loading and Import**

_Methodology:_

Use .shape, .head(), .tail(), and .dtypes to check what FRED returned. The embedded CSVs below are source observations. The remaining cells calculate the results from those observations. FRED snapshot retrieved December 3, 2026.
"""

from io import StringIO

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st
from IPython.display import display

start_year = 2000
use_snapshot = True

sns.set_theme(style="whitegrid")
pd.set_option("display.max_columns", 20)

use_snapshot = False

urls = {
    "GDP": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=GDPC1,GDP,USRECQ",
    "INDPRO": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=INDPRO",
    "UMCSENT": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=UMCSENT",}

if use_snapshot and start_year < 2000:
    raise ValueError("Choose 2000 or later, or set use_snapshot = False.")

raw = {}
for series in urls:
    source = StringIO(snapshot[series]) if use_snapshot else urls[series]
    raw[series] = pd.read_csv(source, parse_dates=["observation_date"], na_values=["."])

print("Raw GDP shape:", raw["GDP"].shape)
display(raw["GDP"].head(3))
display(raw["GDP"].tail(3))
display(raw["GDP"].dtypes)

"""## **Align the dates and check for gaps**

Each GDP row represents one quarter. The industrial production and sentiment rows start as months. Group them by quarter and take the mean of the three monthly observations. If a month is missing, keep the quarter blank for that series. January through March belong to Q1.

The working table begins one year before the analysis window. Reindexing puts any missing quarter back on the calendar, so pct_change(4) will always refer to the same quarter one year earlier. Keep missing observations as NaN.
"""

levels = raw["GDP"].rename(columns={
    "GDPC1": "real_gdp", "GDP": "nominal_gdp", "USRECQ": "recession"
}).copy()
levels["quarter"] = levels["observation_date"].dt.to_period("Q")
levels = levels.set_index("quarter").sort_index()
levels = levels[["real_gdp", "nominal_gdp", "recession"]]

print("Duplicate GDP quarters:", levels.index.duplicated().sum())
if levels.index.has_duplicates:
    raise ValueError("Check the GDP source for duplicate quarters.")

start = pd.Period(f"{start_year}Q1", freq="Q")
last = levels["real_gdp"].last_valid_index()
if last is None or last < start:
    raise ValueError("Choose a starting year covered by the real GDP data.")

quarters = pd.period_range(start - 4, last, freq="Q", name="quarter")
levels = levels.reindex(quarters)

for series, column in {"INDPRO": "industrial_production", "UMCSENT": "sentiment"}.items():
    monthly = raw[series].copy()
    if monthly["observation_date"].dt.to_period("M").duplicated().any():
        raise ValueError(f"Check {series} for duplicate months.")
    monthly["quarter"] = monthly["observation_date"].dt.to_period("Q")
    grouped = monthly.groupby("quarter")[series]
    levels[column] = grouped.mean().where(grouped.count().eq(3))

print("Missing observations in the working period:")
display(levels.isna().sum().rename("missing"))

"""## **Growth Calculation**

In Empirical Exercise 2, pct_change() * 100 measured monthly employment growth. Here, each row is a quarter. Use pct_change(1) for growth from the previous quarter and pct_change(4) for the change from the same quarter last year.


- QoQ: \(100 \times (GDP_t / GDP_{t-1} - 1)\)

- YoY: \(100 \times (GDP_t / GDP_{t-4} - 1)\)

- Annualized QoQ: \(100 \times ((1 + g)^4 - 1)\), where \(g\) is QoQ growth as a decimal. This expresses the pace if that quarter's growth repeated for four quarters.
Use QoQ for the recession comparison and YoY to put GDP and industrial production growth on a comparable time basis. Keep sentiment in index points.
"""

quarterly_growth = levels["real_gdp"].pct_change(1, fill_method=None)

growth = levels.copy()
growth["real_qoq_pct"] = quarterly_growth * 100
growth["real_yoy_pct"] = levels["real_gdp"].pct_change(4, fill_method=None) * 100
growth["real_annualized_pct"] = ((1 + quarterly_growth) ** 4 - 1) * 100
growth["industrial_yoy_pct"] = levels["industrial_production"].pct_change(4, fill_method=None) * 100
growth["cycle"] = levels["recession"].map({0: "Expansion", 1: "Recession"})
analysis = growth.loc[start:].copy()

columns = ["real_qoq_pct", "real_annualized_pct", "real_yoy_pct",
           "industrial_yoy_pct", "sentiment", "cycle"]
display(analysis[columns].tail(5).round(2))
display(analysis[columns[:-1]].describe().round(2))



"""## **Reshape, summarize, and compare**
As in class, reset_index().melt() stacks the two YoY growth columns into a long table for Seaborn. For the recession comparison, groupby().agg() calculates each phase's sample size, mean, median, and standard deviation. The boxplot shows the middle half of the distribution and keeps unusually large observations visible.
"""

long = (
    analysis[["real_yoy_pct", "industrial_yoy_pct"]]
    .rename(columns={"real_yoy_pct": "Real GDP", "industrial_yoy_pct": "Industrial production"})
    .reset_index()
    .melt(id_vars="quarter", var_name="series", value_name="growth_pct")
    .dropna(subset=["growth_pct"])
)
long["date"] = long["quarter"].dt.to_timestamp()
display(long.head())

cycle_growth = analysis.dropna(subset=["cycle", "real_qoq_pct"])
growth_summary = cycle_growth.groupby("cycle")["real_qoq_pct"].agg(
    quarters="count", mean_pct="mean", median_pct="median", stdev_pct="std",
    min_pct="min", max_pct="max"
)
display(growth_summary.round(2))

"""## **National economic scorecard and dashboard**

The scorecard puts the latest GDP level, annualized growth, and YoY growth above the charts. Recession shading marks quarters flagged by USRECQ. Industrial production covers a narrower part of the economy than GDP. The sentiment chart reports survey index points.
"""

latest = analysis.iloc[-1]
print(f"{analysis.index[-1]} real GDP: ${latest['real_gdp'] / 1000:.2f} trillion")
print(f"Annualized QoQ growth: {latest['real_annualized_pct']:+.2f}%")
print(f"YoY growth: {latest['real_yoy_pct']:+.2f}%")
print(f"Unannualized QoQ growth: {latest['real_qoq_pct']:+.2f}%")

navy, teal, orange = "#14283f", "#007f7a", "#ae4c29"
dates = analysis.index.to_timestamp()
recessions = analysis.index[analysis["recession"].eq(1)]
fig, axes = plt.subplots(2, 2, figsize=(14, 9), facecolor="#f5f8f9")
ax_level, ax_cycle, ax_growth, ax_sentiment = axes.flat

ax_level.plot(dates, analysis["real_gdp"] / 1000, color=teal, linewidth=2.4)
ax_level.set(title="Real GDP level", ylabel="Trillions of chained 2017 dollars")

sns.boxplot(data=cycle_growth, x="cycle", y="real_qoq_pct",
            order=["Expansion", "Recession"], ax=ax_cycle, color="#76bbb5",
            width=0.45, fliersize=4)
ax_cycle.set(title="Real GDP growth by phase", xlabel="", ylabel="QoQ change (%)")

sns.lineplot(data=long, x="date", y="growth_pct", hue="series",
             hue_order=["Real GDP", "Industrial production"], palette=[teal, orange],
             estimator=None, linewidth=2, ax=ax_growth)
ax_growth.set(title="Real GDP and industrial production", ylabel="YoY change (%)")
if ax_growth.get_legend():
    ax_growth.legend(title=None, frameon=False, loc="upper left")

ax_sentiment.plot(dates, analysis["sentiment"], color="#61559b", linewidth=2.2)
ax_sentiment.set(title="Consumer sentiment", ylabel="Index points (1966 Q1 = 100)")

for ax in [ax_level, ax_growth, ax_sentiment]:
    ax.margins(x=0.025)
    for quarter in recessions:
        ax.axvspan(quarter.start_time, (quarter + 1).start_time,
                   color="#637486", alpha=0.15, linewidth=0)
    ax.set_xlabel("")
for ax in [ax_cycle, ax_growth]:
    ax.axhline(0, color="#637486", linewidth=0.9)
for ax in axes.flat:
    ax.spines[["top", "right"]].set_visible(False)
    title = ax.get_title()
    ax.set_title("")
    ax.set_title(title, loc="left", color=navy, fontweight="bold")

fig.suptitle("U.S. GDP and the business cycle", x=0.06, ha="left",
             fontsize=24, color=navy, fontweight="bold")
fig.text(0.06, 0.907,
         f"{analysis.index[-1]}     Real GDP ${latest['real_gdp'] / 1000:.2f}T"
         f"     |     Annualized QoQ {latest['real_annualized_pct']:+.2f}%"
         f"     |     YoY {latest['real_yoy_pct']:+.2f}%",
         fontsize=13, color=teal, fontweight="bold")
fig.text(0.06, 0.025, "Sources via FRED: BEA, Federal Reserve and University of Michigan. "
         "Shading shows USRECQ recession quarters.", fontsize=9, color=navy)
fig.tight_layout(rect=(0.045, 0.06, 0.985, 0.875))
plt.show()

"""## **Live Data**"""

# @title Display template (HTML, CSS and JavaScript)
# Load the embedded display assets. The analysis and live refresh code are in the other cells.
from base64 import b64decode
from zlib import decompress

dashboard_assets = (
    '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'
    '5P8DrSu9dA=='
)
scorecard_template = decompress(b64decode(dashboard_assets)).decode("utf-8")


# Fallback for running just the two dashboard cells in a fresh runtime.
def scorecard_data_functions():
    import pandas as pd

    urls = {
        "GDP": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=GDPC1,GDP,USRECQ",
        "INDPRO": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=INDPRO",
        "UMCSENT": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=UMCSENT",
    }

    from urllib.request import urlopen

    def load_fred():
        raw = {}
        for series, url in urls.items():
            with urlopen(url, timeout=15) as source:
                raw[series] = pd.read_csv(source, parse_dates=["observation_date"], na_values=["."])
        return raw


    def align_quarters(raw, start_year):
        levels = raw["GDP"].rename(columns={
            "GDPC1": "real_gdp", "GDP": "nominal_gdp", "USRECQ": "recession"
        }).copy()
        levels["quarter"] = levels["observation_date"].dt.to_period("Q")
        levels = levels.set_index("quarter").sort_index()
        levels = levels[["real_gdp", "nominal_gdp", "recession"]]

        if levels.index.has_duplicates:
            raise ValueError("Check the GDP source for duplicate quarters.")

        start = pd.Period(f"{start_year}Q1", freq="Q")
        last = levels["real_gdp"].last_valid_index()
        if last is None or last < start:
            raise ValueError("Choose a starting year covered by the real GDP data.")

        quarters = pd.period_range(start - 4, last, freq="Q", name="quarter")
        levels = levels.reindex(quarters)

        for series, column in {"INDPRO": "industrial_production", "UMCSENT": "sentiment"}.items():
            monthly = raw[series].copy()
            if monthly["observation_date"].dt.to_period("M").duplicated().any():
                raise ValueError(f"Check {series} for duplicate months.")
            monthly["quarter"] = monthly["observation_date"].dt.to_period("Q")
            grouped = monthly.groupby("quarter")[series]
            levels[column] = grouped.mean().where(grouped.count().eq(3))
        return levels


    def calculate_growth(levels):
        quarterly_growth = levels["real_gdp"].pct_change(1, fill_method=None)

        growth = levels.copy()
        growth["real_qoq_pct"] = quarterly_growth * 100
        growth["real_yoy_pct"] = levels["real_gdp"].pct_change(4, fill_method=None) * 100
        growth["real_annualized_pct"] = ((1 + quarterly_growth) ** 4 - 1) * 100
        growth["industrial_yoy_pct"] = levels["industrial_production"].pct_change(4, fill_method=None) * 100
        growth["cycle"] = levels["recession"].map({0: "Expansion", 1: "Recession"})
        return growth.iloc[4:].copy()

    return load_fred, align_quarters, calculate_growth

import json
from datetime import datetime, timezone
from IPython.display import JSON, Javascript, display

if "scorecard_template" not in globals():
    raise RuntimeError("Run the Display template cell just above this cell first.")

try:
    dashboard_load, dashboard_align, dashboard_growth = load_fred, align_quarters, calculate_growth
except NameError:
    dashboard_load, dashboard_align, dashboard_growth = scorecard_data_functions()

dashboard_start_year = globals().get("start_year", 2000)

def scorecard_rows(frame):
    # Adapt the same pandas results to the names the browser charts use.
    columns = {
        "real_gdp": "real", "nominal_gdp": "nominal",
        "real_qoq_pct": "qoq", "real_yoy_pct": "yoy",
        "real_annualized_pct": "annual", "industrial_yoy_pct": "industry",
        "sentiment": "sentiment", "cycle": "phase",
    }
    dashboard = frame[list(columns)].rename(columns=columns).copy()
    dashboard[["real", "nominal"]] = dashboard[["real", "nominal"]] / 1000
    dashboard.insert(0, "year", dashboard.index.year)
    dashboard.insert(0, "quarter", dashboard.index.astype(str))
    # pandas serializes missing observations as null for JavaScript.
    return json.loads(dashboard.to_json(orient="records", double_precision=10))

def load_scorecard_data():
    # Use the same pandas calculations as the notebook's earlier sections.
    current_raw = dashboard_load()
    current_levels = dashboard_align(current_raw, dashboard_start_year)
    current_analysis = dashboard_growth(current_levels)
    return {
        "rows": scorecard_rows(current_analysis),
        "downloaded_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }

def fetch_scorecard_updates():
    return JSON(load_scorecard_data())

try:
    from google.colab import output
except ImportError:
    output = None
if output is not None:
    output.register_callback("eco3630.refreshGDPScorecard", fetch_scorecard_updates)

existing_analysis = globals().get("analysis")
if existing_analysis is None:
    # This also works if the upstream cells were skipped or the runtime restarted.
    starting_data = load_scorecard_data()
else:
    starting_data = {
        "rows": scorecard_rows(existing_analysis),
        "downloaded_at": globals().get("initial_fred_download"),
    }

# Render the markup and start the event handlers through IPython's JavaScript
# output. Colab treats that output like a %%javascript cell.
style = scorecard_template.split("<style>", 1)[1].split("</style>", 1)[0]
style = style.replace(":root{", ":host{").replace("body{", ":host{display:block;")
body = scorecard_template.split("<body>", 1)[1].split("</body>", 1)[0]
markup, app_script = body.split("<script>", 1)
app_script = app_script.split("</script>", 1)[0]
markup = markup.replace("__NOTEBOOK_ROWS__", json.dumps(starting_data["rows"]))
app_script = app_script.replace("__INITIAL_DOWNLOAD__", json.dumps(starting_data["downloaded_at"]))
app_script = app_script.replace('document.querySelector("#observations")', 'dashboardRoot.querySelector("#observations")')
app_script = app_script.replace("document.getElementById(id)", "dashboardRoot.getElementById(id)")
app_script = app_script.replace("document.body.append(link);", "dashboardRoot.append(link);")
app_script = app_script.replace(
    "const colabKernel = window.google?.colab?.kernel;",
    "const isColabOutput = " + json.dumps(output is not None) + ";",
)
app_script = app_script.replace("if (colabKernel?.invokeFunction) {", "if (isColabOutput) {")
app_script = app_script.replace(
    '    const result = await colabKernel.invokeFunction("eco3630.refreshGDPScorecard", [], {});',
    """    const colabKernel = window.google?.colab?.kernel;
    if (!colabKernel?.invokeFunction) throw new Error("Connect the Colab runtime and rerun this cell.");
    const result = await colabKernel.invokeFunction("eco3630.refreshGDPScorecard", [], {});""",
)

shell = "<style>" + style + "</style>" + markup
bootstrap = (
    "(() => {\n"
    'const outputArea = document.querySelector("#output-area") || document.body;\n'
    'const host = document.createElement("div");\n'
    'outputArea.append(host);\n'
    'const dashboardRoot = host.attachShadow({mode:"open"});\n'
    "dashboardRoot.innerHTML = " + json.dumps(shell) + ";\n"
    + app_script + "\n})();"
)
display(Javascript(bootstrap))
st.pyplot(plt.gcf())
plt.close()
