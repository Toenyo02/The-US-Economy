
import streamlit as st

st.set_page_config(
    page_title="The U.S. Economy",
    page_icon="📊",
    layout="wide"
)

def overview():
    st.title("The U.S. Economy")
    st.subheader("Macroeconomic and Financial Analysis")
    st.caption("ECO 3630 | Fall 2026 | Final Group Project")

    st.markdown("""
    This project analyzes the U.S. economy through
    four major areas:

    - GDP and Economic Growth
    - Inflation and Consumer Behavior
    - Labor Market
    - Financial Markets

    Select a section from the sidebar to explore
    our economic research and visualizations.
    """)

    col1, col2 = st.columns(2)

    with col1:
        st.info("GDP & Economic Growth")
        st.info("Inflation & Consumer Analysis")

    with col2:
        st.info("Labor Market")
        st.info("Financial Markets")


pages = [
    st.Page(
        overview,
        title="Economic Overview",
        icon="🏠",
        default=True
    ),
    st.Page(
        "gdp_eda.py",
        title="GDP & Economic Growth",
        icon="📈"
    ),
    st.Page(
        "inflation_consumer_analyst.py",
        title="Inflation & Consumer Analysis",
        icon="🛒"
    ),
    st.Page(
        "labor_market.py",
        title="Labor Market",
        icon="👥"
    ),
    st.Page(
        "financial_markets_analyst.py",
        title="Financial Markets",
        icon="💹"
    )
]

navigation = st.navigation(pages)
navigation.run()

