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

st.title("U.S. GDP and Economic Growth")
st.caption("ECO 3630 | The U.S. Economy")

st.markdown("""
### Research Question
How fast has U.S. real GDP grown since 2000,
and how does growth differ across expansion
and recession quarters?
""")

start_year = st.slider(
    "Select Starting Year",
    min_value=2000,
    max_value=pd.Timestamp.now().year - 1,
    value=2000,
    step=1
)
use_snapshot = False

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
    
st.header("Data Loading and Inspection")
st.write("Raw GDP shape:", raw["GDP"].shape)

st.subheader("First Three Observations")
st.dataframe(raw["GDP"].head(3))

st.subheader("Latest Three Observations")
st.dataframe(raw["GDP"].tail(3))

st.subheader("Data Types")
st.dataframe(raw["GDP"].dtypes.astype(str))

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

st.write("Duplicate GDP quarters:", levels.index.duplicated().sum())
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

st.subheader("Missing Observations")
st.dataframe(
    levels.isna().sum().rename("missing")
)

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

columns = [
    "real_qoq_pct",
    "real_annualized_pct",
    "real_yoy_pct",
    "industrial_yoy_pct",
    "sentiment",
    "cycle"
]

st.header("GDP Growth Analysis")

st.subheader("Latest Five Quarters")
st.dataframe(
    analysis[columns].tail(5).round(2)
)

st.subheader("Descriptive Statistics")
st.dataframe(
    analysis[columns[:-1]].describe().round(2)
)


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

st.subheader("Reshaped Economic Data")
st.dataframe(long.head())


cycle_growth = analysis.dropna(subset=["cycle", "real_qoq_pct"])
growth_summary = cycle_growth.groupby("cycle")["real_qoq_pct"].agg(
    quarters="count", mean_pct="mean", median_pct="median", stdev_pct="std",
    min_pct="min", max_pct="max"
)
st.dataframe(growth_summary.round(2))

"""## **National economic scorecard and dashboard**

The scorecard puts the latest GDP level, annualized growth, and YoY growth above the charts. Recession shading marks quarters flagged by USRECQ. Industrial production covers a narrower part of the economy than GDP. The sentiment chart reports survey index points.
"""

latest = analysis.iloc[-1]

st.header("National Economic Scorecard")

st.caption(f"Latest quarter: {analysis.index[-1]}")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Real GDP",
    f"${latest['real_gdp'] / 1000:.2f}T"
)

col2.metric(
    "Annualized QoQ Growth",
    f"{latest['real_annualized_pct']:+.2f}%"
)

col3.metric(
    "YoY Growth",
    f"{latest['real_yoy_pct']:+.2f}%"
)

col4.metric(
    "Quarterly Growth",
    f"{latest['real_qoq_pct']:+.2f}%"
)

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
st.header("GDP and Business Cycle Visualizations")

st.pyplot(fig)
plt.close(fig)

