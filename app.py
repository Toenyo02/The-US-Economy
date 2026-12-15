
import streamlit as st

st.set_page_config(
    page_title="The U.S. Economy",
    layout="wide"
)

def overview():
    st.title("The U.S. Economy")
    st.caption("ECO 3630 | Fall 2026 | Final Group Project | Presented by Toe Htin Lin Nyo, Vincent Hadwin Tanujaya, Jungbeen (Estelle) Lee, Natalia Singh")

    st.write(
        "This interactive dashboard examines the performance "
        "of the United States economy through four major areas." 
        "We developed this dashboard with the help of Copilot "
        "as this is our first time using Github and Streamlit. "
    )

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("GDP & Economic Growth")
        st.write("Real GDP, economic growth and business cycles.")
        st.page_link("gdp_eda.py", label="Explore GDP Analysis")

        st.subheader("Labor Market")
        st.write("Employment, unemployment and labor market health.")
        st.page_link("labor_market.py", label="Explore Labor Market")

    with col2:
        st.subheader("Inflation & Consumer Analysis")
        st.write("Inflation, consumer spending and regression analysis.")
        st.page_link(
            "inflation_consumer_analyst.py",
            label="Explore Inflation Analysis"
        )

        st.subheader("Financial Markets")
        st.write("Interest rates, Treasury yields and stock markets.")
        st.page_link(
            "financial_markets_analyst.py",
            label="Explore Financial Markets"
        )

    st.divider()
    st.caption("Data Source: Federal Reserve Economic Data (FRED)")

pages = [
    st.Page(
        overview,
        title="Economic Overview",
        default=True
    ),
    st.Page(
        "gdp_eda.py",
        title="GDP & Economic Growth",
    ),
    st.Page(
        "inflation_consumer_analyst.py",
        title="Inflation & Consumer Analysis",
    ),
    st.Page(
        "labor_market.py",
        title="Labor Market",
    ),
    st.Page(
        "financial_markets_analyst.py",
        title="Financial Markets",
    )
]

navigation = st.navigation(pages)
navigation.run()
