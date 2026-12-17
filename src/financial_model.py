"""Basic financial calculations for one house-flipping transaction.

A transaction (a "deal") is a simple dictionary of input values in euros.
The functions below never change the inputs, they only compute results.
"""

import json

# Inputs that every deal must contain
REQUIRED_INPUTS = [
    "acquisition_price",
    "acquisition_costs",
    "renovation_cost",
    "additional_expenses",
    "resale_price",
    "selling_costs",
    "surface_m2",
    "duration_months",
]

# Inputs that cannot be zero (the others can, e.g. no selling costs)
STRICTLY_POSITIVE = ["acquisition_price", "resale_price", "surface_m2", "duration_months"]


def load_property(path):
    """Read the JSON file and return its content as a dictionary."""
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def build_deal(data):
    """Extract the inputs of the model from the property data.

    The renovation cost is the sum of the renovation categories, so the
    total is never typed twice in the JSON file.
    """
    deal = {name: data[name] for name in REQUIRED_INPUTS if name != "renovation_cost"}
    deal["renovation_cost"] = sum(data["renovation"].values())
    validate_deal(deal)
    return deal


def validate_deal(deal):
    """Raise a ValueError if an input is missing or makes no sense."""
    for name in REQUIRED_INPUTS:
        if name not in deal:
            raise ValueError(f"Missing input: {name}")
        value = deal[name]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{name} must be a number, got {value!r}")
        if not value >= 0:  # written this way to also reject NaN
            raise ValueError(f"{name} cannot be negative, got {value}")
        if name in STRICTLY_POSITIVE and value == 0:
            raise ValueError(f"{name} must be greater than zero")


def total_acquisition_cost(deal):
    """What it costs to become the owner: price + notary fees and duties."""
    return deal["acquisition_price"] + deal["acquisition_costs"]


def total_investment(deal):
    """All the money put into the project before the resale."""
    return (
        total_acquisition_cost(deal)
        + deal["renovation_cost"]
        + deal["additional_expenses"]
    )


def resale_proceeds(deal):
    """Money received from the resale, after the costs paid by the seller."""
    return deal["resale_price"] - deal["selling_costs"]


def gross_profit(deal):
    """Margin on the house itself, before additional expenses."""
    return resale_proceeds(deal) - total_acquisition_cost(deal) - deal["renovation_cost"]


def net_profit_before_tax(deal):
    """What is left once every project cost is paid, before taxes."""
    return resale_proceeds(deal) - total_investment(deal)


def roi(deal):
    """Return on investment in %: profit earned per 100 euros invested."""
    return net_profit_before_tax(deal) / total_investment(deal) * 100


def break_even_price(deal):
    """Resale price for which the profit is exactly zero."""
    return total_investment(deal) + deal["selling_costs"]


def resale_price_for_roi(deal, target_roi_pct):
    """Resale price needed to reach a given ROI (in %)."""
    return total_investment(deal) * (1 + target_roi_pct / 100) + deal["selling_costs"]


def profit_per_m2(deal):
    """Net profit before tax divided by the living area."""
    return net_profit_before_tax(deal) / deal["surface_m2"]


def analyse_deal(deal):
    """Validate the inputs and return all the indicators in one dictionary."""
    validate_deal(deal)
    return {
        "Total acquisition cost": total_acquisition_cost(deal),
        "Total investment": total_investment(deal),
        "Resale proceeds": resale_proceeds(deal),
        "Gross profit": gross_profit(deal),
        "Net profit before tax": net_profit_before_tax(deal),
        "ROI (%)": roi(deal),
        "Break-even price": break_even_price(deal),
        "Profit per m2": profit_per_m2(deal),
    }
