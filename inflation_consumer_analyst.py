# -*- coding: utf-8 -*-
"""Inflation & Consumer Analyst

Original file is located at
    https://colab.research.google.com/drive/1fynQVWeQYanXXamYtTpSPwWtpAqLfX6d

## Inflation & Consumer Analyst
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st

from fredapi import Fred
from scipy import stats
import statsmodels.api as sm

#Connection with FRED
fred = Fred(api_key='f3137583c8f1c0ca5ca6fca343b043da')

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
df.head()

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

print(df[['CPI_YOY',
          'CoreCPI_YOY',
          'PCE_YOY',
          'Retail_YOY']].tail())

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

stats_table = df[
    ['CPI_YOY',
     'CoreCPI_YOY',
     'PCE_YOY',
     'Retail_YOY']
].describe()

print(stats_table)

df[
 ['CPI_YOY',
  'CoreCPI_YOY',
  'PCE_YOY',
  'Retail_YOY']
].median()

#Correlation Analysis

corr = df[
 ['CPI_YOY',
  'Retail_YOY']
].corr()

print(corr)

sns.heatmap(
    corr,
    annot=True,
    cmap="Blues"
)

plt.title("Correlation Matrix")

st.pyplot(plt.gcf())
plt.close()

#Regression Analysis

X = df[
    ['CPI_YOY',
     'CoreCPI_YOY']
]

X = sm.add_constant(X)

y = df['Retail_YOY']

model = sm.OLS(y, X).fit()

print(model.summary())

latest = pd.DataFrame({
    'Current Value':[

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
])

latest
