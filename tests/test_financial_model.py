"""Basic unit tests. The expected values were calculated by hand."""

import pytest

from src.decision import evaluate_deal
from src.financial_model import (
    break_even_price,
    net_profit_before_tax,
    resale_price_for_roi,
    roi,
    total_investment,
    validate_deal,
)
from src.scenarios import apply_scenario, change_input, most_sensitive_input

CRITERIA = {"min_roi_pct": 15, "min_profit": 20000, "max_renovation_budget": 40000}


@pytest.fixture
def deal():
    """The base case of the project."""
    return {
        "acquisition_price": 220000,
        "acquisition_costs": 17600,
        "renovation_cost": 35000,
        "additional_expenses": 7400,
        "resale_price": 320000,
        "selling_costs": 0,
        "surface_m2": 100,
        "duration_months": 8,
    }


def test_total_project_cost(deal):
    # 220,000 + 17,600 + 35,000 + 7,400
    assert total_investment(deal) == 280000


def test_profit(deal):
    # 320,000 - 280,000
    assert net_profit_before_tax(deal) == 40000


def test_roi(deal):
    # 40,000 / 280,000
    assert roi(deal) == pytest.approx(14.2857, abs=0.0001)


def test_break_even_price_gives_zero_profit(deal):
    deal["selling_costs"] = 5000
    assert break_even_price(deal) == 285000
    deal["resale_price"] = break_even_price(deal)
    assert net_profit_before_tax(deal) == 0


def test_selling_costs_are_counted_only_once(deal):
    deal["selling_costs"] = 5000
    assert total_investment(deal) == 280000  # not part of the investment
    assert net_profit_before_tax(deal) == 35000  # deducted from the resale


def test_decision_no_go_when_roi_is_too_low(deal):
    decision, reasons = evaluate_deal(deal, CRITERIA)
    assert decision == "NO GO"
    assert reasons[0].startswith("FAIL")  # ROI 14.29% < 15%
    assert reasons[1].startswith("PASS")
    assert reasons[2].startswith("PASS")


def test_decision_go_at_exactly_the_minimum_roi(deal):
    deal["resale_price"] = resale_price_for_roi(deal, 15)
    assert deal["resale_price"] == pytest.approx(322000)
    assert evaluate_deal(deal, CRITERIA)[0] == "GO"


def test_decision_no_go_when_contingency_exceeds_the_budget(deal):
    deal["resale_price"] = 340000
    assert evaluate_deal(deal, CRITERIA, contingency=3500)[0] == "GO"
    assert evaluate_deal(deal, CRITERIA, contingency=6000)[0] == "NO GO"


def test_pessimistic_scenario(deal):
    scenario = {"resale_change": -0.10, "renovation_change": 0.20, "extra_months": 4}
    new_deal = apply_scenario(deal, scenario, monthly_holding_cost=600)
    # 288,000 - (220,000 + 17,600 + 42,000 + 9,800)
    assert net_profit_before_tax(new_deal) == pytest.approx(-1400)
    assert deal["resale_price"] == 320000  # the original deal is not modified


def test_sensitivity(deal):
    assert net_profit_before_tax(change_input(deal, "resale_price", -0.05)) == 24000
    assert most_sensitive_input(deal)[1] == "Resale price"


@pytest.mark.parametrize(
    "name, value",
    [("acquisition_price", 0), ("renovation_cost", -1), ("resale_price", "320000"),
     ("surface_m2", float("nan"))],
)
def test_invalid_inputs_are_rejected(deal, name, value):
    deal[name] = value
    with pytest.raises(ValueError):
        validate_deal(deal)
