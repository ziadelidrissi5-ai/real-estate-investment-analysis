"""Renovation budget: categories and contingency reserve."""

import pandas as pd


def renovation_table(categories):
    """Return a table with the cost and the share of each renovation category."""
    for name, cost in categories.items():
        if cost < 0:
            raise ValueError(f"Renovation cost cannot be negative: {name}")

    table = pd.DataFrame({"Cost (EUR)": pd.Series(categories, dtype=float)})
    total = table["Cost (EUR)"].sum()
    if total == 0:
        raise ValueError("The renovation budget cannot be zero")
    table["Share (%)"] = table["Cost (EUR)"] / total * 100
    return table


def contingency_budget(renovation_cost, contingency_rate):
    """Reserve for unexpected works, as a percentage of the planned works.

    The reserve is NOT part of the base profit: it is money kept available,
    not money we expect to spend. Its effect is shown separately.
    """
    if not 0 <= contingency_rate <= 1:
        raise ValueError("The contingency rate must be between 0 and 1")
    return renovation_cost * contingency_rate
