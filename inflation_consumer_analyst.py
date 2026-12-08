# -*- coding: utf-8 -*-
"""Inflation & Consumer Analyst"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from fredapi import Fred
from scipy import stats
import statsmodels.api as sm

st.title("Inflation & Consumer Analysis")
st.caption("ECO 3630 | The U.S. Economy")

#Connection with FRED
fred = Fred(api_key=st.secrets["FRED_API_KEY"])

cpi = fred.get_series('CPIAUCSL')
core_cpi = fred.get_series('CPILFESL')
pce = fred.get_series('PCEPI')
retail = fred.get_series('RSAFS')

#Indicators and FRED Codes
#CPI (CPIAUCSL)
#Core CPI (CPILFESL)
#PCE Price Index (PCEPI)
#Retail (RSAFS)

df = pd.DataFrame({
    'CPI': cpi,
    'CoreCPI': core_cpi,
    'PCE': pce,
    'RetailSales': retail
})

df = df.dropna()
st.dataframe(df.head())

df['CPI_YOY'] = df['CPI'].pct_change(12) * 100

df['CoreCPI_YOY'] = (
    df['CoreCPI'].pct_change(12) * 100
)

df['PCE_YOY'] = (
    df['PCE'].pct_change(12) * 100
)

df['Retail_YOY'] = (
    df['RetailSales'].pct_change(12) * 100
)

df = df.dropna()


# Inflation & Consumer Summary

st.header("Inflation & Consumer Summary")

# Latest reporting period
latest_date = df.index[-1]

st.caption(
    f"Latest common observation: {latest_date:%B %Y} | "
    f"Q{latest_date.quarter} {latest_date.year} | "
    "Source: FRED"
)

# Latest and previous observations
current = df.iloc[-1]
previous = df.iloc[-2]

# Calculate changes
change = current - previous

# Create KPI cards
col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Headline CPI",
    f"{current['CPI_YOY']:.2f}%",
    f"{change['CPI_YOY']:+.2f} pp",
    delta_color="inverse"
)

col2.metric(
    "Core CPI",
    f"{current['CoreCPI_YOY']:.2f}%",
    f"{change['CoreCPI_YOY']:+.2f} pp",
    delta_color="inverse"
)

col3.metric(
    "PCE Inflation",
    f"{current['PCE_YOY']:.2f}%",
    f"{change['PCE_YOY']:+.2f} pp",
    delta_color="inverse"
)

col4.metric(
    "Retail Sales Growth",
    f"{current['Retail_YOY']:.2f}%",
    f"{change['Retail_YOY']:+.2f} pp"
)

st.caption(
    "All indicators represent year-over-year growth. "
    "Changes are measured in percentage points (pp) "
    "relative to the previous available observation."
)

st.divider()

st.header("Latest Inflation and Consumer Data")

st.dataframe(df[['CPI_YOY',
                 'CoreCPI_YOY',
                 'PCE_YOY',
                 'Retail_YOY']].tail().round(2))

#Inflation and FED Target

plt.figure(figsize=(12,6))

plt.plot(df.index,
         df['CPI_YOY'],
         label="CPI Inflation")

plt.axhline(y=2,
            color='red',
            linestyle='--',
            label='Fed Target')

plt.title("US Inflation Rate")
plt.ylabel("Percent")
plt.legend()

st.pyplot(plt.gcf())
plt.close()

#CPI vs Core CPI

plt.figure(figsize=(12,6))

plt.plot(df.index,
         df['CPI_YOY'],
         label='Headline CPI')

plt.plot(df.index,
         df['CoreCPI_YOY'],
         label='Core CPI')

plt.title("Headline vs Core Inflation")

plt.ylabel("%")

plt.legend()

st.pyplot(plt.gcf())
plt.close()

#Growth in Retail Sales

plt.figure(figsize=(12,6))

plt.plot(df.index,
         df['Retail_YOY'])

plt.title("Retail Sales Growth")

plt.ylabel("%")

st.pyplot(plt.gcf())
plt.close()

#Monthly Inflation

heat = df[['CPI_YOY']].copy()

heat['Year'] = heat.index.year
heat['Month'] = heat.index.month

pivot = heat.pivot_table(
    values='CPI_YOY',
    index='Year',
    columns='Month'
)

plt.figure(figsize=(12,6))

sns.heatmap(
    pivot,
    cmap='coolwarm',
    annot=False
)

plt.title("Monthly Inflation Heatmap")

st.pyplot(plt.gcf())
plt.close()

#Stastistics

st.header("Descriptive Statistics")

stats_table = df[
    ['CPI_YOY',
     'CoreCPI_YOY',
     'PCE_YOY',
     'Retail_YOY']
].describe()

st.dataframe(stats_table.round(2))

st.subheader("Median Growth Rates")

median_table = df[
    ['CPI_YOY',
     'CoreCPI_YOY',
     'PCE_YOY',
     'Retail_YOY']
].median()

st.dataframe(median_table.round(2))

#Correlation Analysis

st.header("Correlation Analysis")

corr = df[
    ['CPI_YOY',
     'Retail_YOY']
].corr()

st.dataframe(corr.round(3))

fig, ax = plt.subplots(figsize=(8, 5))

sns.heatmap(
    corr,
    annot=True,
    cmap="Blues",
    ax=ax
)

ax.set_title("Correlation Matrix")

st.pyplot(fig)
plt.close(fig)

#Regression Analysis

st.header("Regression Analysis")

X = df[
    ['CPI_YOY',
     'CoreCPI_YOY']
]

X = sm.add_constant(X)

y = df['Retail_YOY']

model = sm.OLS(y, X).fit()

st.text(str(model.summary()))

col1, col2, col3 = st.columns(3)

col1.metric(
    "R-Squared",
    f"{model.rsquared:.4f}"
)

col2.metric(
    "Adjusted R-Squared",
    f"{model.rsquared_adj:.4f}"
)

col3.metric(
    "F-Statistic",
    f"{model.fvalue:.2f}"
)

st.header("Latest Economic Indicators")

latest = pd.DataFrame({
    'Current Value': [
        df['CPI_YOY'].iloc[-1],
        df['CoreCPI_YOY'].iloc[-1],
        df['PCE_YOY'].iloc[-1],
        df['Retail_YOY'].iloc[-1]
    ]
},
    index=[
        'CPI',
        'Core CPI',
        'PCE',
        'Retail Growth'
    ]
)

st.dataframe(latest.round(2))
