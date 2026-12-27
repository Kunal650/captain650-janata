"""Earning engine: validated packs, deterministic quotes, privacy-safe
order book, public revenue ledger starting at exactly zero.

No fake sales, customers, or accuracy claims. Revenue is zero until a
real customer pays, and every rupee/dollar will be recorded publicly
(customer identity stored only as a hash).
"""
import json
import os

from .personas import canonical, sha256_text

# India-first INR + global USD. Open-source core is free forever;
# what is sold is the done-for-you report and Captain650's judgement.
PACKS = {
    "demo_scan": {
        "name": "Free Demo Scan",
        "price_inr": 0, "price_usd": 0, "recurring": None,
        "includes": ["1 offer tested on 10,000 personas",
                     "demand %, top objections, verdict",
                     "public result hash anyone can verify"],
        "turnaround": "self-serve, instant (open-source CLI)",
    },
    "janata_test": {
        "name": "Janata Test",
        "price_inr": 2999, "price_usd": 79, "recurring": None,
        "includes": ["up to 3 offer/price variants tested",
                     "willingness-to-pay curve",
                     "segment + mohalla breakdowns",
                     "written report with launch/test-price/rework verdict"],
        "turnaround": "48 hours",
    },
    "launch_pack": {
        "name": "Launch Pack",
        "price_inr": 9999, "price_usd": 249, "recurring": None,
        "includes": ["up to 10 offer/price/channel variants",
                     "best-segment targeting plan",
                     "objection-handling copy angles",
                     "1 follow-up re-test after changes"],
        "turnaround": "4 days",
    },
    "scale_retainer": {
        "name": "Scale Retainer",
        "price_inr": 24999, "price_usd": 599, "recurring": "monthly",
        "includes": ["unlimited tests (fair use: 40/month)",
                     "monthly demand-trend report",
                     "priority turnaround (24 hours)",
                     "quarterly pricing review with Captain650"],
        "turnaround": "ongoing",
    },
}

CURRENCIES = ("INR", "USD")


def catalogue() -> dict:
    return {k: dict(v) for k, v in PACKS.items()}


def catalogue_hash() -> str:
    return sha256_text(canonical(catalogue()))


def quote(pack_id: str, currency: str = "INR", quantity: int = 1) -> dict:
    """Deterministic quote with a verifiable quote hash."""
    if pack_id not in PACKS:
        raise ValueError(f"unknown pack {pack_id!r}; "
                         f"choose from {sorted(PACKS)}")
    if currency not in CURRENCIES:
        raise ValueError(f"currency must be one of {CURRENCIES}")
    if not isinstance(quantity, int) or isinstance(quantity, bool) \
            or quantity < 1:
        raise ValueError("quantity must be a positive integer")
    pack = PACKS[pack_id]
    unit = pack["price_inr"] if currency == "INR" else pack["price_usd"]
    body = {
        "pack_id": pack_id, "pack_name": pack["name"],
        "currency": currency, "quantity": quantity,
        "unit_price": unit, "total": unit * quantity,
        "recurring": pack["recurring"],
        "catalogue_hash": catalogue_hash(),
        "note": ("Taxes, if applicable, are stated on the invoice. "
                 "No hidden charges. Open-source core stays free."),
    }
    body["quote_hash"] = sha256_text(canonical(body))
    return body


def customer_hash(customer_name: str) -> str:
    """Only this hash is ever stored — never the raw name."""
    return sha256_text("janata650-customer:" +
                       customer_name.strip().lower())


def record_order(orders_path: str, customer_name: str, pack_id: str,
                 currency: str = "INR", quantity: int = 1,
                 paid: bool = False) -> dict:
    """Append a privacy-safe order. Raw customer name is never written."""
    q = quote(pack_id, currency, quantity)
    order = {
        "customer_hash": customer_hash(customer_name),
        "pack_id": pack_id, "currency": currency,
        "quantity": quantity, "total": q["total"],
        "quote_hash": q["quote_hash"], "paid": bool(paid),
    }
    order["order_hash"] = sha256_text(canonical(order))
    os.makedirs(os.path.dirname(os.path.abspath(orders_path)),
                exist_ok=True)
    with open(orders_path, "a", encoding="utf-8") as fh:
        fh.write(canonical(order) + "\n")
    return order


def revenue_summary(orders_path: str = os.path.join("data", "orders.jsonl")):
    """Public revenue: paid orders only. Starts at exactly zero."""
    totals = {"INR": 0, "USD": 0}
    paid_orders = 0
    if os.path.exists(orders_path):
        with open(orders_path, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                order = json.loads(line)
                if order.get("paid"):
                    totals[order["currency"]] += order["total"]
                    paid_orders += 1
    return {
        "revenue_inr": totals["INR"],
        "revenue_usd": totals["USD"],
        "paid_orders": paid_orders,
        "statement": ("Public revenue ledger. Zero means zero: no sales "
                      "have been claimed that did not happen."),
    }
