from decimal import Decimal, ROUND_HALF_UP

from exception.marketplace_exceptions import CommissionRuleError

TWO_PLACES = Decimal("0.01")


def commission_rate(lifetime_earnings):
    """BR4: the rate depends on the freelancer's lifetime earnings tier."""
    if lifetime_earnings < 0:
        raise CommissionRuleError("Lifetime earnings cannot be negative")
    if lifetime_earnings >= Decimal("200000"):
        return Decimal("10")
    if lifetime_earnings >= Decimal("50000"):
        return Decimal("15")
    return Decimal("20")


def commission_amount(amount, rate):
    return (amount * rate / 100).quantize(TWO_PLACES, ROUND_HALF_UP)


def percentage(part, whole):
    if whole == 0:
        return Decimal("0.00")
    return (Decimal(part) * 100 / Decimal(whole)).quantize(TWO_PLACES, ROUND_HALF_UP)


def skill_match_score(matched, required):
    return percentage(matched, required)