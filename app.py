},
        )

    st.caption(
        "These are broad asset-class examples, not specific funds, stocks, "
        "bonds, or products available for purchase."
    )

    st.divider()
    st.header("4. Hypothetical investment projection")

    st.write(
        f"The calculator uses a weighted illustrative annual return of "
        f"**{expected_annual_return * 100:.2f}%** based on the sample allocation. "
        "It assumes the same return every year, monthly compounding, and "
        "month-end contributions. Real investment returns fluctuate."
    )

    value_col, contribution_col, growth_col = st.columns(3)

    value_col.metric(
        "Estimated future value",
        format_pkr(final_value),
    )
    contribution_col.metric(
        "Total contributions",
        format_pkr(total_contributions),
    )
    growth_col.metric(
        "Illustrative growth",
        format_pkr(illustrative_growth),
    )

    line_chart = px.line(
        projection_df,
        x="Year",
        y="Estimated Portfolio Value (PKR)",
        markers=True,
        title="Illustrative portfolio value over time",
    )
    line_chart.update_layout(
        xaxis_title="Investment period (years)",
        yaxis_title="Estimated value (PKR)",
        hovermode="x unified",
    )
    st.plotly_chart(line_chart, use_container_width=True)

    with st.expander("View yearly projection data"):
        st.dataframe(
            projection_df.style.format({
                "Estimated Portfolio Value (PKR)": "PKR {:,.0f}",
                "Total Contributions (PKR)": "PKR {:,.0f}",
            }),
            use_container_width=True,
            hide_index=True,
        )

    csv_file = projection_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="⬇️ Download investment projection (CSV)",
        data=csv_file,
        file_name="investment_projection.csv",
        mime="text/csv",
        use_container_width=True,
    )

    st.divider()
    st.header("5. General investment considerations")

    st.markdown(
        """
        - Keep an emergency fund for unexpected expenses.
        - Consider paying off expensive debt before investing.
        - Diversification can reduce concentration risk, but it cannot remove
          all investment risk.
        - Consider the effect of inflation, taxes, fees, and currency changes.
        - Review your financial goals and investment allocation periodically.
        - Before making real investment decisions, consider speaking with a
          qualified, appropriately licensed financial professional.
        """
    )

else:
    st.info(
        "Complete the questionnaire above and click **Generate my illustrative "
        "portfolio** to view your results."
    )


# =========================================================
# 8. FOOTER
# =========================================================

st.divider()
st.caption(
    "Investment Robo-Advisor | Educational Streamlit Project | "
    "Illustrative calculations only — no guaranteed returns or trade execution."
)
