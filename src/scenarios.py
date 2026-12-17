"""Scenario analysis: what happens if several inputs change together."""

import pandas as pd

from src.financial_model import analyse_deal


def apply_scenario(deal, scenario, monthly_holding_cost):
    """Return a copy of the deal with the changes of one scenario.

    A longer project costs more: each extra month adds one month of holding
    costs (property tax, insurance, utilities) to the additional expenses,
    and each month saved removes one.
    """
    new_deal = deal.copy()
    new_deal["resale_price"] = deal["resale_price"] * (1 + scenario["resale_change"])
    new_deal["renovation_cost"] = deal["renovation_cost"] * (1 + scenario["renovation_change"])

    # A project lasts at least one month and expenses cannot become negative
    new_deal["duration_months"] = max(1, deal["duration_months"] + scenario["extra_months"])
    month_difference = new_deal["duration_months"] - deal["duration_months"]
    new_deal["additional_expenses"] = max(
        0, deal["additional_expenses"] + month_difference * monthly_holding_cost
    )
    return new_deal


def compare_scenarios(deal, scenarios, monthly_holding_cost):
    """Return one row of results per scenario."""
    rows = {}
    for name, scenario in scenarios.items():
        new_deal = apply_scenario(deal, scenario, monthly_holding_cost)
        results = analyse_deal(new_deal)
        rows[name] = {
            "Resale price": new_deal["resale_price"],
            "Renovation": new_deal["renovation_cost"],
            "Duration (months)": new_deal["duration_months"],
            "Total investment": results["Total investment"],
            "Net profit before tax": results["Net profit before tax"],
            "ROI (%)": results["ROI (%)"],
        }
    return pd.DataFrame.from_dict(rows, orient="index")
