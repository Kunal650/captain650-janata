"""What-if variant explorer: every sensible lever, one ranking.

This is the engine behind the paid Launch Pack's variant work. A
founder rarely asks "what is my buy %?" — they ask "what should I
change?" Explore answers mechanically: from one base offer it
generates single-lever variants (price ladder, channel alternatives,
adding one supported trust claim, target-segment variants), scores
every variant on the same 10,000 personas with the exact same
published rules as `janata650 test`, and ranks them twice — by
buy % (demand) and by revenue proxy (buy personas x price) —
because the two rankings routinely disagree and that disagreement
is the decision.

One lever at a time, on purpose: interactions between levers are
not explored here. To test a combination (e.g. lower price AND a
new claim), build that offer and use `janata650 compare`.

Claim warning, stated in every output: a claim variant only helps
in this simulation because personas trust that signal. In the real
world a claim must be TRUE for the actual product. Adding a claim
you cannot honour — COD you won't accept, returns you won't take,
a trial pack that doesn't exist — is fraud, not marketing, and no
buy % in this file makes it acceptable. Explore deliberately never
generates an "add every claim" variant: claim-stuffing is exactly
the failure mode this tool refuses to optimise.

Honest scope: deterministic rule-based personas, not real customers
and not LLMs. A directional pre-test only; the best variant here is
a hypothesis to validate with real customers, not a prediction.
Same seed + same base offer = identical explore hash.
"""
from collections import Counter

from .personas import (ARCHETYPES, CHANNELS, CITY_TIERS, TRUST_DRIVERS,
                       canonical, sha256_text)
from .simulate import (captain_verdict, offer_hash, score_persona,
                       validate_offer, verdict_for)

PRICE_MULTIPLIERS = [0.7, 0.85, 1.15, 1.3]

# Supported trust claims a seller can actually choose to offer.
# `friend_recommendation` is a trust driver personas have, but it is
# not a claim a seller can make, so explore never adds it. Claims
# like "money_back" / "free_shipping" are NOT supported by the
# scoring rules; the supported equivalents are `easy_returns` and
# `free_delivery`. Inventing unsupported claims would score zero
# trust overlap and mislead the founder, so they are not generated.
ADDABLE_CLAIMS = [c for c in TRUST_DRIVERS
                  if c != "friend_recommendation"]

CLAIM_WARNING = (
    "CLAIM WARNING: claim variants assume the claim is TRUE for "
    "the real product. Adding a claim you cannot honour — COD you "
    "won't accept, returns you won't take, a trial pack that "
    "doesn't exist, ingredients or origin you can't prove — is "
    "fraud, not marketing. Only test claims you can actually "
    "deliver, and never stuff claims to chase a buy %.")

RANKING_RULE = (
    "by buy: buy_pct desc, tie-break mean_score desc, then "
    "variant_id asc. by revenue proxy: revenue_proxy_inr desc "
    "(buy personas x price), tie-break buy_pct desc, then "
    "variant_id asc. Revenue proxy is a relative variant index "
    "over 10,000 synthetic personas — not a sales forecast.")


def generate_variants(base_raw: dict) -> list:
    """Deterministic single-lever variants of a base offer.

    Returns [{variant_id, family, label, change, offer}] with the
    base offer first (family "base"). Every variant differs from
    the base in exactly one lever.
    """
    base = validate_offer(base_raw)
    variants = [{
        "variant_id": "base",
        "family": "base",
        "label": "Base offer (unchanged)",
        "change": {},
        "offer": base,
    }]

    for mult in PRICE_MULTIPLIERS:
        price = round(base["price_inr"] * mult, 2)
        if price == base["price_inr"]:
            continue
        pct = round((mult - 1.0) * 100)
        variants.append({
            "variant_id": f"price_{int(round(mult * 100)):03d}",
            "family": "price",
            "label": f"Price {'+' if pct > 0 else ''}{pct}% "
                     f"(₹{price:,.0f})",
            "change": {"price_inr": price, "multiplier": mult},
            "offer": dict(base, price_inr=price),
        })

    for channel in CHANNELS:
        if channel == base["channel"]:
            continue
        variants.append({
            "variant_id": f"channel_{channel}",
            "family": "channel",
            "label": f"Sell via {channel} instead of "
                     f"{base['channel']}",
            "change": {"channel": channel},
            "offer": dict(base, channel=channel),
        })

    for claim in ADDABLE_CLAIMS:
        if claim in base["claims"]:
            continue
        variants.append({
            "variant_id": f"claim_add_{claim}",
            "family": "claim",
            "label": f"Add claim: {claim} (only if true)",
            "change": {"add_claim": claim},
            "offer": dict(base,
                          claims=sorted(base["claims"] + [claim])),
        })

    targets = list(ARCHETYPES) + list(CITY_TIERS)
    for target in targets:
        if target == base["target_segment"]:
            continue
        variants.append({
            "variant_id": f"target_{target}",
            "family": "target",
            "label": f"Target segment: {target}",
            "change": {"target_segment": target},
            "offer": dict(base, target_segment=target),
        })
    if base["target_segment"] is not None:
        variants.append({
            "variant_id": "target_none",
            "family": "target",
            "label": "No target segment (broad positioning)",
            "change": {"target_segment": None},
            "offer": dict(base, target_segment=None),
        })
    return variants


def _demand(roster, offer):
    """Demand for one offer via the published scoring rules.

    Identical math to run_simulation's demand block (tests assert
    the base variant matches a full simulation exactly); explore
    skips the WTP curve and breakdowns so ~40 variants stay fast.
    """
    votes = Counter()
    score_total = 0.0
    for p in roster:
        score, _ = score_persona(p, offer)
        votes[verdict_for(score)] += 1
        score_total += score
    n = len(roster)
    pct = lambda c: round(100.0 * c / n, 2)
    return {
        "buy": votes["buy"], "maybe": votes["maybe"],
        "no": votes["no"],
        "buy_pct": pct(votes["buy"]),
        "maybe_pct": pct(votes["maybe"]),
        "no_pct": pct(votes["no"]),
        "mean_score": round(score_total / n, 2),
    }


def _why_best(best, base):
    """Mechanical explanation of the winning lever. No vibes."""
    if best["variant_id"] == "base":
        return (
            "No single lever beats the base offer on buy %. The "
            "offer as-is is the strongest single-lever variant "
            "tested; improvement would need a combination of "
            "levers (test it with `compare`) or a different "
            "product/positioning, not a tweak.")
    delta_pp = round(best["demand"]["buy_pct"]
                     - base["demand"]["buy_pct"], 2)
    proxy_delta_pct = round(
        100.0 * (best["revenue_proxy_inr"]
                 - base["revenue_proxy_inr"])
        / base["revenue_proxy_inr"], 2) \
        if base["revenue_proxy_inr"] else 0.0
    lever = {
        "price": "the price lever",
        "channel": "the channel lever — these personas shop "
                   "somewhere else; channel operations cost is "
                   "not modelled, so check what selling there "
                   "actually costs you",
        "claim": "a trust-signal lever — valid ONLY if the claim "
                 "is true for the real product (see claim "
                 "warning)",
        "target": "the targeting lever — note buy % is still "
                  "over all 10,000 personas, so this measures "
                  "positioning fit, not the size of the target "
                  "audience",
    }[best["family"]]
    text = (
        f"Best single lever is {lever}: \"{best['label']}\" lifts "
        f"buy from {base['demand']['buy_pct']}% to "
        f"{best['demand']['buy_pct']}% ({delta_pp:+.2f} percentage "
        f"points), verdict {base['verdict']} -> {best['verdict']}, "
        f"revenue proxy {proxy_delta_pct:+.2f}% vs base. "
        "Directional signal only — pilot this variant with real "
        "customers before committing stock or ad spend.")
    return text


def explore_offer(roster: list, base_raw: dict) -> dict:
    base_offer = validate_offer(base_raw)
    variants = []
    for v in generate_variants(base_offer):
        demand = _demand(roster, v["offer"])
        variants.append({
            "variant_id": v["variant_id"],
            "family": v["family"],
            "label": v["label"],
            "change": v["change"],
            "offer": v["offer"],
            "offer_hash": offer_hash(v["offer"]),
            "demand": demand,
            "verdict": captain_verdict(
                demand["buy_pct"], demand["maybe_pct"])["code"],
            "revenue_proxy_inr": round(
                demand["buy"] * v["offer"]["price_inr"], 2),
        })

    base = variants[0]
    for v in variants:
        v["buy_delta_pp_vs_base"] = round(
            v["demand"]["buy_pct"] - base["demand"]["buy_pct"], 2)
        v["revenue_proxy_delta_pct_vs_base"] = round(
            100.0 * (v["revenue_proxy_inr"]
                     - base["revenue_proxy_inr"])
            / base["revenue_proxy_inr"], 2) \
            if base["revenue_proxy_inr"] else 0.0

    by_buy = sorted(
        variants,
        key=lambda v: (-v["demand"]["buy_pct"],
                       -v["demand"]["mean_score"],
                       v["variant_id"]))
    by_proxy = sorted(
        variants,
        key=lambda v: (-v["revenue_proxy_inr"],
                       -v["demand"]["buy_pct"],
                       v["variant_id"]))
    for rank, v in enumerate(by_buy, start=1):
        v["rank_by_buy"] = rank
    for rank, v in enumerate(by_proxy, start=1):
        v["rank_by_revenue_proxy"] = rank

    best_by_buy = by_buy[0]
    best_by_proxy = by_proxy[0]
    best_per_family = {}
    for family in ("price", "channel", "claim", "target"):
        fam = [v for v in by_buy if v["family"] == family]
        if fam:
            best_per_family[family] = fam[0]["variant_id"]

    if best_by_buy["variant_id"] == "base":
        headline = (
            f"No single lever beats the base offer "
            f"({base['demand']['buy_pct']}% buy, verdict "
            f"{base['verdict']}) across {len(variants) - 1} "
            "variants tested. Directional signal only.")
    else:
        headline = (
            f"Best variant: \"{best_by_buy['label']}\" — "
            f"{best_by_buy['demand']['buy_pct']}% buy vs "
            f"{base['demand']['buy_pct']}% base "
            f"({best_by_buy['buy_delta_pp_vs_base']:+.2f} pp), "
            f"verdict {best_by_buy['verdict']}. "
            f"Best by revenue proxy: "
            f"\"{best_by_proxy['label']}\" "
            f"(₹{best_by_proxy['revenue_proxy_inr']:,.0f} proxy, "
            f"{best_by_proxy['demand']['buy_pct']}% buy). "
            "Directional signal only — validate with real "
            "customers.")

    result = {
        "personas": len(roster),
        "base_offer": base_offer,
        "base_offer_hash": base["offer_hash"],
        "variant_count": len(variants),
        "families": {
            family: sum(1 for v in variants
                        if v["family"] == family)
            for family in ("base", "price", "channel", "claim",
                           "target")},
        "ranking_rule": RANKING_RULE,
        "headline": headline,
        "best_variant": {
            "variant_id": best_by_buy["variant_id"],
            "family": best_by_buy["family"],
            "label": best_by_buy["label"],
            "buy_pct": best_by_buy["demand"]["buy_pct"],
            "verdict": best_by_buy["verdict"],
            "buy_delta_pp_vs_base":
                best_by_buy["buy_delta_pp_vs_base"],
            "revenue_proxy_inr": best_by_buy["revenue_proxy_inr"],
            "why": _why_best(best_by_buy, base),
        },
        "best_by_revenue_proxy": {
            "variant_id": best_by_proxy["variant_id"],
            "family": best_by_proxy["family"],
            "label": best_by_proxy["label"],
            "buy_pct": best_by_proxy["demand"]["buy_pct"],
            "verdict": best_by_proxy["verdict"],
            "revenue_proxy_inr": best_by_proxy["revenue_proxy_inr"],
            "revenue_proxy_delta_pct_vs_base":
                best_by_proxy["revenue_proxy_delta_pct_vs_base"],
        },
        "best_per_family": best_per_family,
        "ranking_by_buy": [v["variant_id"] for v in by_buy],
        "ranking_by_revenue_proxy": [v["variant_id"]
                                     for v in by_proxy],
        "variants": variants,
        "claim_warning": CLAIM_WARNING,
        "warnings": [
            CLAIM_WARNING,
            "One lever at a time: interactions between levers "
            "are not explored. Test a combination with "
            "`janata650 compare`.",
            "Revenue proxy is buy personas x price over 10,000 "
            "synthetic personas — a relative variant index, not "
            "a sales forecast. It ignores margins, channel "
            "fees, returns, and claim fulfilment cost.",
            "Target variants keep the denominator at all 10,000 "
            "personas: they measure positioning fit, not "
            "audience size.",
        ],
        "honest_scope": (
            "Deterministic rule-based personas, not real "
            "customers and not LLMs. Directional pre-test only; "
            "validate the best variant with real customers "
            "before major spend."),
    }
    result["explore_hash"] = sha256_text(canonical(
        {k: v for k, v in result.items() if k != "explore_hash"}))
    return result
