"""Self-contained public dashboard generator (no external assets)."""
import html
import os

from .earning import catalogue, revenue_summary
from .ledger import DEFAULT_LEDGER, read_ledger, verify_chain
from .personas import generate_roster, roster_summary
from .simulate import run_simulation

DEMO_OFFER = {
    "product_name": "Masala Millet Snack Bar (pack of 6)",
    "category": "food_beverage",
    "price_inr": 299,
    "channel": "quick_commerce",
    "claims": ["natural_ingredients", "made_in_india", "discount",
               "free_delivery"],
    "target_segment": None,
}


def _rows(mapping):
    return "".join(f"<tr><td>{html.escape(str(k))}</td>"
                   f"<td>{html.escape(str(v))}</td></tr>"
                   for k, v in mapping.items())


def build_dashboard(seed: int = 650,
                    ledger_path: str = DEFAULT_LEDGER) -> str:
    roster = generate_roster(seed)
    summary = roster_summary(roster)
    sim = run_simulation(roster, DEMO_OFFER)
    chain = verify_chain(read_ledger(ledger_path))
    revenue = revenue_summary()
    d = sim["demand"]
    packs = "".join(
        f"<tr><td>{html.escape(p['name'])}</td>"
        f"<td>₹{p['price_inr']:,}</td><td>${p['price_usd']}</td>"
        f"<td>{html.escape(p['recurring'] or 'one-time')}</td></tr>"
        for p in catalogue().values())
    curve = "".join(
        f"<tr><td>₹{c['price_inr']:,.0f}</td><td>{c['buy_pct']}%</td></tr>"
        for c in sim["willingness_to_pay_curve"])
    objections = "".join(
        f"<tr><td>{html.escape(o['objection'])}</td>"
        f"<td>{o['personas']:,}</td></tr>"
        for o in sim["top_objections"])
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Captain650 Janata — Public Dashboard</title>
<style>
body{{font-family:system-ui,sans-serif;margin:2rem auto;max-width:880px;
padding:0 1rem;line-height:1.55;color:#1a1a1a;background:#fffdf7}}
h1{{margin-bottom:.2rem}} .sub{{color:#555}} table{{border-collapse:collapse;
margin:.6rem 0 1.4rem}} td,th{{border:1px solid #ddd;padding:.35rem .7rem;
text-align:left}} .card{{background:#fff;border:1px solid #e5e0d0;
border-radius:12px;padding:1rem 1.2rem;margin:1rem 0}}
.big{{font-size:1.6rem;font-weight:700}} code{{word-break:break-all}}
</style></head><body>
<h1>Captain650 Janata</h1>
<p class="sub">10,000 synthetic Indian customer personas vote with their
wallets before a founder spends on stock, ads, or a survey.
Captain650 is boss: Captain650 → 10 department heads → 100 mohalla
captains → 10,000 personas. Open source, fully transparent.</p>
<p><strong>Honest scope:</strong> deterministic rule-based personas —
not 10,000 LLMs, not real customers. A directional pre-test only;
it does not replace real customer research.</p>

<div class="card"><h2>The Janata</h2>
<p class="big">{summary['total_personas']:,} personas · {summary['mohallas']}
mohallas · {summary['department_heads']} department heads</p>
<p>Roster hash (seed {seed}): <code>{summary['roster_hash']}</code></p>
<table><tr><th>City tier</th><th>Personas</th></tr>
{_rows(summary['by_city_tier'])}</table>
<table><tr><th>Preferred language</th><th>Personas</th></tr>
{_rows(summary['by_language'])}</table></div>

<div class="card"><h2>Example market test</h2>
<p><strong>{html.escape(sim['offer']['product_name'])}</strong> —
₹{sim['offer']['price_inr']:,.0f}, {html.escape(sim['offer']['channel'])}</p>
<p class="big">Buy {d['buy_pct']}% · Maybe {d['maybe_pct']}% ·
No {d['no_pct']}%</p>
<p>Captain650 verdict: <strong>
{html.escape(sim['captain650_verdict']['code'])}</strong> —
{html.escape(sim['captain650_verdict']['text'])}</p>
<p>Result hash: <code>{sim['result_hash']}</code></p>
<h3>Willingness-to-pay curve</h3>
<table><tr><th>Price</th><th>Buy %</th></tr>{curve}</table>
<h3>Top objections</h3>
<table><tr><th>Objection</th><th>Personas</th></tr>{objections}</table>
</div>

<div class="card"><h2>Pricing (open-source core is free)</h2>
<table><tr><th>Pack</th><th>India</th><th>Global</th><th>Billing</th></tr>
{packs}</table>
<p>Public revenue so far: <strong>₹{revenue['revenue_inr']:,}</strong> /
<strong>${revenue['revenue_usd']:,}</strong> from
{revenue['paid_orders']} paid orders. Zero means zero — no fake sales.</p>
</div>

<div class="card"><h2>Transparency ledger</h2>
<p>Entries: {chain['entries']} · Chain valid: {chain['ok']} ·
Head hash: <code>{chain.get('head_hash', 'n/a')}</code></p>
<p>Verify it yourself: <code>python3 -m janata650 verify</code></p>
</div>
</body></html>
"""


def write_dashboard(path: str = os.path.join("docs", "index.html"),
                    seed: int = 650,
                    ledger_path: str = DEFAULT_LEDGER) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(build_dashboard(seed, ledger_path))
    return path
