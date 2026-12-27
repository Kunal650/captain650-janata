"""Market-test simulation: 10,000 personas vote with their wallets.

Scoring is fully transparent and rule-based (see score_persona). Same
seed + same offer always gives the identical result and result hash.
This is a directional pre-test, not real customer research.
"""
from collections import Counter, defaultdict

from .personas import CATEGORIES, CHANNELS, canonical, sha256_text

BUY_THRESHOLD = 65.0
MAYBE_THRESHOLD = 45.0
PRICE_MULTIPLIERS = [0.5, 0.75, 0.9, 1.0, 1.1, 1.25, 1.5, 2.0]

# Captain650 verdict thresholds (stated publicly, applied mechanically).
VERDICT_LAUNCH_BUY_PCT = 35.0
VERDICT_TEST_PRICE_BUY_PCT = 20.0

# v1.3.0 additive derived slices. These keys are EXCLUDED from
# result_hash (see run_simulation) so every result hash published
# since v1.0.0 stays byte-identical. The slices are pure
# re-aggregations of the same 10,000 votes: anyone can recompute
# them from seed + offer, and tests assert they sum to the totals
# that ARE covered by the hash.
HASH_EXCLUDED_KEYS = ("by_language", "top_tier_language_cells",
                      "language_slice_note")
# Tier x language cells smaller than this are not ranked, so a
# handful of personas cannot top the table by luck.
MIN_CELL_PERSONAS = 50
TOP_CELLS = 10


def validate_offer(offer: dict) -> dict:
    """Validate and normalise an offer dict. Raises ValueError."""
    if not isinstance(offer, dict):
        raise ValueError("offer must be a JSON object")
    name = str(offer.get("product_name", "")).strip()
    if not name:
        raise ValueError("product_name is required")
    category = offer.get("category")
    if category not in CATEGORIES:
        raise ValueError(f"category must be one of {CATEGORIES}")
    price = offer.get("price_inr")
    if not isinstance(price, (int, float)) or isinstance(price, bool) \
            or price <= 0:
        raise ValueError("price_inr must be a positive number")
    channel = offer.get("channel", "online_marketplace")
    if channel not in CHANNELS:
        raise ValueError(f"channel must be one of {CHANNELS}")
    claims = offer.get("claims", [])
    if not isinstance(claims, list) or not all(
            isinstance(c, str) for c in claims):
        raise ValueError("claims must be a list of strings")
    target = offer.get("target_segment")
    if target is not None and not isinstance(target, str):
        raise ValueError("target_segment must be a string or null")
    return {
        "product_name": name,
        "category": category,
        "price_inr": float(price),
        "channel": channel,
        "claims": sorted(set(c.strip().lower() for c in claims if c.strip())),
        "target_segment": target,
    }


def offer_hash(offer: dict) -> str:
    return sha256_text(canonical(validate_offer(offer)))


def score_persona(persona: dict, offer: dict, price_inr: float = None):
    """Transparent scoring, 0-100. Returns (score, components dict).

    Components (max points):
      category affinity   0..40  persona's affinity for the category
      affordability       0..30  price vs monthly income, scaled by
                                 the persona's price sensitivity
      channel match       0..12  offer channel == persona's channel
      trust match         0..12  overlap of claims with trust drivers
      segment match       0..6   target_segment matches archetype/segment
                                 (neutral 3 if no target given)
    """
    price = offer["price_inr"] if price_inr is None else price_inr
    affinity = persona["category_affinities"][offer["category"]]
    affinity_pts = 40.0 * affinity

    # Price as a share of monthly income. Under ~0.5% is painless;
    # 6%+ of a month's income on one discretionary item is a major
    # decision. Sensitivity steepens the curve.
    share = price / persona["income_mid_inr"]
    pain = min(1.0, share / 0.06) ** (0.6 + persona["price_sensitivity"])
    affordability_pts = 30.0 * (1.0 - pain)

    channel_pts = 12.0 if persona["channel"] == offer["channel"] else 3.0

    overlap = len(set(offer["claims"]) & set(persona["trust_drivers"]))
    trust_pts = min(12.0, 6.0 * overlap)

    target = offer.get("target_segment")
    if not target:
        segment_pts = 3.0
    elif target in (persona["archetype"], persona["segment"],
                    persona["city_tier"]):
        segment_pts = 6.0
    else:
        segment_pts = 0.0

    components = {
        "affinity": round(affinity_pts, 3),
        "affordability": round(affordability_pts, 3),
        "channel": channel_pts,
        "trust": trust_pts,
        "segment": segment_pts,
    }
    score = round(max(0.0, min(100.0, sum(components.values()))), 3)
    return score, components


def verdict_for(score: float) -> str:
    if score >= BUY_THRESHOLD:
        return "buy"
    if score >= MAYBE_THRESHOLD:
        return "maybe"
    return "no"


def primary_objection(persona: dict, offer: dict, components: dict) -> str:
    """The single biggest reason a non-buyer holds back."""
    # Normalised gaps (fraction of each component's maximum lost), so
    # components with bigger point budgets don't always dominate.
    gaps = {
        "price_too_high": (30.0 - components["affordability"]) / 30.0,
        "low_category_interest": (40.0 - components["affinity"]) / 40.0,
        "channel_mismatch": (12.0 - components["channel"]) / 12.0,
        "missing_trust_signal": (12.0 - components["trust"]) / 12.0,
        "not_for_my_segment": (6.0 - components["segment"]) / 6.0,
    }
    return max(gaps, key=gaps.get)


def captain_verdict(buy_pct: float, maybe_pct: float) -> dict:
    if buy_pct >= VERDICT_LAUNCH_BUY_PCT:
        code, text = "launch", (
            "Demand signal is strong. Proceed to a small real-world "
            "pilot and validate with actual customers before scaling.")
    elif buy_pct >= VERDICT_TEST_PRICE_BUY_PCT:
        code, text = "test_price", (
            "Real interest exists but price/offer fit is not proven. "
            "Test a lower price or stronger trust signals first.")
    else:
        code, text = "rework", (
            "Weak demand signal at this price and positioning. Rework "
            "the offer, price, channel, or target segment before "
            "spending on stock or ads.")
    return {
        "code": code, "text": text,
        "thresholds": {
            "launch_buy_pct_gte": VERDICT_LAUNCH_BUY_PCT,
            "test_price_buy_pct_gte": VERDICT_TEST_PRICE_BUY_PCT,
            "else": "rework",
        },
        "buy_pct": buy_pct, "maybe_pct": maybe_pct,
    }


def run_simulation(roster: list, offer_raw: dict) -> dict:
    offer = validate_offer(offer_raw)
    votes = Counter()
    objections = Counter()
    seg = defaultdict(Counter)
    moh = defaultdict(Counter)
    tier = defaultdict(Counter)
    lang = defaultdict(Counter)
    tier_lang = defaultdict(Counter)
    score_total = 0.0
    for p in roster:
        score, comps = score_persona(p, offer)
        vote = verdict_for(score)
        votes[vote] += 1
        score_total += score
        seg[p["segment"]][vote] += 1
        moh[p["mohalla_id"]][vote] += 1
        tier[p["city_tier"]][vote] += 1
        lang[p["language"]][vote] += 1
        tier_lang[(p["city_tier"], p["language"])][vote] += 1
        if vote != "buy":
            objections[primary_objection(p, offer, comps)] += 1

    n = len(roster)
    pct = lambda c: round(100.0 * c / n, 2)

    def breakdown(groups):
        out = {}
        for key in sorted(groups, key=str):
            c = groups[key]
            total = sum(c.values())
            out[str(key)] = {
                "personas": total,
                "buy_pct": round(100.0 * c["buy"] / total, 2),
                "maybe_pct": round(100.0 * c["maybe"] / total, 2),
                "no_pct": round(100.0 * c["no"] / total, 2),
            }
        return out

    seg_break = breakdown(seg)
    ranked = sorted(seg_break.items(),
                    key=lambda kv: kv[1]["buy_pct"], reverse=True)

    # Willingness-to-pay curve: re-score everyone at each price point.
    curve = []
    for mult in PRICE_MULTIPLIERS:
        price = round(offer["price_inr"] * mult, 2)
        buys = sum(1 for p in roster
                   if score_persona(p, offer, price)[0] >= BUY_THRESHOLD)
        curve.append({"price_inr": price, "multiplier": mult,
                      "buy_pct": pct(buys)})

    def slice_breakdown(groups):
        """Like breakdown(), plus raw counts and share of all
        personas, so slices can be summed and checked."""
        out = {}
        for key in sorted(groups, key=str):
            c = groups[key]
            total = sum(c.values())
            out[str(key)] = {
                "personas": total,
                "share_pct": pct(total),
                "buy": c["buy"], "maybe": c["maybe"], "no": c["no"],
                "buy_pct": round(100.0 * c["buy"] / total, 2),
                "maybe_pct": round(100.0 * c["maybe"] / total, 2),
                "no_pct": round(100.0 * c["no"] / total, 2),
            }
        return out

    by_language = slice_breakdown(lang)
    cells = []
    for (city_tier, language), c in tier_lang.items():
        total = sum(c.values())
        if total < MIN_CELL_PERSONAS:
            continue
        cells.append({
            "city_tier": city_tier,
            "language": language,
            "personas": total,
            "buy": c["buy"], "maybe": c["maybe"], "no": c["no"],
            "buy_pct": round(100.0 * c["buy"] / total, 2),
            "maybe_pct": round(100.0 * c["maybe"] / total, 2),
            "no_pct": round(100.0 * c["no"] / total, 2),
        })
    # Rank by buy %, then cell size, then names: fully deterministic.
    cells.sort(key=lambda c: (-c["buy_pct"], -c["personas"],
                              c["city_tier"], c["language"]))
    top_cells = cells[:TOP_CELLS]

    result = {
        "offer": offer,
        "offer_hash": offer_hash(offer),
        "personas": n,
        "demand": {
            "buy": votes["buy"], "maybe": votes["maybe"], "no": votes["no"],
            "buy_pct": pct(votes["buy"]),
            "maybe_pct": pct(votes["maybe"]),
            "no_pct": pct(votes["no"]),
            "mean_score": round(score_total / n, 2),
        },
        "willingness_to_pay_curve": curve,
        "top_objections": [
            {"objection": k, "personas": v, "pct_of_non_buyers":
             round(100.0 * v / max(1, n - votes["buy"]), 2)}
            for k, v in objections.most_common()],
        "best_segments": [{"segment": k, **v} for k, v in ranked[:5]],
        "worst_segments": [{"segment": k, **v} for k, v in ranked[-5:]],
        "by_city_tier": breakdown(tier),
        "by_language": by_language,
        "top_tier_language_cells": top_cells,
        "language_slice_note": (
            "Language is not a scoring input. Language and "
            "tier x language slices re-aggregate the same votes; "
            "differences reflect the mohalla mix (city tier, "
            "income, channel) correlated with each language in "
            "the roster, not a claim that a language causes "
            "demand. Use slices to decide where to pilot and "
            "which language to write copy in first — then "
            "validate with real customers."),
        "by_mohalla_buy_pct": {
            k: v["buy_pct"] for k, v in breakdown(moh).items()},
        "captain650_verdict": captain_verdict(pct(votes["buy"]),
                                              pct(votes["maybe"])),
        "honest_scope": (
            "Deterministic rule-based personas, not real customers and "
            "not LLMs. Directional pre-test only; validate with real "
            "customers before major spend."),
    }
    # Hash covers the core result exactly as published since
    # v1.0.0. HASH_EXCLUDED_KEYS are v1.3.0 derived slices,
    # excluded so old hashes stay stable; recompute them from
    # seed + offer to audit (docs/AUDIT.md).
    result["result_hash"] = sha256_text(canonical(
        {k: v for k, v in result.items()
         if k != "result_hash" and k not in HASH_EXCLUDED_KEYS}))
    return result
