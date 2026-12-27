"""A/B compare: two offers, same 10,000 personas, one winner.

This is the engine behind the paid Launch Pack: a founder rarely
needs one number, they need to know which variant wins, where, and
what it costs. Both offers are scored by the exact same published
rules as `janata650 test` (see simulate.py) on the exact same
roster, so the comparison is apples-to-apples and reproducible:
same seed + same two offers = identical compare hash.

Winner rule (stated publicly, applied mechanically):
  1. higher buy % wins;
  2. tie-break: higher mean score;
  3. tie-break: higher maybe %;
  4. otherwise an honest tie.
Margin is reported in percentage points of buy % (and mean score).

Honest scope: deterministic rule-based personas, not real customers
and not LLMs. A directional pre-test only; the winner here is a
hypothesis to validate with real customers, not a prediction.
"""
from collections import Counter, defaultdict

from .personas import canonical, sha256_text
from .simulate import run_simulation, score_persona, validate_offer, \
    verdict_for

# v1.3.0 additive derived slice, excluded from compare_hash so
# compare hashes published since v1.2.0 stay byte-identical.
# Recomputable from seed + both offers; tests assert it sums to
# the hashed totals.
HASH_EXCLUDED_KEYS = ("by_language", "language_wins")

WINNER_RULE = (
    "higher buy_pct wins; tie-break higher mean_score; "
    "tie-break higher maybe_pct; otherwise tie")


def _segment_buy(roster, offer):
    """Buy counts per segment for one offer (same scoring as test)."""
    totals = Counter()
    buys = Counter()
    for p in roster:
        totals[p["segment"]] += 1
        score, _ = score_persona(p, offer)
        if verdict_for(score) == "buy":
            buys[p["segment"]] += 1
    return totals, buys


def _objection_map(result):
    return {o["objection"]: o["personas"]
            for o in result["top_objections"]}


def compare_offers(roster: list, offer_a_raw: dict,
                   offer_b_raw: dict) -> dict:
    offer_a = validate_offer(offer_a_raw)
    offer_b = validate_offer(offer_b_raw)
    result_a = run_simulation(roster, offer_a)
    result_b = run_simulation(roster, offer_b)
    da, db = result_a["demand"], result_b["demand"]

    # Winner by the published rule; identical offers must tie.
    key_a = (da["buy_pct"], da["mean_score"], da["maybe_pct"])
    key_b = (db["buy_pct"], db["mean_score"], db["maybe_pct"])
    if key_a > key_b:
        winner = "a"
    elif key_b > key_a:
        winner = "b"
    else:
        winner = "tie"

    # Per-segment wins/losses (buy % within each segment).
    totals, buys_a = _segment_buy(roster, offer_a)
    _, buys_b = _segment_buy(roster, offer_b)
    segments = {}
    seg_wins = {"a": 0, "b": 0, "tie": 0}
    for seg in sorted(totals):
        total = totals[seg]
        pct_a = round(100.0 * buys_a[seg] / total, 2)
        pct_b = round(100.0 * buys_b[seg] / total, 2)
        seg_winner = "a" if pct_a > pct_b else \
            "b" if pct_b > pct_a else "tie"
        seg_wins[seg_winner] += 1
        segments[seg] = {
            "personas": total,
            "buy_pct_a": pct_a,
            "buy_pct_b": pct_b,
            "margin_pp_b_minus_a": round(pct_b - pct_a, 2),
            "winner": seg_winner,
        }

    # Per-language wins/losses (v1.3.0 additive slice). Language
    # is not a scoring input; see simulate.language_slice_note.
    by_language = {}
    language_wins = {"a": 0, "b": 0, "tie": 0}
    for language in sorted(result_a["by_language"]):
        la = result_a["by_language"][language]
        lb = result_b["by_language"][language]
        lang_winner = "a" if la["buy_pct"] > lb["buy_pct"] else \
            "b" if lb["buy_pct"] > la["buy_pct"] else "tie"
        language_wins[lang_winner] += 1
        by_language[language] = {
            "personas": la["personas"],
            "share_pct": la["share_pct"],
            "buy_pct_a": la["buy_pct"],
            "buy_pct_b": lb["buy_pct"],
            "margin_pp_b_minus_a": round(
                lb["buy_pct"] - la["buy_pct"], 2),
            "winner": lang_winner,
        }

    # Objection differences (non-buyer counts, B minus A).
    obj_a, obj_b = _objection_map(result_a), _objection_map(result_b)
    objection_differences = [
        {"objection": name,
         "personas_a": obj_a.get(name, 0),
         "personas_b": obj_b.get(name, 0),
         "difference_b_minus_a": obj_b.get(name, 0) - obj_a.get(name, 0)}
        for name in sorted(set(obj_a) | set(obj_b))]

    # Price / demand trade-off. The revenue proxy is buy count x
    # price over the 10,000 personas: a relative index for comparing
    # variants, explicitly NOT a sales forecast.
    def proxy(demand, offer):
        return round(demand["buy"] * offer["price_inr"], 2)

    price_a, price_b = offer_a["price_inr"], offer_b["price_inr"]
    tradeoff = {
        "price_inr_a": price_a,
        "price_inr_b": price_b,
        "price_difference_inr_b_minus_a": round(price_b - price_a, 2),
        "price_difference_pct_b_vs_a": round(
            100.0 * (price_b - price_a) / price_a, 2),
        "buy_pct_a": da["buy_pct"],
        "buy_pct_b": db["buy_pct"],
        "buy_margin_pp_b_minus_a": round(
            db["buy_pct"] - da["buy_pct"], 2),
        "revenue_proxy_inr_a": proxy(da, offer_a),
        "revenue_proxy_inr_b": proxy(db, offer_b),
        "revenue_proxy_note": (
            "buy personas x price, a relative variant index over "
            "10,000 synthetic personas — not a sales forecast"),
    }

    if winner == "tie":
        headline = (
            "Tie: neither offer beats the other on buy %, mean "
            "score, or maybe %. Change something that matters "
            "(price, channel, claims, target) and compare again.")
    else:
        win, lose = (result_a, result_b) if winner == "a" \
            else (result_b, result_a)
        headline = (
            f"Offer {winner.upper()} wins: "
            f"{win['offer']['product_name']} at "
            f"₹{win['offer']['price_inr']:,.0f} gets "
            f"{win['demand']['buy_pct']}% buy vs "
            f"{lose['demand']['buy_pct']}% for offer "
            f"{'B' if winner == 'a' else 'A'} "
            f"({abs(round(db['buy_pct'] - da['buy_pct'], 2))} "
            f"percentage points). Directional signal only — "
            f"validate the winner with real customers.")

    result = {
        "personas": len(roster),
        "winner": winner,
        "winner_rule": WINNER_RULE,
        "margin_buy_pp": abs(round(db["buy_pct"] - da["buy_pct"], 2)),
        "margin_mean_score": abs(round(
            db["mean_score"] - da["mean_score"], 2)),
        "headline": headline,
        "offer_a": {
            "offer": offer_a,
            "offer_hash": result_a["offer_hash"],
            "result_hash": result_a["result_hash"],
            "demand": da,
            "verdict": result_a["captain650_verdict"]["code"],
            "top_objections": result_a["top_objections"],
        },
        "offer_b": {
            "offer": offer_b,
            "offer_hash": result_b["offer_hash"],
            "result_hash": result_b["result_hash"],
            "demand": db,
            "verdict": result_b["captain650_verdict"]["code"],
            "top_objections": result_b["top_objections"],
        },
        "segment_wins": seg_wins,
        "by_segment": segments,
        "language_wins": language_wins,
        "by_language": by_language,
        "price_demand_tradeoff": tradeoff,
        "objection_differences": objection_differences,
        "honest_scope": (
            "Deterministic rule-based personas, not real customers "
            "and not LLMs. Directional pre-test only; validate the "
            "winner with real customers before major spend."),
    }
    result["compare_hash"] = sha256_text(canonical(
        {k: v for k, v in result.items()
         if k != "compare_hash" and k not in HASH_EXCLUDED_KEYS}))
    return result
