"""Strict fill accounting helpers. No exchange calls and no live order placement."""
from decimal import Decimal, InvalidOperation


class UnconfirmedFill(ValueError):
    """An order has not provided verifiable executed quantity and price."""


def _positive(value, name):
    try:
        result = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        raise UnconfirmedFill(f"Invalid {name}") from None
    if not result.is_finite() or result <= 0:
        raise UnconfirmedFill(f"Missing or invalid {name}")
    return result


def confirmed_fill(order):
    """Require actual executed quantity and average execution price.

    Never substitute requested amount, ticker price, or signal price.
    Caller must fetch/reconcile the order if execution details are missing.
    """
    if not isinstance(order, dict) or not order.get("id"):
        raise UnconfirmedFill("Missing exchange order identifier")
    quantity = _positive(order.get("filled"), "filled quantity")
    price = _positive(order.get("average"), "average execution price")
    amount = quantity * price
    return {"order_id": str(order["id"]), "quantity": quantity,
            "price": price, "gross_quote": amount}


def realized_pnl(buy_fill, sell_fill, buy_fee_quote, sell_fee_quote):
    """Net quote-currency PnL for fully closed, matched base quantities.

    Fees must already be converted to quote currency. Does not support
    partial inventory allocation or fee-in-base adjustments.
    """
    bought = _positive(buy_fill["quantity"], "buy quantity")
    sold = _positive(sell_fill["quantity"], "sell quantity")
    if bought != sold:
        raise ValueError("Unmatched quantities; reconcile partial fills first")
    try:
        bf, sf = Decimal(str(buy_fee_quote)), Decimal(str(sell_fee_quote))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError("Invalid fee") from None
    if not all(v.is_finite() and v >= 0 for v in (bf, sf)):
        raise ValueError("Fees must be nonnegative finite amounts")
    return sell_fill["gross_quote"] - buy_fill["gross_quote"] - bf - sf
