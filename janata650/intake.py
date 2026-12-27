"""Intake-to-report delivery pipeline (v1.4.0).

Turns a free-scan / paid-report intake (the fields collected by the
GitHub issue templates, as JSON) into a delivery-ready report:
validated, simulated on the 10,000 personas, rendered as JSON and
Markdown, with hashes anyone can recompute.

Privacy rule, enforced here and pinned by tests: customer identity
fields (name, email, phone, company, ...) are NEVER echoed into the
report or the ledger. Only ``customer_hash`` (the same hash the
order book uses, see earning.customer_hash) may appear. Unknown
intake fields are rejected by name only — values are never quoted
back in error messages either, so a stray private field cannot leak
through an error string.

Honest scope: deterministic rule-based personas, not real customers
and not LLMs. Directional pre-test only.
"""
from . import __version__
from .earning import PACKS, customer_hash, quote
from .personas import (ARCHETYPES, CATEGORIES, CHANNELS, CITY_TIERS,
                       TRUST_DRIVERS, canonical, roster_hash,
                       sha256_text)
from .report import OBJECTION_ADVICE, price_recommendation
from .simulate import run_simulation, validate_offer

HONEST_BANNER = (
    "Honest scope: deterministic rule-based synthetic personas — "
    "not real customers, not LLMs, not a sales prediction. This is "
    "a directional pre-test to catch obvious price/channel/"
    "positioning mistakes before real spend; validate with real "
    "customers before major decisions.")

FICTIONAL_INTAKE_LABEL = (
    "FICTIONAL EXAMPLE — this product and customer do not exist "
    "and nobody paid for this report.")

# Pack aliases accepted from the issue templates / plain language.
PACK_ALIASES = {
    "demo_scan": "demo_scan", "free": "demo_scan",
    "free_scan": "demo_scan", "free_demo_scan": "demo_scan",
    "janata_test": "janata_test", "launch_pack": "launch_pack",
    "scale_retainer": "scale_retainer", "retainer": "scale_retainer",
}

# Identity fields: hashed (primary) or dropped, never echoed.
IDENTITY_FIELDS = (
    "customer_name", "contact_name", "company_name", "customer",
    "customer_email", "email", "customer_phone", "phone",
    "whatsapp", "contact",
)
# Order matters: first present field is the primary identity whose
# hash must match the order book's customer_hash for that customer.
_PRIMARY_IDENTITY = ("customer_name", "contact_name", "company_name",
                     "customer", "customer_email", "email",
                     "customer_phone", "phone", "whatsapp", "contact")

ALLOWED_FIELDS = {
    "product", "product_name", "category", "price_inr", "channel",
    "claims", "target_segment", "pack", "currency", "fictional",
} | set(IDENTITY_FIELDS)

# Delivery SLA per pack, matching docs/FREE_SCAN.md. The free scan
# via issue is best-effort; the self-serve CLI is instant.
SLA = {
    "demo_scan": "3 working days, best effort (via issue); "
                 "self-serve CLI is instant",
    "janata_test": "48 hours from confirmed payment + complete intake",
    "launch_pack": "4 days from confirmed payment + complete intake",
    "scale_retainer": "24-hour priority turnaround, ongoing monthly",
}

_VALID_TARGETS = (set(ARCHETYPES) | set(CITY_TIERS)
                  | {f"{a}_{t}" for a in ARCHETYPES
                     for t in CITY_TIERS})


def _parse_price(value):
    """Accept 299, 299.0, "299", "₹299", "1,499". Else None."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        cleaned = value.strip().replace("₹", "").replace(",", "") \
            .replace("Rs.", "").replace("Rs", "").strip()
        try:
            return float(cleaned)
        except ValueError:
            return None
    return None


def validate_intake(raw) -> dict:
    """Validate + normalise an intake dict. Raises ValueError with
    every problem listed (field names only, never values of
    identity/unknown fields). Returns the normalised intake with
    identity already reduced to ``customer_hash``."""
    if not isinstance(raw, dict):
        raise ValueError("intake must be a JSON object")
    errors = []

    unknown = sorted(set(raw) - ALLOWED_FIELDS)
    if unknown:
        errors.append(
            "unknown field(s): " + ", ".join(unknown)
            + " (allowed: product, category, price_inr, channel, "
              "claims, target_segment, pack, currency, fictional, "
              "plus customer identity fields which are hashed, "
              "never stored)")

    product = raw.get("product", raw.get("product_name"))
    if not isinstance(product, str) or not product.strip():
        errors.append("product is required (non-empty string)")
        product = ""
    elif len(product.strip()) > 120:
        errors.append("product must be at most 120 characters")

    category = raw.get("category")
    if category not in CATEGORIES:
        errors.append(f"category is required and must be one of "
                      f"{CATEGORIES}")

    price = _parse_price(raw.get("price_inr"))
    if price is None or price <= 0:
        errors.append("price_inr is required and must be a positive "
                      "number (rupees, e.g. 299)")
    elif price > 10_000_000:
        errors.append("price_inr looks wrong (> ₹1 crore); check "
                      "for an extra zero")

    channel = raw.get("channel")
    if channel not in CHANNELS:
        errors.append(f"channel is required and must be one of "
                      f"{CHANNELS}")

    claims_raw = raw.get("claims", [])
    if isinstance(claims_raw, str):
        claims = [c.strip().lower() for c in claims_raw.split(",")
                  if c.strip()]
    elif isinstance(claims_raw, list) and all(
            isinstance(c, str) for c in claims_raw):
        claims = sorted({c.strip().lower() for c in claims_raw
                         if c.strip()})
    else:
        errors.append("claims must be a list of strings or a "
                      "comma-separated string")
        claims = []
    bad_claims = [c for c in claims if c not in TRUST_DRIVERS]
    if bad_claims:
        errors.append(f"unknown claim(s): {', '.join(bad_claims)}; "
                      f"use any of {TRUST_DRIVERS}")

    target = raw.get("target_segment")
    if isinstance(target, str):
        target = target.strip().lower() or None
    if target is not None and target not in _VALID_TARGETS:
        errors.append(
            "target_segment must be an archetype (e.g. young_parent, "
            "student), a city tier (metro/tier1/tier2/tier3/rural), "
            "an archetype_tier segment, or null")

    pack_raw = raw.get("pack")
    pack = (PACK_ALIASES.get(pack_raw.strip().lower())
            if isinstance(pack_raw, str) else None)
    if pack is None:
        errors.append("pack is required and must be one of "
                      "demo_scan (free), janata_test, launch_pack, "
                      "scale_retainer")

    currency = raw.get("currency", "INR")
    if isinstance(currency, str):
        currency = currency.strip().upper()
    if currency not in ("INR", "USD"):
        errors.append("currency must be INR or USD")

    fictional = raw.get("fictional", False)
    if not isinstance(fictional, bool):
        errors.append("fictional must be true or false")
        fictional = False

    identity_present = [f for f in IDENTITY_FIELDS
                        if isinstance(raw.get(f), str)
                        and raw[f].strip()]
    for field in IDENTITY_FIELDS:
        if field in raw and raw[field] is not None and not (
                isinstance(raw[field], str) and raw[field].strip()):
            errors.append(f"{field}, if given, must be a non-empty "
                          "string")

    if errors:
        raise ValueError("invalid intake: " + "; ".join(errors))

    primary = next((raw[f] for f in _PRIMARY_IDENTITY
                    if f in identity_present), None)
    return {
        "product": product.strip(),
        "category": category,
        "price_inr": price,
        "channel": channel,
        "claims": claims,
        "target_segment": target,
        "pack": pack,
        "currency": currency,
        "fictional": fictional,
        # Hash only. The raw identity never leaves this function.
        "customer_hash": (customer_hash(primary)
                          if primary else None),
        "identity_fields_received": len(identity_present),
    }


def intake_to_offer(intake: dict) -> dict:
    """Normalised intake -> simulation offer (validated again)."""
    return validate_offer({
        "product_name": intake["product"],
        "category": intake["category"],
        "price_inr": intake["price_inr"],
        "channel": intake["channel"],
        "claims": intake["claims"],
        "target_segment": intake["target_segment"],
    })


def next_step(pack: str, currency: str) -> dict:
    """Pack-appropriate next step. Free -> Janata Test upsell.
    Paid -> no hard upsell, at most a soft retainer mention."""
    symbol = "₹" if currency == "INR" else "$"
    price = lambda p: (PACKS[p]["price_inr"] if currency == "INR"
                       else PACKS[p]["price_usd"])
    if pack == "demo_scan":
        return {
            "kind": "upsell",
            "text": (
                "This free scan tested 1 offer. The Janata Test "
                f"({symbol}{price('janata_test'):,}, 48 hours) tests "
                "up to 3 price/channel/claims variants of your "
                "offer, adds the willingness-to-pay write-up, "
                "segment targeting, and a written verdict — the "
                "numbers above are real, the paid part is variant "
                "judgement. See docs/FREE_SCAN.md."),
        }
    if pack == "scale_retainer":
        return {"kind": "none",
                "text": "Retainer: send the next offer whenever "
                        "ready; monthly trend report follows the "
                        "usual cycle."}
    return {
        "kind": "soft_mention",
        "text": (
            "No upsell is needed to use this report. If you end up "
            "testing offers every month, the Scale Retainer "
            f"({symbol}{price('scale_retainer'):,}/month) covers "
            "up to 40 tests a month with 24-hour priority — "
            "mentioned once, here, and nowhere else in this report."),
    }


def build_intake_report(roster: list, raw_intake, seed: int = 650) -> dict:
    """Full pipeline: validate -> offer -> simulate -> report dict.
    Deterministic: same roster + same intake = identical report
    hash. Contains no raw customer identity, ever."""
    intake = validate_intake(raw_intake)
    offer = intake_to_offer(intake)
    result = run_simulation(roster, offer)
    pack_info = PACKS[intake["pack"]]
    report = {
        "report_kind": "intake_delivery_report",
        "version": __version__,
        "fictional": intake["fictional"],
        "label": (FICTIONAL_INTAKE_LABEL if intake["fictional"]
                  else None),
        "honest_scope_banner": HONEST_BANNER,
        "seed": seed,
        "personas": len(roster),
        "roster_hash": roster_hash(roster),
        "intake": {
            "product": intake["product"],
            "category": intake["category"],
            "price_inr": intake["price_inr"],
            "channel": intake["channel"],
            "claims": intake["claims"],
            "target_segment": intake["target_segment"],
            "pack": intake["pack"],
            "currency": intake["currency"],
            "customer_hash": intake["customer_hash"],
        },
        "pack": {
            "pack_id": intake["pack"],
            "name": pack_info["name"],
            "sla": SLA[intake["pack"]],
            "includes": pack_info["includes"],
        },
        "quote": quote(intake["pack"], intake["currency"]),
        "offer": result["offer"],
        "offer_hash": result["offer_hash"],
        "result_hash": result["result_hash"],
        "demand": result["demand"],
        "verdict": result["captain650_verdict"],
        "willingness_to_pay_curve":
            result["willingness_to_pay_curve"],
        "price_recommendation": price_recommendation(result),
        "best_segments": result["best_segments"],
        "worst_segments": result["worst_segments"],
        "by_city_tier": result["by_city_tier"],
        "by_language": result["by_language"],
        "top_tier_language_cells":
            result["top_tier_language_cells"],
        "language_slice_note": result["language_slice_note"],
        "top_objections": [
            {**o, "advice": OBJECTION_ADVICE.get(o["objection"], "")}
            for o in result["top_objections"]],
        "next_step": next_step(intake["pack"], intake["currency"]),
        "reproduce": (
            "python3 -m janata650 intake --file <intake.json> "
            "--no-record  # same seed + intake = same hashes"),
        "privacy_note": (
            "Customer identity, if supplied in the intake, is "
            "stored only as customer_hash; raw name/email/phone "
            "never appear in this report or the public ledger."),
    }
    report["report_hash"] = sha256_text(canonical(report))
    return report


def _md_cell(value) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")


def render_intake_markdown(report: dict) -> str:
    """Delivery-ready Markdown rendering of an intake report."""
    d = report["demand"]
    v = report["verdict"]
    intake = report["intake"]
    lines = [
        f"# Janata report — {_md_cell(intake['product'])}",
        "",
        f"> **{report['honest_scope_banner']}**",
    ]
    if report["fictional"]:
        lines += ["", f"> **{FICTIONAL_INTAKE_LABEL}**"]
    lines += [
        "",
        f"- Pack: {report['pack']['name']} · SLA: "
        f"{report['pack']['sla']}",
        f"- Offer: ₹{intake['price_inr']:,.0f} · "
        f"{intake['category']} · {intake['channel']}"
        + (f" · claims: {', '.join(intake['claims'])}"
           if intake["claims"] else "")
        + (f" · target: {intake['target_segment']}"
           if intake["target_segment"] else ""),
        f"- Personas: {report['personas']:,} (seed "
        f"{report['seed']}) · Version: {report['version']}",
        "",
        "## Verdict",
        "",
        f"**{v['code']}** — {v['text']}",
        "",
        f"Buy **{d['buy_pct']}%** ({d['buy']:,}) · Maybe "
        f"**{d['maybe_pct']}%** ({d['maybe']:,}) · No "
        f"**{d['no_pct']}%** ({d['no']:,}) · mean score "
        f"{d['mean_score']}/100. Thresholds: launch ≥ "
        f"{v['thresholds']['launch_buy_pct_gte']:.0f}% buy, "
        f"test-price ≥ "
        f"{v['thresholds']['test_price_buy_pct_gte']:.0f}% buy, "
        "else rework.",
        "",
        "## Willingness to pay",
        "",
        "| Price | Buy % |",
        "|---|---|",
    ]
    lines += [f"| ₹{c['price_inr']:,.0f} | {c['buy_pct']}% |"
              for c in report["willingness_to_pay_curve"]]
    lines += [
        "",
        report["price_recommendation"]["advice"],
        "",
        "## Best and worst segments",
        "",
        "| Segment | Personas | Buy % |",
        "|---|---|---|",
    ]
    lines += [f"| {_md_cell(s['segment'])} | {s['personas']:,} | "
              f"{s['buy_pct']}% |" for s in report["best_segments"]]
    lines += ["", "Weakest:", ""]
    lines += [f"- {_md_cell(s['segment'])}: {s['buy_pct']}% buy "
              f"({s['personas']:,} personas)"
              for s in report["worst_segments"]]
    lines += [
        "",
        "## Demand by preferred language",
        "",
        "| Language | Personas | Buy % | Maybe % | No % |",
        "|---|---|---|---|---|",
    ]
    lines += [
        f"| {_md_cell(lang)} | {s['personas']:,} | {s['buy_pct']}% "
        f"| {s['maybe_pct']}% | {s['no_pct']}% |"
        for lang, s in sorted(report["by_language"].items(),
                              key=lambda kv: -kv[1]["buy_pct"])]
    lines += ["", report["language_slice_note"], "",
              "## Top objections", ""]
    lines += [
        f"- **{o['objection']}** — {o['personas']:,} personas "
        f"({o['pct_of_non_buyers']}% of non-buyers). {o['advice']}"
        for o in report["top_objections"]]
    lines += [
        "",
        "## Next step",
        "",
        report["next_step"]["text"],
        "",
        "## Verify this report yourself",
        "",
        f"- Offer hash: `{report['offer_hash']}`",
        f"- Result hash: `{report['result_hash']}`",
        f"- Report hash: `{report['report_hash']}`",
        f"- Roster hash: `{report['roster_hash']}`",
        f"- Reproduce: `{report['reproduce']}`",
        "",
        report["privacy_note"],
        "",
        f"> **{report['honest_scope_banner']}**",
    ]
    if report["fictional"]:
        lines += ["", f"> **{FICTIONAL_INTAKE_LABEL}**"]
    return "\n".join(lines) + "\n"
