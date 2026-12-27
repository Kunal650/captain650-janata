"""Free sample of the paid Janata Test report.

The sample product is FICTIONAL and is labelled as such in every
section of every rendering. The numbers, however, are real output of
the deterministic simulation: anyone can regenerate this report with
`python3 -m janata650 sample-report` and must get the identical
result hash and report hash. That reproducibility is the sales pitch —
no fake customers, no fake sales, no accuracy claims.
"""
import html
import os

from . import __version__
from .earning import catalogue
from .personas import canonical, generate_roster, roster_hash, sha256_text
from .simulate import (VERDICT_LAUNCH_BUY_PCT,
                       VERDICT_TEST_PRICE_BUY_PCT, run_simulation)

FICTIONAL_LABEL = ("FREE SAMPLE — FICTIONAL PRODUCT. This brand does "
                   "not exist and no customer paid for this report.")

# Invented for this sample only. Any resemblance to a real product is
# coincidence; the point is to show the report format, not a brand.
SAMPLE_OFFER = {
    "product_name": "Fictional: Peri-Peri Roasted Makhana (pack of 4)",
    "category": "food_beverage",
    "price_inr": 249,
    "channel": "quick_commerce",
    "claims": ["natural_ingredients", "made_in_india", "discount",
               "free_delivery"],
    "target_segment": None,
}

# What-if variants shown in the sample. The paid Janata Test runs up
# to 3 variants of *your* offer; the sample shows the same mechanics.
SAMPLE_VARIANTS = [
    ("Lower price ₹199", {"price_inr": 199}),
    ("Higher price ₹299", {"price_inr": 299}),
    ("Local store instead of quick commerce",
     {"channel": "local_store"}),
    ("Add trial-pack + COD claims",
     {"claims": ["natural_ingredients", "made_in_india", "discount",
                 "free_delivery", "trial_pack", "cod"]}),
    ("Target young parents", {"target_segment": "young_parent"}),
]

OBJECTION_ADVICE = {
    "price_too_high": "Test a lower price point or a smaller trial "
                      "pack before committing to this MRP.",
    "low_category_interest": "The category itself is the wall for "
                             "these personas; sharper positioning or "
                             "a different segment matters more than "
                             "discounts.",
    "channel_mismatch": "These personas do not shop where you plan "
                        "to sell; test the channel they prefer.",
    "missing_trust_signal": "Add the trust signals these personas "
                            "look for (e.g. COD, trial pack, easy "
                            "returns) to the listing and pack.",
    "not_for_my_segment": "Positioning is aimed at someone else; "
                          "either retarget or rewrite the pitch.",
}


def price_recommendation(result: dict) -> dict:
    """Mechanical price logic from the WTP curve. No vibes.

    demand_index = buy_pct x price / 100: a relative index of revenue
    per 100 personas exposed, useful only for comparing price points
    inside this simulation — never a sales forecast.
    """
    curve = []
    for point in result["willingness_to_pay_curve"]:
        curve.append({
            "price_inr": point["price_inr"],
            "multiplier": point["multiplier"],
            "buy_pct": point["buy_pct"],
            "demand_index": round(point["buy_pct"]
                                  * point["price_inr"] / 100.0, 2),
        })
    current_price = result["offer"]["price_inr"]
    current_buy = result["demand"]["buy_pct"]
    best = max(curve, key=lambda c: c["demand_index"])
    launch_prices = [c for c in curve
                     if c["buy_pct"] >= VERDICT_LAUNCH_BUY_PCT]
    test_prices = [c for c in curve
                   if c["buy_pct"] >= VERDICT_TEST_PRICE_BUY_PCT]
    if current_buy >= VERDICT_LAUNCH_BUY_PCT:
        advice = (f"Buy signal at ₹{current_price:,.0f} already clears "
                  f"the {VERDICT_LAUNCH_BUY_PCT:.0f}% launch threshold. "
                  "Pilot at this price with real customers, and test "
                  "one step higher — the curve shows where demand "
                  "starts to fall.")
    elif launch_prices:
        top = max(launch_prices, key=lambda c: c["price_inr"])
        advice = (f"At ₹{current_price:,.0f} the buy signal is below "
                  f"the launch threshold, but ₹{top['price_inr']:,.0f} "
                  f"reaches {top['buy_pct']}% buy. Test that price "
                  "first; only raise it after a real pilot sells.")
    elif current_buy >= VERDICT_TEST_PRICE_BUY_PCT:
        half = curve[0]
        step_up = next((c for c in curve
                        if c["price_inr"] > current_price), None)
        advice = (f"Buy signal at ₹{current_price:,.0f} "
                  f"({current_buy}%) sits in the test-price band. "
                  f"Even halving the price to "
                  f"₹{half['price_inr']:,.0f} only reaches "
                  f"{half['buy_pct']}% buy — still below the "
                  f"{VERDICT_LAUNCH_BUY_PCT:.0f}% launch threshold — "
                  "so price is not the main blocker; the top "
                  "objections are. Do not cut price blindly. A paid "
                  "test should compare the current price against "
                  + (f"₹{step_up['price_inr']:,.0f} "
                     f"({step_up['buy_pct']}% buy) and a "
                     if step_up else "a ")
                  + "trust-signal variant, then pilot the winner "
                  "with real customers.")
    elif best["price_inr"] < current_price:
        advice = (f"No tested price clears the launch threshold. The "
                  f"demand index peaks at ₹{best['price_inr']:,.0f} "
                  f"({best['buy_pct']}% buy) rather than the current "
                  f"₹{current_price:,.0f} ({current_buy}% buy), so a "
                  "paid test should compare those two prices head to "
                  "head before any stock is ordered.")
    else:
        advice = (f"No tested price clears the launch threshold and "
                  f"cutting price does not improve the demand index. "
                  "Keep the price and fix the top objections / "
                  "channel / segment first.")
    return {
        "curve": curve,
        "current_price_inr": current_price,
        "current_buy_pct": current_buy,
        "best_demand_index_price_inr": best["price_inr"],
        "best_demand_index": best["demand_index"],
        "highest_price_at_launch_threshold_inr": (
            max((c["price_inr"] for c in launch_prices), default=None)),
        "highest_price_at_test_price_threshold_inr": (
            max((c["price_inr"] for c in test_prices), default=None)),
        "advice": advice,
        "logic": ("demand_index = buy_pct x price / 100, compared "
                  "across the 8 simulated price points; thresholds "
                  f"launch >= {VERDICT_LAUNCH_BUY_PCT:.0f}% buy, "
                  f"test-price >= {VERDICT_TEST_PRICE_BUY_PCT:.0f}% "
                  "buy. The index mechanically rises whenever buy % "
                  "falls slower than price rises, so never maximise "
                  "it blindly — the verdict thresholds and objection "
                  "mix govern the recommendation. Relative index "
                  "only — not a sales forecast."),
    }


def build_sample_report(seed: int = 650) -> dict:
    """Run the fictional sample offer + variants. Deterministic."""
    roster = generate_roster(seed)
    result = run_simulation(roster, SAMPLE_OFFER)
    variants = []
    for label, change in SAMPLE_VARIANTS:
        offer = dict(SAMPLE_OFFER, **change)
        r = run_simulation(roster, offer)
        variants.append({
            "label": label,
            "buy_pct": r["demand"]["buy_pct"],
            "maybe_pct": r["demand"]["maybe_pct"],
            "no_pct": r["demand"]["no_pct"],
            "verdict": r["captain650_verdict"]["code"],
            "result_hash": r["result_hash"],
        })
    packs = catalogue()
    report = {
        "report_kind": "free_sample_of_paid_janata_test",
        "fictional": True,
        "label": FICTIONAL_LABEL,
        "version": __version__,
        "seed": seed,
        "personas": len(roster),
        "roster_hash": roster_hash(roster),
        "offer": result["offer"],
        "offer_hash": result["offer_hash"],
        "result_hash": result["result_hash"],
        "demand": result["demand"],
        "verdict": result["captain650_verdict"],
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
        "variants": variants,
        "what_the_paid_report_adds": [
            "Your real offer (the sample product is fictional), up to "
            "3 variants in the Janata Test, 10 in the Launch Pack",
            "Variant design with Captain650: price, channel, claims, "
            "and target-segment combinations chosen for your decision",
            "Written interpretation of objections and segment winners "
            "for your category, not a generic template",
            "Language-slice reading: which preferred-language and "
            "city-tier x language pockets respond first, so pilot "
            "city and copy language are chosen on numbers, not "
            "guesswork (sample section 5 shows the format)",
            "A concrete next-step plan: what to pilot, at what price, "
            "in which segment/channel, and what result would change "
            "the verdict",
            "48-hour turnaround (Janata Test), result hashes you can "
            "verify yourself with the free open-source CLI",
        ],
        "paid_packs": {
            k: {"name": packs[k]["name"],
                "price_inr": packs[k]["price_inr"],
                "price_usd": packs[k]["price_usd"],
                "turnaround": packs[k]["turnaround"]}
            for k in ("janata_test", "launch_pack", "scale_retainer")},
        "honest_limitations": [
            "Personas are deterministic, rule-based synthetic "
            "archetypes — not 10,000 LLMs and not real people.",
            "This is a directional pre-test to catch obvious price, "
            "channel, and positioning mistakes cheaply. It does not "
            "replace real customer research and makes no accuracy "
            "or sales-prediction claim.",
            "Archetype affinities are published judgement calls, "
            "open to cited correction; they are not fitted to any "
            "brand's sales data.",
            "Public revenue is ₹0 / $0 so far. This sample exists "
            "because no customer has paid yet — that is stated, "
            "not hidden.",
        ],
        "reproduce": "python3 -m janata650 sample-report",
    }
    report["report_hash"] = sha256_text(canonical(report))
    return report


def _inr(value) -> str:
    return f"₹{value:,.0f}"


def render_markdown(report: dict) -> str:
    d = report["demand"]
    v = report["verdict"]
    rec = report["price_recommendation"]
    label = f"> **{FICTIONAL_LABEL}**"
    lines = [
        "# Captain650 Janata — Free Sample Report",
        "",
        label,
        "",
        f"Sample of the paid **Janata Test** "
        f"({_inr(report['paid_packs']['janata_test']['price_inr'])} / "
        f"${report['paid_packs']['janata_test']['price_usd']}, "
        f"{report['paid_packs']['janata_test']['turnaround']}). "
        f"Generated by `{report['reproduce']}` — regenerate it and "
        "every hash below must match.",
        "",
        f"- Version: {report['version']} · Seed: {report['seed']} · "
        f"Personas: {report['personas']:,}",
        f"- Roster hash: `{report['roster_hash']}`",
        f"- Offer hash: `{report['offer_hash']}`",
        f"- Result hash: `{report['result_hash']}`",
        f"- Report hash: `{report['report_hash']}`",
        "",
        "## 1. The fictional offer",
        "",
        label,
        "",
        f"- Product: {report['offer']['product_name']}",
        f"- Category: {report['offer']['category']} · "
        f"Price: {_inr(report['offer']['price_inr'])} · "
        f"Channel: {report['offer']['channel']}",
        f"- Claims: {', '.join(report['offer']['claims'])}",
        "",
        "## 2. Verdict",
        "",
        label,
        "",
        f"**Captain650 verdict: {v['code']}** — {v['text']}",
        "",
        f"Thresholds (mechanical, published): launch if buy ≥ "
        f"{v['thresholds']['launch_buy_pct_gte']:.0f}%, test-price if "
        f"buy ≥ {v['thresholds']['test_price_buy_pct_gte']:.0f}%, "
        "else rework.",
        "",
        "## 3. Demand",
        "",
        label,
        "",
        f"| Buy | Maybe | No | Mean score |",
        f"|---|---|---|---|",
        f"| {d['buy_pct']}% ({d['buy']:,}) | {d['maybe_pct']}% "
        f"({d['maybe']:,}) | {d['no_pct']}% ({d['no']:,}) | "
        f"{d['mean_score']} / 100 |",
        "",
        "## 4. Willingness-to-pay curve + price recommendation",
        "",
        label,
        "",
        "| Price | Buy % | Demand index |",
        "|---|---|---|",
    ]
    for c in rec["curve"]:
        marker = " ← current" if c["price_inr"] == \
            rec["current_price_inr"] else ""
        lines.append(f"| {_inr(c['price_inr'])}{marker} | "
                     f"{c['buy_pct']}% | {c['demand_index']} |")
    lines += [
        "",
        f"**Recommendation:** {rec['advice']}",
        "",
        f"Logic: {rec['logic']}",
        "",
        "## 5. Segment winners and losers",
        "",
        label,
        "",
        "Best segments by buy %:",
        "",
        "| Segment | Personas | Buy % | Maybe % | No % |",
        "|---|---|---|---|---|",
    ]
    for s in report["best_segments"]:
        lines.append(f"| {s['segment']} | {s['personas']:,} | "
                     f"{s['buy_pct']}% | {s['maybe_pct']}% | "
                     f"{s['no_pct']}% |")
    lines += ["", "Weakest segments by buy %:", "",
              "| Segment | Personas | Buy % | Maybe % | No % |",
              "|---|---|---|---|---|"]
    for s in report["worst_segments"]:
        lines.append(f"| {s['segment']} | {s['personas']:,} | "
                     f"{s['buy_pct']}% | {s['maybe_pct']}% | "
                     f"{s['no_pct']}% |")
    lines += ["", "By city tier:", "",
              "| City tier | Personas | Buy % | Maybe % | No % |",
              "|---|---|---|---|---|"]
    for tier, s in report["by_city_tier"].items():
        lines.append(f"| {tier} | {s['personas']:,} | {s['buy_pct']}% "
                     f"| {s['maybe_pct']}% | {s['no_pct']}% |")
    lines += ["", "By preferred language (v1.3.0 language slice):",
              "",
              "| Language | Personas | Share % | Buy % | Maybe % | "
              "No % |",
              "|---|---|---|---|---|---|"]
    for language, s in sorted(
            report["by_language"].items(),
            key=lambda kv: -kv[1]["buy_pct"]):
        lines.append(f"| {language} | {s['personas']:,} | "
                     f"{s['share_pct']}% | {s['buy_pct']}% | "
                     f"{s['maybe_pct']}% | {s['no_pct']}% |")
    lines += ["", "Top city-tier x language cells by buy % "
              "(cells under 50 personas are not ranked):", "",
              "| City tier | Language | Personas | Buy % | "
              "Maybe % | No % |",
              "|---|---|---|---|---|---|"]
    for c in report["top_tier_language_cells"]:
        lines.append(f"| {c['city_tier']} | {c['language']} | "
                     f"{c['personas']:,} | {c['buy_pct']}% | "
                     f"{c['maybe_pct']}% | {c['no_pct']}% |")
    lines += ["", f"Honest note: {report['language_slice_note']}"]
    lines += [
        "",
        "## 6. Top objections (why non-buyers hold back)",
        "",
        label,
        "",
        "| Objection | Personas | % of non-buyers | What to do |",
        "|---|---|---|---|",
    ]
    for o in report["top_objections"]:
        lines.append(f"| {o['objection']} | {o['personas']:,} | "
                     f"{o['pct_of_non_buyers']}% | {o['advice']} |")
    lines += [
        "",
        "## 7. What-if variants",
        "",
        label,
        "",
        "| Variant | Buy % | Maybe % | No % | Verdict |",
        "|---|---|---|---|---|",
    ]
    for var in report["variants"]:
        lines.append(f"| {var['label']} | {var['buy_pct']}% | "
                     f"{var['maybe_pct']}% | {var['no_pct']}% | "
                     f"{var['verdict']} |")
    lines += [
        "",
        "Each variant is a full re-run of all 10,000 personas; its "
        "result hash is in the machine-readable report data "
        "(`build_sample_report()` in `janata650/report.py`).",
        "",
        "## 8. What the paid report adds",
        "",
        label,
        "",
    ]
    lines += [f"- {item}"
              for item in report["what_the_paid_report_adds"]]
    lines += ["", "| Pack | India | Global | Turnaround |",
              "|---|---|---|---|"]
    for pack in report["paid_packs"].values():
        lines.append(f"| {pack['name']} | {_inr(pack['price_inr'])} | "
                     f"${pack['price_usd']} | {pack['turnaround']} |")
    lines += [
        "",
        "How to order: open an issue on the GitHub repository "
        "(`Kunal650/captain650-janata`) with your offer, or run "
        "`python3 -m janata650 quote --pack janata_test` for a "
        "verifiable quote. No payment integration and no fake "
        "checkout — payment is arranged directly and recorded in "
        "the public revenue ledger.",
        "",
        "## 9. Honest limitations",
        "",
        label,
        "",
    ]
    lines += [f"- {item}" for item in report["honest_limitations"]]
    lines += [
        "",
        "---",
        "",
        label,
        "",
        f"Reproduce this exact report: `{report['reproduce']}` · "
        f"Result hash `{report['result_hash']}` · "
        f"Report hash `{report['report_hash']}`",
        "",
    ]
    return "\n".join(lines)


def render_html(report: dict) -> str:
    d = report["demand"]
    v = report["verdict"]
    rec = report["price_recommendation"]
    e = html.escape
    banner = f'<p class="banner">{e(FICTIONAL_LABEL)}</p>'

    def table(headers, rows):
        head = "".join(f"<th>{e(h)}</th>" for h in headers)
        body = "".join(
            "<tr>" + "".join(f"<td>{e(str(c))}</td>" for c in row)
            + "</tr>" for row in rows)
        return f"<table><tr>{head}</tr>{body}</table>"

    curve_rows = [
        (f"{_inr(c['price_inr'])}"
         + (" ← current" if c["price_inr"] == rec["current_price_inr"]
            else ""),
         f"{c['buy_pct']}%", c["demand_index"])
        for c in rec["curve"]]
    seg_rows = lambda segs: [
        (s["segment"], f"{s['personas']:,}", f"{s['buy_pct']}%",
         f"{s['maybe_pct']}%", f"{s['no_pct']}%") for s in segs]
    language_rows = [
        (language, f"{s['personas']:,}", f"{s['share_pct']}%",
         f"{s['buy_pct']}%", f"{s['maybe_pct']}%", f"{s['no_pct']}%")
        for language, s in sorted(
            report["by_language"].items(),
            key=lambda kv: -kv[1]["buy_pct"])]
    cell_rows = [
        (c["city_tier"], c["language"], f"{c['personas']:,}",
         f"{c['buy_pct']}%", f"{c['maybe_pct']}%", f"{c['no_pct']}%")
        for c in report["top_tier_language_cells"]]
    tier_rows = [
        (tier, f"{s['personas']:,}", f"{s['buy_pct']}%",
         f"{s['maybe_pct']}%", f"{s['no_pct']}%")
        for tier, s in report["by_city_tier"].items()]
    objection_rows = [
        (o["objection"], f"{o['personas']:,}",
         f"{o['pct_of_non_buyers']}%", o["advice"])
        for o in report["top_objections"]]
    variant_rows = [
        (var["label"], f"{var['buy_pct']}%", f"{var['maybe_pct']}%",
         f"{var['no_pct']}%", var["verdict"])
        for var in report["variants"]]
    pack_rows = [
        (p["name"], _inr(p["price_inr"]), f"${p['price_usd']}",
         p["turnaround"]) for p in report["paid_packs"].values()]
    adds = "".join(f"<li>{e(i)}</li>"
                   for i in report["what_the_paid_report_adds"])
    limits = "".join(f"<li>{e(i)}</li>"
                     for i in report["honest_limitations"])
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Captain650 Janata — Free Sample Report (Fictional Product)</title>
<style>
body{{font-family:system-ui,sans-serif;margin:2rem auto;max-width:880px;
padding:0 1rem;line-height:1.55;color:#1a1a1a;background:#fffdf7}}
.banner{{background:#fff3cd;border:1px solid #e0c36a;border-radius:8px;
padding:.5rem .8rem;font-weight:600}}
.card{{background:#fff;border:1px solid #e5e0d0;border-radius:12px;
padding:1rem 1.2rem;margin:1rem 0}}
table{{border-collapse:collapse;margin:.6rem 0 1rem}}
td,th{{border:1px solid #ddd;padding:.35rem .7rem;text-align:left}}
.big{{font-size:1.5rem;font-weight:700}} code{{word-break:break-all}}
</style></head><body>
<h1>Captain650 Janata — Free Sample Report</h1>
{banner}
<p>Sample of the paid <strong>Janata Test</strong>
({_inr(report['paid_packs']['janata_test']['price_inr'])} /
${report['paid_packs']['janata_test']['price_usd']},
{e(report['paid_packs']['janata_test']['turnaround'])}).
10,000 synthetic Indian customer personas voted on a fictional offer.
Regenerate with <code>{e(report['reproduce'])}</code> — every hash
must match.</p>
<p>Version {e(report['version'])} · Seed {report['seed']} ·
Personas {report['personas']:,}<br>
Roster hash: <code>{report['roster_hash']}</code><br>
Result hash: <code>{report['result_hash']}</code><br>
Report hash: <code>{report['report_hash']}</code></p>

<div class="card"><h2>1. The fictional offer</h2>{banner}
<p><strong>{e(report['offer']['product_name'])}</strong> —
{_inr(report['offer']['price_inr'])},
{e(report['offer']['category'])}, {e(report['offer']['channel'])}<br>
Claims: {e(', '.join(report['offer']['claims']))}</p></div>

<div class="card"><h2>2. Verdict</h2>{banner}
<p class="big">{e(v['code'])}</p><p>{e(v['text'])}</p>
<p>Thresholds (mechanical, published): launch if buy ≥
{v['thresholds']['launch_buy_pct_gte']:.0f}%, test-price if buy ≥
{v['thresholds']['test_price_buy_pct_gte']:.0f}%, else rework.</p></div>

<div class="card"><h2>3. Demand</h2>{banner}
<p class="big">Buy {d['buy_pct']}% · Maybe {d['maybe_pct']}% ·
No {d['no_pct']}%</p>
<p>{d['buy']:,} buy / {d['maybe']:,} maybe / {d['no']:,} no ·
mean score {d['mean_score']} / 100</p></div>

<div class="card"><h2>4. Willingness-to-pay curve + price
recommendation</h2>{banner}
{table(["Price", "Buy %", "Demand index"], curve_rows)}
<p><strong>Recommendation:</strong> {e(rec['advice'])}</p>
<p>Logic: {e(rec['logic'])}</p></div>

<div class="card"><h2>5. Segment winners and losers</h2>{banner}
<h3>Best segments</h3>
{table(["Segment", "Personas", "Buy %", "Maybe %", "No %"],
       seg_rows(report['best_segments']))}
<h3>Weakest segments</h3>
{table(["Segment", "Personas", "Buy %", "Maybe %", "No %"],
       seg_rows(report['worst_segments']))}
<h3>By city tier</h3>
{table(["City tier", "Personas", "Buy %", "Maybe %", "No %"],
       tier_rows)}
<h3>By preferred language (v1.3.0 language slice)</h3>
{table(["Language", "Personas", "Share %", "Buy %", "Maybe %",
        "No %"], language_rows)}
<h3>Top city-tier x language cells by buy %</h3>
<p>Cells under 50 personas are not ranked.</p>
{table(["City tier", "Language", "Personas", "Buy %", "Maybe %",
        "No %"], cell_rows)}
<p>Honest note: {e(report['language_slice_note'])}</p></div>

<div class="card"><h2>6. Top objections</h2>{banner}
{table(["Objection", "Personas", "% of non-buyers", "What to do"],
       objection_rows)}</div>

<div class="card"><h2>7. What-if variants</h2>{banner}
{table(["Variant", "Buy %", "Maybe %", "No %", "Verdict"],
       variant_rows)}</div>

<div class="card"><h2>8. What the paid report adds</h2>{banner}
<ul>{adds}</ul>
{table(["Pack", "India", "Global", "Turnaround"], pack_rows)}
<p>How to order: open an issue on the GitHub repository
(<code>Kunal650/captain650-janata</code>) with your offer, or run
<code>python3 -m janata650 quote --pack janata_test</code> for a
verifiable quote. No payment integration and no fake checkout —
payment is arranged directly and recorded in the public revenue
ledger.</p></div>

<div class="card"><h2>9. Honest limitations</h2>{banner}
<ul>{limits}</ul></div>

{banner}
<p>Reproduce: <code>{e(report['reproduce'])}</code> ·
Result hash <code>{report['result_hash']}</code> ·
Report hash <code>{report['report_hash']}</code></p>
</body></html>
"""


def write_sample_report(md_path: str = os.path.join(
        "docs", "SAMPLE_REPORT.md"),
        html_path: str = os.path.join("docs", "sample-report.html"),
        seed: int = 650) -> dict:
    report = build_sample_report(seed)
    for path, content in ((md_path, render_markdown(report)),
                          (html_path, render_html(report))):
        os.makedirs(os.path.dirname(os.path.abspath(path)),
                    exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(content)
    return {
        "fictional": True,
        "label": FICTIONAL_LABEL,
        "markdown": md_path,
        "html": html_path,
        "verdict": report["verdict"]["code"],
        "buy_pct": report["demand"]["buy_pct"],
        "maybe_pct": report["demand"]["maybe_pct"],
        "no_pct": report["demand"]["no_pct"],
        "offer_hash": report["offer_hash"],
        "result_hash": report["result_hash"],
        "report_hash": report["report_hash"],
    }
