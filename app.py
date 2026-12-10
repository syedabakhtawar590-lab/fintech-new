import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Basic Robo-Advisor",
    page_icon="📈",
    layout="wide",
)

PORTFOLIO_MODELS = {
    "Conservative": {
        "Equities": 0.25,
        "Bonds": 0.55,
        "Cash / Money Market": 0.20,
        "expected_return": 0.052,
        "volatility": 0.065,
        "description": "Prioritizes capital preservation and steady income with lower swings.",
    },
    "Moderate": {
        "Equities": 0.60,
        "Bonds": 0.30,
        "Cash / Money Market": 0.10,
        "expected_return": 0.072,
        "volatility": 0.115,
        "description": "Balances long-term growth with fixed-income stability.",
    },
    "Growth": {
        "Equities": 0.80,
        "Bonds": 0.15,
        "Cash / Money Market": 0.05,
        "expected_return": 0.084,
        "volatility": 0.150,
        "description": "Focuses on long-term wealth building and accepts larger market pullbacks.",
    },
    "Aggressive": {
        "Equities": 0.92,
        "Bonds": 0.05,
        "Cash / Money Market": 0.03,
        "expected_return": 0.092,
        "volatility": 0.180,
        "description": "Maximizes equity exposure for long horizons; best suited for high risk tolerance.",
    },
}


def recommend_risk_profile(age: int, horizon_years: int, comfort_level: str) -> str:
    score = 0

    if horizon_years >= 15:
        score += 3
    elif horizon_years >= 7:
        score += 2
    else:
        score += 1

    if age <= 30:
        score += 2
    elif age <= 45:
        score += 1

    comfort_map = {"Low": 1, "Medium": 2, "High": 3}
    score += comfort_map[comfort_level]

    if score <= 3:
        return "Conservative"
    if score <= 5:
        return "Moderate"
    if score <= 7:
        return "Growth"
    return "Aggressive"


def project_portfolio(
    initial_amount: float,
    monthly_contribution: float,
    years: int,
    annual_return: float,
    annual_volatility: float,
) -> pd.DataFrame:
    months = years * 12
    monthly_rate = annual_return / 12.0
    monthly_vol = annual_volatility / np.sqrt(12.0)

    balance = float(initial_amount)
    contributions = float(initial_amount)

    rows = [
        {
            "Year": 0,
            "Projected Value": round(balance, 2),
            "Total Contributed": round(contributions, 2),
            "Estimated Gain": round(balance - contributions, 2),
        }
    ]

    for m in range(1, months + 1):
        balance = balance * (1.0 + monthly_rate) + monthly_contribution
        contributions += monthly_contribution

        if m % 12 == 0:
            year_num = m // 12
            low_band = balance * max(0.5, 1.0 - 0.5 * monthly_vol * np.sqrt(m))
            high_band = balance * (1.0 + 0.5 * monthly_vol * np.sqrt(m))
            rows.append(
                {
                    "Year": year_num,
                    "Projected Value": round(balance, 2),
                    "Total Contributed": round(contributions, 2),
                    "Estimated Gain": round(balance - contributions, 2),
                    "Conservative Band": round(low_band, 2),
                    "Optimistic Band": round(high_band, 2),
                }
            )

    return pd.DataFrame(rows)


st.title("📈 Basic Investment Robo-Advisor")
st.caption("Educational portfolio allocation and compound growth simulator built with Streamlit.")

with st.sidebar:
    st.header("Investor Profile")
    age = st.slider("Current Age", min_value=18, max_value=80, value=30)
    horizon_years = st.slider("Investment Horizon (Years)", min_value=1, max_value=45, value=15)
    comfort_level = st.select_slider(
        "Comfort with Market Drops",
        options=["Low", "Medium", "High"],
        value="Medium",
    )

    st.divider()
    st.header("Contribution Plan")
    initial_amount = st.number_input(
        "Initial Investment ($)",
        min_value=0.0,
        max_value=10_000_000.0,
        value=5000.0,
        step=500.0,
    )
    monthly_contribution = st.number_input(
        "Monthly Contribution ($)",
        min_value=0.0,
        max_value=500_000.0,
        value=500.0,
        step=50.0,
    )

    suggested_profile = recommend_risk_profile(age, horizon_years, comfort_level)
    override_profile = st.checkbox("Choose risk profile manually", value=False)
    if override_profile:
        selected_profile = st.selectbox(
            "Risk Profile",
            options=list(PORTFOLIO_MODELS.keys()),
            index=list(PORTFOLIO_MODELS.keys()).index(suggested_profile),
        )
    else:
        selected_profile = suggested_profile
        st.info(f"Recommended profile: **{selected_profile}**")

model = PORTFOLIO_MODELS[selected_profile]
projection_df = project_portfolio(
    initial_amount=initial_amount,
    monthly_contribution=monthly_contribution,
    years=horizon_years,
    annual_return=model["expected_return"],
    annual_volatility=model["volatility"],
)

final_row = projection_df.iloc[-1]

col1, col2, col3, col4 = st.columns(4)
col1.metric("Selected Strategy", selected_profile)
col2.metric("Expected Annual Return", f"{model['expected_return'] * 100:.1f}%")
col3.metric(f"Projected Value ({horizon_years}y)", f"${final_row['Projected Value']:,.2f}")
col4.metric("Estimated Investment Gain", f"${final_row['Estimated Gain']:,.2f}")

st.write(model["description"])

left_col, right_col = st.columns([1, 1.4])

with left_col:
    st.subheader("Target Asset Allocation")
    alloc_df = pd.DataFrame(
        {
            "Asset Class": ["Equities", "Bonds", "Cash / Money Market"],
            "Allocation (%)": [
                model["Equities"] * 100,
                model["Bonds"] * 100,
                model["Cash / Money Market"] * 100,
            ],
            "Initial Dollar Amount ($)": [
                round(initial_amount * model["Equities"], 2),
                round(initial_amount * model["Bonds"], 2),
                round(initial_amount * model["Cash / Money Market"], 2),
            ],
        }
    )
    pie_fig = px.pie(
        alloc_df,
        names="Asset Class",
        values="Allocation (%)",
        hole=0.4,
    )
    st.plotly_chart(pie_fig, use_container_width=True)
    st.dataframe(alloc_df, use_container_width=True, hide_index=True)

with right_col:
    st.subheader("Growth Projection Over Time")
    line_fig = px.line(
        projection_df,
        x="Year",
        y=["Projected Value", "Total Contributed"],
        markers=True,
        labels={"value": "Amount ($)", "variable": "Series"},
    )
    st.plotly_chart(line_fig, use_container_width=True)

with st.expander("View Year-by-Year Projection Table"):
    st.dataframe(projection_df, use_container_width=True, hide_index=True)

st.caption("Disclaimer: Projections use constant return assumptions and illustrative volatility bands; actual market returns vary.")
