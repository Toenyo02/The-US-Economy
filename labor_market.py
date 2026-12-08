# -*- coding: utf-8 -*-
"""Labor Market"""

# Imports
import streamlit as st
from fredapi import Fred
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

st.title("U.S. Labor Market Analysis")
st.caption("ECO 3630 | The U.S. Economy")

# Optional: make charts look better
plt.style.use('seaborn-v0_8')

# FRED API Connection
API_KEY = st.secrets["FRED_API_KEY"]

fred = Fred(api_key=API_KEY)

st.success("Connected to FRED")

# Labor Market Series

series = {
    "Unemployment_Rate": "UNRATE",
    "Nonfarm_Payrolls": "PAYEMS",
    "Initial_Claims": "ICSA",
    "Continuing_Claims": "CCSA",
    "Job_Openings": "JTSJOL"
}

labor_data = {}

for name, code in series.items():

    st.caption(f"Downloading {name} ({code})")

    s = fred.get_series(
        code,
        observation_start="2015-01-01"
    )

    s.index = pd.to_datetime(s.index)

    if code in ["ICSA", "CCSA"]:
        s = s.resample("MS").mean()

    labor_data[name] = s
    
# Create DataFrame

df = pd.concat(labor_data, axis=1)

# Clean date index

df.index = pd.to_datetime(df.index)

# Sort Date
df = df.sort_index()

# Display summary
st.header("Labor Market Data Inspection")

st.subheader("DataFrame Shape")
st.write(df.shape)

st.subheader("Columns")
st.write(df.columns.tolist())

st.subheader("Latest Data")
st.dataframe(df.tail().round(2))

st.subheader("Missing Values")
st.dataframe(df.isnull().sum().rename("Missing Values"))

# Labor Market Dashboard Summary

# Most recent month
latest = df.apply(lambda col: col.dropna().iloc[-1])

# Previous month
previous = df.apply(lambda col: col.dropna().iloc[-2])

# Create comparison table
summary = pd.DataFrame({
    "Latest": latest,
    "Previous": previous,
    "Change": latest - previous
})

# Format numbers nicely
summary["Latest"] = summary["Latest"].round(2)
summary["Previous"] = summary["Previous"].round(2)
summary ["Change"] = summary ["Change"].round(2)


st.header("Labor Market Summary")

latest_date = df.dropna(how="all").index.max()

st.caption(
    f"Latest available data: {latest_date:%B %Y} | "
    f"Q{latest_date.quarter} {latest_date.year} | "
    "Source: FRED"
)

st.caption(
    "Reporting periods may vary by indicator."
)

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric(
    "Unemployment Rate",
    f"{latest['Unemployment_Rate']:.1f}%",
    f"{summary.loc['Unemployment_Rate', 'Change']:+.2f} pp",
    delta_color="inverse"
)

col2.metric(
    "Nonfarm Payrolls",
    f"{latest['Nonfarm_Payrolls']/1000:.2f}M",
    f"{summary.loc['Nonfarm_Payrolls', 'Change']:+,.0f}K"
)

col3.metric(
    "Initial Claims",
    f"{latest['Initial_Claims']:,.0f}",
    f"{summary.loc['Initial_Claims', 'Change']:+,.0f}",
    delta_color="inverse"
)

col4.metric(
    "Continuing Claims",
    f"{latest['Continuing_Claims']/1000000:.2f}M",
    f"{summary.loc['Continuing_Claims', 'Change']:+,.0f}",
    delta_color="inverse"
)

col5.metric(
    "Job Openings",
    f"{latest['Job_Openings']/1000:.2f}M",
    f"{summary.loc['Job_Openings', 'Change']:+,.0f}K"
)

st.caption("Changes are relative to each indicator's previous available observation.")

st.divider()

# Create Interpretation column

def interpret(row):

    indicator = row.name
    change = row["Change"]

    if indicator in [
        "Unemployment_Rate",
        "Initial_Claims",
        "Continuing_Claims"
    ]:

        if change < 0:
            return "Improving"
        elif change > 0:
            return "Weakening"
        else:
            return "No Change"

    else:

        if change > 0:
            return "Improving"
        elif change < 0:
            return "Weakening"
        else:
            return "No Change"

summary["Assessment"] = summary.apply(interpret, axis=1)

st.header("Labor Market Assessment")

st.dataframe(summary, use_container_width=True)

# Labor Market Dashboard

import matplotlib.pyplot as plt

# Create Labor Health Index if it doesn't already exist

z = (df - df.mean()) / df.std()

df["Labor_Health_Index"] = (
    z["Nonfarm_Payrolls"]
    + z["Job_Openings"]
    - z["Unemployment_Rate"]
    - z["Initial_Claims"]
)

st.header("Labor Health Index")

health_index = df["Labor_Health_Index"].dropna()

st.metric(
    "Latest Labor Health Index",
    f"{health_index.iloc[-1]:.2f}"
)

st.caption(
    f"Latest complete observation: "
    f"{health_index.index[-1]:%B %Y}"
)

st.subheader("Labor Health Index Statistics")

st.dataframe(
    health_index.describe().round(2)
)

# Create dashboard

fig, axes = plt.subplots(2, 3, figsize=(18,10))

# Unemployment Rate
df["Unemployment_Rate"].plot(
    ax=axes[0,0],
    color="red",
    linewidth=2
)
axes[0,0].set_title("Unemployment Rate")

# Payrolls
df["Nonfarm_Payrolls"].plot(
  ax=axes[0,1],
  color="blue",
  linewidth=2
)
axes[0,1].set_title("Nonfarm Payrolls")

# Job Openings
df["Job_Openings"].plot(
    ax=axes[0,2],
    color="green",
    linewidth=2
)
axes[0,2].set_title("Job Openings")

# Initial Claims
df["Initial_Claims"].plot(
    ax=axes[1,0],
    color="orange",
    linewidth=2
)
axes[1,0].set_title("Initial Claims")

# Continuing Claims
df["Continuing_Claims"].plot(
    ax=axes[1,1],
    color="purple",
    linewidth=2
)
axes[1,1].set_title("Continuing Claims")

# Labor Health Index
df["Labor_Health_Index"].plot(
    ax=axes[1,2],
    color="black",
    linewidth=3
)

axes[1,2].axhline(
    y=0,
    color="red",
    linestyle="--"
)

axes[1,2].set_title("Labor Health Index")

st.header("Labor Market Dashboard")

plt.tight_layout()

st.pyplot(fig)
plt.close(fig)
