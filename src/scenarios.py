"""Scenario analysis (several inputs change together) and sensitivity
analysis (one input changes at a time)."""

import pandas as pd

from src.financial_model import analyse_deal, net_profit_before_tax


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


def change_input(deal, name, change):
    """Return a copy of the deal with one input changed (0.10 means +10%)."""
    new_deal = deal.copy()
    new_deal[name] = deal[name] * (1 + change)
    return new_deal


def sensitivity_table(deal):
    """Effect on the profit of a lower resale price or higher renovation costs."""
    tests = [
        ("Base case", "resale_price", 0.00),
        ("Resale price -5%", "resale_price", -0.05),
        ("Resale price -10%", "resale_price", -0.10),
        ("Renovation costs +10%", "renovation_cost", 0.10),
        ("Renovation costs +20%", "renovation_cost", 0.20),
    ]
    base_profit = net_profit_before_tax(deal)

    rows = {}
    for label, name, change in tests:
        results = analyse_deal(change_input(deal, name, change))
        profit = results["Net profit before tax"]
        rows[label] = {
            "Net profit before tax": profit,
            "Change in profit": profit - base_profit,
            "ROI (%)": results["ROI (%)"],
        }
    return pd.DataFrame.from_dict(rows, orient="index")


def most_sensitive_input(deal, change=0.10):
    """Compare the profit lost for the SAME unfavourable change of each input.

    Using the same percentage for both inputs makes the comparison fair.
    Returns the losses and the name of the input with the largest one.
    """
    base_profit = net_profit_before_tax(deal)
    losses = {
        "Resale price": base_profit
        - net_profit_before_tax(change_input(deal, "resale_price", -change)),
        "Renovation costs": base_profit
        - net_profit_before_tax(change_input(deal, "renovation_cost", change)),
    }
    return losses, max(losses, key=losses.get)
