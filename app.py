
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="U.S. Economic Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("U.S. Economic Dashboard")
st.markdown("Macroeconomic and Financial Markets Analysis")

# Sidebar navigation
page = st.sidebar.radio(
    "Navigation",
    ["Overview", "GDP", "Inflation",
     "Labor Market", "Financial Markets"]
)

if page == "Overview":
    st.header("Economic Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("GDP Growth", "2.8%")
    col2.metric("Inflation", "2.7%")
    col3.metric("Unemployment", "4.2%")
    col4.metric("Interest Rate", "4.25%")

    st.caption("Illustrative data for demonstration")

    data = pd.DataFrame({
        "Year": [2020, 2021, 2022, 2023, 2024],
        "GDP Growth": [-2.2, 5.8, 1.9, 2.5, 2.8]
    })

    fig = px.line(
        data,
        x="Year",
        y="GDP Growth",
        title="GDP Growth Trend",
        markers=True
    )

    st.plotly_chart(fig, use_container_width=True)

else:
    st.header(page)
    st.info("Economic analysis will be added here.")
