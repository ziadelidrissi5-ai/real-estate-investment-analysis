"""End-to-End Real Estate Investment Analysis: A Residential Property Flipping Case Study.

Runs the complete analysis from the input file and saves the charts:
    python main.py
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # save the charts to files without opening a window
import matplotlib.pyplot as plt
import numpy as np

from src.decision import evaluate_deal
from src.financial_model import (
    analyse_deal,
    break_even_price,
    build_deal,
    load_property,
    net_profit_before_tax,
    resale_price_for_roi,
)
from src.renovation import contingency_budget, renovation_table
from src.scenarios import (
    change_input,
    compare_scenarios,
    most_sensitive_input,
    sensitivity_table,
)

PROJECT_FOLDER = Path(__file__).parent
PROPERTY_FILE = PROJECT_FOLDER / "data" / "property.json"
CHARTS_FOLDER = PROJECT_FOLDER / "outputs" / "charts"

# Chart colours
BLUE, ORANGE, RED = "#257de0", "#f47230", "#ec4647"
DARK_TEXT, GREY_TEXT, GRID = "#191919", "#666666", "#e4e4e4"


# ---------------------------------------------------------------- charts

def clean_axes(ax, grid_axis):
    """Common style: light grid, no box around the chart."""
    ax.spines[["top", "right", "left", "bottom"]].set_visible(False)
    ax.grid(axis=grid_axis, color=GRID, linewidth=1)
    ax.set_axisbelow(True)
    ax.tick_params(length=0, colors=GREY_TEXT)


def renovation_chart(table):
    """Horizontal bars: cost of each renovation category."""
    costs = table["Cost (EUR)"].sort_values()
    fig, ax = plt.subplots(figsize=(8, 4))
    bars = ax.barh(costs.index, costs.values, color=BLUE, height=0.5)
    ax.bar_label(bars, fmt="{:,.0f}", padding=4, color=DARK_TEXT)
    ax.set_title("Planned renovation costs by category (EUR)", loc="left", color=DARK_TEXT)
    clean_axes(ax, "x")
    ax.xaxis.set_major_formatter("{x:,.0f}")
    fig.tight_layout()
    return fig


def scenario_chart(table):
    """Bars: profit of each scenario, blue for a gain and red for a loss."""
    profits = table["Net profit before tax"]
    colors = [BLUE if profit >= 0 else RED for profit in profits]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    bars = ax.bar(profits.index, profits.values, color=colors, width=0.35)
    ax.bar_label(bars, fmt="{:,.0f}", padding=4, color=DARK_TEXT)
    ax.axhline(0, color=GREY_TEXT, linewidth=1)
    ax.margins(y=0.12)
    ax.set_title("Net profit before tax by scenario (EUR)", loc="left", color=DARK_TEXT)
    clean_axes(ax, "y")
    ax.yaxis.set_major_formatter("{x:,.0f}")
    fig.tight_layout()
    return fig


def sensitivity_chart(deal):
    """Lines: profit when each input gets worse by 0% to 20%."""
    changes = np.linspace(0, 0.20, 21)
    price_profits = [
        net_profit_before_tax(change_input(deal, "resale_price", -c)) for c in changes
    ]
    renovation_profits = [
        net_profit_before_tax(change_input(deal, "renovation_cost", c)) for c in changes
    ]

    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(changes * 100, renovation_profits, color=ORANGE, linewidth=2,
            label="Renovation costs increase")
    ax.plot(changes * 100, price_profits, color=BLUE, linewidth=2,
            label="Resale price decreases")
    ax.axhline(0, color=GREY_TEXT, linewidth=1.5, linestyle=(0, (6, 4)))
    ax.annotate("Break-even (profit = 0)", (0, 0), xytext=(0, -14),
                textcoords="offset points", color=GREY_TEXT)
    ax.set_xlabel("Unfavourable change of the input (%)", color=GREY_TEXT)
    ax.set_title("Net profit before tax when one input gets worse (EUR)",
                 loc="left", color=DARK_TEXT)
    clean_axes(ax, "y")
    ax.set_xticks(range(0, 21, 5))
    ax.yaxis.set_major_formatter("{x:,.0f}")
    ax.legend(frameon=False, loc="lower left", labelcolor=DARK_TEXT)
    fig.tight_layout()
    return fig


# ------------------------------------------------------- printed report

def print_title(text):
    print(f"\n{text}\n{'-' * len(text)}")


def print_table(table):
    print(table.to_string(float_format="{:,.2f}".format))


def main():
    try:
        data = load_property(PROPERTY_FILE)
        deal = build_deal(data)
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f"Cannot read the property data: {error}")

    print("END-TO-END REAL ESTATE INVESTMENT ANALYSIS")
    print(data["name"])

    print_title("1. Initial transaction (EUR)")
    for name, value in deal.items():
        print(f"{name.replace('_', ' ').capitalize():<26}{value:>12,.0f}")

    print_title("2. Financial results (EUR)")
    for name, value in analyse_deal(deal).items():
        print(f"{name:<26}{value:>12,.2f}")

    print_title("3. Renovation budget")
    renovation = renovation_table(data["renovation"])
    print_table(renovation)
    contingency = contingency_budget(deal["renovation_cost"], data["contingency_rate"])
    print(f"Planned works: EUR {deal['renovation_cost']:,.0f}")
    print(f"Contingency reserve ({data['contingency_rate']:.0%}): EUR {contingency:,.0f}")
    print(f"Total with contingency: EUR {deal['renovation_cost'] + contingency:,.0f}")
    worst_works = change_input(deal, "renovation_cost", data["contingency_rate"])
    worst_results = analyse_deal(worst_works)
    print(f"If the whole reserve is spent: profit EUR "
          f"{worst_results['Net profit before tax']:,.0f}, ROI {worst_results['ROI (%)']:.2f}%")

    print_title("4. Scenario analysis")
    scenarios = compare_scenarios(deal, data["scenarios"], data["monthly_holding_cost"])
    print_table(scenarios.T)
    riskiest = scenarios["Net profit before tax"].idxmin()
    print(f"Greatest financial risk: {riskiest} scenario")

    print_title("5. Sensitivity analysis")
    print_table(sensitivity_table(deal))
    losses, main_driver = most_sensitive_input(deal)
    for name, loss in losses.items():
        print(f"10% worse {name.lower()}: profit falls by EUR {loss:,.0f}")
    print(f"Variable with the greatest impact: {main_driver}")
    max_price_drop = (1 - break_even_price(deal) / deal["resale_price"]) * 100
    print(f"The resale price can fall by {max_price_drop:.1f}% before the project loses money")

    print_title("6. Investment decision")
    criteria = data["criteria"]
    decision, reasons = evaluate_deal(deal, criteria, contingency)
    print(f"Decision: {decision}")
    for reason in reasons:
        print(f"  {reason}")
    target_price = resale_price_for_roi(deal, criteria["min_roi_pct"])
    print(f"Resale price needed for a {criteria['min_roi_pct']}% ROI: EUR {target_price:,.0f}")

    CHARTS_FOLDER.mkdir(parents=True, exist_ok=True)
    charts = {
        "renovation_costs.png": renovation_chart(renovation),
        "scenario_comparison.png": scenario_chart(scenarios),
        "sensitivity_analysis.png": sensitivity_chart(deal),
    }
    for file_name, figure in charts.items():
        figure.savefig(CHARTS_FOLDER / file_name, dpi=150)
        plt.close(figure)
    print(f"\n{len(charts)} charts saved in outputs/charts/")


if __name__ == "__main__":
    main()
