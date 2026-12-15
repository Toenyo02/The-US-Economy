# -*- coding: utf-8 -*-
"""Financial Markets Analyst"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st
st.title("U.S. Financial Markets Analysis")
st.caption("Source: Federal Reserve Economic Data (FRED)")

from fredapi import Fred
from getpass import getpass
from datetime import datetime, timezone

sns.set_theme(style="whitegrid")

api_key = st.secrets["FRED_API_KEY"]
fred = Fred(api_key=api_key)

st.success("FRED connection configured.")

# Date range: approximately the last two years
today = pd.Timestamp.now(tz="UTC").tz_localize(None).normalize()
start = today - pd.DateOffset(years=2)

# Daily financial-market series
daily_ids = {
    "DFF": "Fed Funds Rate",
    "DGS2": "2-Year Treasury",
    "DGS10": "10-Year Treasury",
    "T10Y2Y": "10Y-2Y Spread",
    "SP500": "S&P 500",
    "VIXCLS": "VIX"
}

# Monthly series requested in the project
monthly_ids = {
    "FEDFUNDS": "Monthly Fed Funds",
    "GS10": "Monthly 10-Year Treasury"
}

def download_fred(series_dict):
    data = {}

    for series_id, name in series_dict.items():
        s = fred.get_series(
            series_id,
            observation_start=start.strftime("%Y-%m-%d")
        )

        data[name] = pd.to_numeric(s, errors="coerce")
        st.caption(f"Downloaded {series_id}")

    return pd.DataFrame(data).sort_index()

daily = download_fred(daily_ids)
monthly = download_fred(monthly_ids)

# Calculate the spread from yields observed on the same date
daily["10Y-2Y Spread"] = (
    daily["10-Year Treasury"]
    - daily["2-Year Treasury"]
)

st.write("Daily data shape:", daily.shape)
st.write("Monthly data shape:", monthly.shape)

st.dataframe(daily.tail())

st.write("Shape:", daily.shape)

st.subheader("Missing Values")
st.dataframe(daily.isna().sum())

st.subheader("Data Types")
st.dataframe(daily.dtypes.astype(str))

st.subheader("Latest Observations")
st.dataframe(daily.apply(lambda s: s.last_valid_index()))

def weekly_summary(df, percentage_columns):
    rows = []

    for col in df.columns:
        s = df[col].dropna().sort_index()

        if s.empty:
            continue

        # Most recent observation
        latest_date = s.index[-1]
        latest_value = s.iloc[-1]

        # Previous observation on or before 7 calendar days earlier
        cutoff = latest_date - pd.Timedelta(days=7)
        previous_data = s.loc[:cutoff]

        if previous_data.empty:
            previous_value = np.nan
            previous_date = pd.NaT
            change = np.nan
            change_type = ""
        else:
            previous_value = previous_data.iloc[-1]
            previous_date = previous_data.index[-1]

            if col in percentage_columns:
                # Interest rates and spreads: percentage-point change
                change = latest_value - previous_value
                change_type = "percentage points"
            else:
                # S&P 500 and VIX: percentage change
                change = 100 * (
                    latest_value / previous_value - 1
                )
                change_type = "%"

        rows.append({
            "Indicator": col,
            "Latest Date": latest_date.date(),
            "Latest Value": round(latest_value, 3),
            "Comparison Date": (
                previous_date.date()
                if pd.notna(previous_date) else None
            ),
            "Previous Value": round(previous_value, 3),
            "Weekly Change": round(change, 3),
            "Change Unit": change_type
        })

    return pd.DataFrame(rows).set_index("Indicator")


rate_columns = [
    "Fed Funds Rate",
    "2-Year Treasury",
    "10-Year Treasury",
    "10Y-2Y Spread"
]

summary = weekly_summary(daily, rate_columns)


# Financial Markets Summary

st.header("Financial Markets Summary")

# Latest reporting period
latest_date = pd.Timestamp(
    summary["Latest Date"].max()
)

st.caption(
    f"Latest available data: {latest_date:%B %d, %Y} | "
    f"Q{latest_date.quarter} {latest_date.year} | "
    "Source: FRED"
)

# First row of KPI cards
col1, col2, col3 = st.columns(3)

col1.metric(
    "Fed Funds Rate",
    f"{summary.loc['Fed Funds Rate', 'Latest Value']:.2f}%",
    f"{summary.loc['Fed Funds Rate', 'Weekly Change'] * 100:+.1f} bps",
    delta_color="off"
)

col2.metric(
    "2-Year Treasury",
    f"{summary.loc['2-Year Treasury', 'Latest Value']:.2f}%",
    f"{summary.loc['2-Year Treasury', 'Weekly Change'] * 100:+.1f} bps",
    delta_color="off"
)

col3.metric(
    "10-Year Treasury",
    f"{summary.loc['10-Year Treasury', 'Latest Value']:.2f}%",
    f"{summary.loc['10-Year Treasury', 'Weekly Change'] * 100:+.1f} bps",
    delta_color="off"
)

# Second row of KPI cards
col4, col5, col6 = st.columns(3)

col4.metric(
    "10Y-2Y Yield Spread",
    f"{summary.loc['10Y-2Y Spread', 'Latest Value'] * 100:.0f} bps",
    f"{summary.loc['10Y-2Y Spread', 'Weekly Change'] * 100:+.1f} bps",
    delta_color="off"
)

col5.metric(
    "S&P 500",
    f"{summary.loc['S&P 500', 'Latest Value']:,.2f}",
    f"{summary.loc['S&P 500', 'Weekly Change']:+.2f}%"
)

col6.metric(
    "VIX",
    f"{summary.loc['VIX', 'Latest Value']:.2f}",
    f"{summary.loc['VIX', 'Weekly Change']:+.2f}%",
    delta_color="inverse"
)

st.caption(
    "Weekly changes are calculated using the latest "
    "available observation and the observation on or "
    "before seven calendar days earlier. "
    "Reporting dates may vary by indicator."
)

st.divider()

# Detailed weekly comparison
st.subheader("Weekly Financial Market Data")

st.dataframe(
    summary,
    use_container_width=True
)

st.divider()


metadata_rows = []

for series_id, name in daily_ids.items():

    info = fred.get_series_info(series_id)

    metadata_rows.append({
        "Indicator": name,
        "Series ID": series_id,
        "Frequency": info.get("frequency"),
        "FRED Last Updated": info.get("last_updated")
    })

metadata = pd.DataFrame(metadata_rows)

st.dataframe(metadata)

st.header("U.S. Financial Markets — Weekly Report")

# Treasury and interest rate movements
for name in [
    "Fed Funds Rate",
    "2-Year Treasury",
    "10-Year Treasury",
    "10Y-2Y Spread"
]:
    row = summary.loc[name]

    st.write(
        f"{name}: {row['Latest Value']:.2f}% "
        f"({row['Weekly Change'] * 100:+.1f} bps) "
        f"| As of {row['Latest Date']}"
    )

# Equity market performance
sp_change = summary.loc["S&P 500", "Weekly Change"]

st.write(f"S&P 500 weekly change: {sp_change:+.2f}%")

# Market volatility
vix_level = summary.loc["VIX", "Latest Value"]
vix_change = summary.loc["VIX", "Weekly Change"]

st.write(f"VIX level: {vix_level:.2f}")

st.write(f"VIX weekly change: {vix_change:+.2f}%")



treasury_ids = {
    "DGS1MO": "1M",
    "DGS3MO": "3M",
    "DGS6MO": "6M",
    "DGS1": "1Y",
    "DGS2": "2Y",
    "DGS5": "5Y",
    "DGS10": "10Y",
    "DGS20": "20Y",
    "DGS30": "30Y"
}

curve = download_fred(treasury_ids)

# Only compare dates with every maturity available
curve_complete = curve.dropna()

# Latest complete yield curve
latest_curve_date = curve_complete.index[-1]
latest_curve = curve_complete.iloc[-1]

# Yield curve approximately one week earlier
prior_curve_data = curve_complete.loc[
    :latest_curve_date - pd.Timedelta(days=7)
]

prior_curve = (
    prior_curve_data.iloc[-1]
    if not prior_curve_data.empty else None
)

fig, ax = plt.subplots(3, 2, figsize=(16, 14))

# --------------------------------------------------
# 1. TREASURY YIELD CURVE
# --------------------------------------------------

maturities = list(treasury_ids.values())

ax[0, 0].plot(
    maturities,
    latest_curve.values,
    marker="o",
    linewidth=2,
    label=f"Latest: {latest_curve_date:%Y-%m-%d}"
)

if prior_curve is not None:
    ax[0, 0].plot(
        maturities,
        prior_curve.values,
        marker="o",
        linestyle="--",
        label=f"Previous: {prior_curve.name:%Y-%m-%d}"
    )

ax[0, 0].set_title("U.S. Treasury Yield Curve")
ax[0, 0].set_ylabel("Yield (%)")
ax[0, 0].set_xlabel("Maturity")
ax[0, 0].legend()


# --------------------------------------------------
# 2. INTEREST RATE TRENDS
# --------------------------------------------------

rates = daily.loc[
    daily.index >= today - pd.Timedelta(days=365),
    [
        "Fed Funds Rate",
        "2-Year Treasury",
        "10-Year Treasury"
    ]
]

rates.plot(ax=ax[0, 1], linewidth=1.7)

ax[0, 1].set_title("Interest Rate Trends — Last 12 Months")
ax[0, 1].set_ylabel("Interest Rate (%)")
ax[0, 1].set_xlabel("")
ax[0, 1].legend()


# --------------------------------------------------
# 3. 10Y - 2Y TREASURY SPREAD
# --------------------------------------------------

spread = daily["10Y-2Y Spread"].dropna()

ax[1, 0].plot(
    spread.index,
    spread.values,
    color="steelblue"
)

ax[1, 0].axhline(
    0,
    color="red",
    linestyle="--",
    linewidth=1.5
)

ax[1, 0].fill_between(
    spread.index,
    spread.values,
    0,
    where=(spread.values < 0),
    color="red",
    alpha=0.2
)

ax[1, 0].set_title("10Y–2Y Yield Spread")
ax[1, 0].set_ylabel("Spread (percentage points)")
ax[1, 0].set_xlabel("")


# --------------------------------------------------
# 4. S&P 500 PERFORMANCE
# --------------------------------------------------

sp = daily["S&P 500"].dropna()

# Rebase to 100 at the first observation
sp_index = sp / sp.iloc[0] * 100

ax[1, 1].plot(
    sp_index.index,
    sp_index.values,
    color="darkgreen",
    linewidth=2
)

ax[1, 1].axhline(
    100,
    color="gray",
    linestyle="--"
)

ax[1, 1].set_title("S&P 500 — Indexed to 100")
ax[1, 1].set_ylabel("Index (Starting Value = 100)")
ax[1, 1].set_xlabel("")


# --------------------------------------------------
# 5. VIX — MARKET VOLATILITY
# --------------------------------------------------

vix = daily["VIX"].dropna()

ax[2, 0].plot(
    vix.index,
    vix.values,
    color="purple"
)

ax[2, 0].axhline(
    20,
    color="orange",
    linestyle="--",
    label="Reference: 20"
)

ax[2, 0].axhline(
    30,
    color="red",
    linestyle="--",
    label="Reference: 30"
)

ax[2, 0].set_title("VIX — Expected Market Volatility")
ax[2, 0].set_ylabel("VIX Index")
ax[2, 0].set_xlabel("")
ax[2, 0].legend()


# --------------------------------------------------
# 6. MONTHLY RATE CONTEXT
# --------------------------------------------------

monthly.plot(
    ax=ax[2, 1],
    linewidth=2
)

ax[2, 1].set_title("Monthly Fed Funds vs. 10-Year Treasury")
ax[2, 1].set_ylabel("Interest Rate (%)")
ax[2, 1].set_xlabel("")
ax[2, 1].legend()


# --------------------------------------------------
# FINAL FORMATTING
# --------------------------------------------------

fig.suptitle(
    f"U.S. Financial Markets Dashboard | {today:%B %d, %Y}",
    fontsize=19,
    fontweight="bold"
)

plt.tight_layout(rect=[0, 0, 1, 0.97])
st.pyplot(fig)

# Last 30 calendar days
recent = daily.loc[
    daily.index >= today - pd.Timedelta(days=30),
    ["S&P 500", "VIX"]
].dropna().copy()

# Index each series to 100
recent_indexed = recent.apply(
    lambda s: s / s.dropna().iloc[0] * 100
)

fig, ax = plt.subplots(figsize=(11, 5))

recent_indexed.plot(
    ax=ax,
    linewidth=2
)

ax.axhline(
    100,
    color="gray",
    linestyle="--"
)

ax.set_title("S&P 500 vs VIX — Last 30 Days")
ax.set_ylabel("Indexed Value (Start = 100)")
ax.set_xlabel("Date")

plt.tight_layout()
st.pyplot(fig)

latest = daily.ffill().iloc[-1]

spread_value = latest["10Y-2Y Spread"]
vix_value = latest["VIX"]

st.header("Financial Markets — Signal Summary")

# Yield curve
if spread_value < 0:
    st.warning("Yield Curve: Inverted")
    st.write("Interpretation: Historical recession warning signal.")
else:
    st.success("Yield Curve: Positive 10Y-2Y spread")
    st.write("Interpretation: No current inversion on this measure.")
    
# Volatility
if vix_value >= 30:
    st.warning("Volatility: Elevated")
elif vix_value >= 20:
    st.warning("Volatility: Moderately elevated")
else:
    st.info("Volatility: Below the 20 reference level")
    

# S&P 500 weekly performance
sp_week = summary.loc["S&P 500", "Weekly Change"]
st.metric(
    "S&P 500 Weekly Change",
    f"{sp_week:+.2f}%"
)

# Changes in interest rates
two_year_change = summary.loc[
    "2-Year Treasury", "Weekly Change"
]

ten_year_change = summary.loc[
    "10-Year Treasury", "Weekly Change"
]

spread_change = summary.loc[
    "10Y-2Y Spread", "Weekly Change"
]

st.header("Yield Curve Analysis")

if pd.isna(spread_change):
    st.write("Insufficient data for weekly comparison.")

elif spread_change > 0:
    st.write("The 10Y-2Y yield spread widened this week.")

elif spread_change < 0:
    st.write("The 10Y-2Y yield spread narrowed this week.")

else:
    st.write("The 10Y-2Y yield spread was unchanged.")

st.write(
    f"2-Year yield change: {two_year_change * 100:+.1f} bps"
)

st.write(
    f"10-Year yield change: {ten_year_change * 100:+.1f} bps"
)

# Historical information set
as_of_date = "2024-12-31"

historical_fed = fred.get_series_as_of_date(
    "FEDFUNDS",
    as_of_date
)

st.dataframe(historical_fed.tail())
