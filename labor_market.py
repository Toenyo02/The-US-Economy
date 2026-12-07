# -*- coding: utf-8 -*-
"""Labor Market

Original file is located at
    https://colab.research.google.com/drive/1KqK3uK0qC0eiyfIE3dzQjGh5Mh2fvEK6
"""

# Imports
from fredapi import Fred
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import streamlit as st

# Optional: make charts look better
plt.style.use('seaborn-v0_8')

# FRED API Key
API_KEY = "fefdfc456643f7457bfef003ba1b162b"

fred = Fred(api_key=API_KEY)

print("Connected to FRED")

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

  print(f"Downloading {name} ({code})")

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
print ("\nDataFrame Shape:")
print (df.shape)

print ("\nColumns:")
print (df.columns.tolist())

print ("\nLatest Data:")
display(df.tail())

print ("\nMissing Values:")
display(df.isnull() .sum())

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

print("LABOR MARKET SUMMARY")
print("=" * 40)

# Create Interpretation column

def interpret (row):

  indicator = row.name
  change = row["Change"]

  if indicator in ["Unemployment_Rate",
                   "Initial_Claims",
                   "Continuing_Claims"]:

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

print("\nLABOR MARKET ASSESSMENT")
print("=" * 40)

display(summary)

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

plt.tight_layout()
st.pyplot(plt.gcf())
plt.close()
