"""Simple GO / NO GO decision based on the investor's own criteria."""

from src.financial_model import net_profit_before_tax, roi


def evaluate_deal(deal, criteria, contingency=0):
    """Check each criterion and return the decision with its explanation.

    The decision is GO only if every criterion is met. The renovation limit
    applies to the planned works plus the contingency reserve, because the
    investor must be able to finance both.
    """
    # Rounding avoids rejecting a deal at exactly 15% because of float precision
    deal_roi = round(roi(deal), 6)
    profit = net_profit_before_tax(deal)
    renovation = deal["renovation_cost"] + contingency

    checks = [
        (
            deal_roi >= criteria["min_roi_pct"],
            f"ROI of {deal_roi:.2f}% (minimum {criteria['min_roi_pct']:.2f}%)",
        ),
        (
            profit >= criteria["min_profit"],
            f"Profit of EUR {profit:,.0f} (minimum EUR {criteria['min_profit']:,.0f})",
        ),
        (
            renovation <= criteria["max_renovation_budget"],
            f"Renovation with contingency of EUR {renovation:,.0f} "
            f"(maximum EUR {criteria['max_renovation_budget']:,.0f})",
        ),
    ]

    decision = "GO" if all(passed for passed, _ in checks) else "NO GO"
    reasons = [("PASS" if passed else "FAIL") + " - " + text for passed, text in checks]
    return decision, reasons
