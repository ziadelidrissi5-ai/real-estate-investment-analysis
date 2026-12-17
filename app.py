"""Optional interactive interface:
    streamlit run app.py
"""

import streamlit as st

from main import PROPERTY_FILE, scenario_chart
from src.decision import evaluate_deal
from src.financial_model import analyse_deal, build_deal, load_property
from src.renovation import contingency_budget
from src.scenarios import apply_scenario, compare_scenarios

data = load_property(PROPERTY_FILE)
deal = build_deal(data)
base_duration = deal["duration_months"]
holding_cost = data["monthly_holding_cost"]

st.title("Property flipping analysis")
st.caption("Academic case study with illustrative values, before taxes.")

# Inputs: the acquisition costs keep the same percentage of the price
fees_rate = deal["acquisition_costs"] / deal["acquisition_price"]
with st.sidebar:
    st.header("Inputs")
    deal["acquisition_price"] = st.number_input(
        "Acquisition price (EUR)", min_value=1000, value=deal["acquisition_price"], step=5000)
    deal["acquisition_costs"] = deal["acquisition_price"] * fees_rate
    st.caption(f"Acquisition costs ({fees_rate:.0%}): EUR {deal['acquisition_costs']:,.0f}")
    deal["renovation_cost"] = st.number_input(
        "Renovation costs (EUR)", min_value=0, value=deal["renovation_cost"], step=1000)
    deal["resale_price"] = st.number_input(
        "Resale price (EUR)", min_value=1000, value=deal["resale_price"], step=5000)
    deal["additional_expenses"] = st.number_input(
        f"Additional expenses for {base_duration} months (EUR)",
        min_value=0, value=deal["additional_expenses"], step=500)
    duration = st.slider("Project duration (months)", 1, 24, base_duration)

# A longer or shorter project changes the holding costs
duration_change = {"resale_change": 0, "renovation_change": 0,
                   "extra_months": duration - base_duration}
deal = apply_scenario(deal, duration_change, holding_cost)
st.sidebar.caption(f"Additional expenses for {duration} months: "
                   f"EUR {deal['additional_expenses']:,.0f}")

# Results
results = analyse_deal(deal)
contingency = contingency_budget(deal["renovation_cost"], data["contingency_rate"])
decision, reasons = evaluate_deal(deal, data["criteria"], contingency)

col1, col2, col3 = st.columns(3)
col1.metric("Total investment", f"€{results['Total investment']:,.0f}")
col2.metric("Profit before tax", f"€{results['Net profit before tax']:,.0f}")
col3.metric("ROI", f"{results['ROI (%)']:.2f}%")

if decision == "GO":
    st.success("Decision: GO")
else:
    st.error("Decision: NO GO")
for reason in reasons:
    st.write("- " + reason)

st.subheader("Scenario comparison")
scenarios = compare_scenarios(deal, data["scenarios"], holding_cost)
st.pyplot(scenario_chart(scenarios))
st.dataframe(scenarios.style.format("{:,.2f}"))
