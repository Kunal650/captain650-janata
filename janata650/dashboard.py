"""Self-contained public dashboard generator (no external assets)."""
import html
import os

from .copy import generate_copy
from .earning import catalogue, revenue_summary
from .explore import explore_offer
from .ledger import DEFAULT_LEDGER, read_ledger, verify_chain
from .personas import generate_roster, roster_summary
from .report import SAMPLE_OFFER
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
        f"<tr><td><strong>{html.escape(p['name'])}</strong><br>"
        + "<br>".join("· " + html.escape(i) for i in p["includes"])
        + f"</td><td>₹{p['price_inr']:,}</td><td>${p['price_usd']}</td>"
        f"<td>{html.escape(p['recurring'] or 'one-time')}<br>"
        f"{html.escape(p['turnaround'])}</td></tr>"
        for p in catalogue().values())
    curve = "".join(
        f"<tr><td>₹{c['price_inr']:,.0f}</td><td>{c['buy_pct']}%</td></tr>"
        for c in sim["willingness_to_pay_curve"])
    language_rows = "".join(
        f"<tr><td>{html.escape(language)}</td>"
        f"<td>{v['personas']:,}</td><td>{v['buy_pct']}%</td>"
        f"<td>{v['maybe_pct']}%</td><td>{v['no_pct']}%</td></tr>"
        for language, v in sorted(
            sim["by_language"].items(),
            key=lambda kv: -kv[1]["buy_pct"]))
    top_cell = sim["top_tier_language_cells"][0]
    objections = "".join(
        f"<tr><td>{html.escape(o['objection'])}</td>"
        f"<td>{o['personas']:,}</td></tr>"
        for o in sim["top_objections"])
    explore = explore_offer(roster, SAMPLE_OFFER)
    explore_by_id = {v["variant_id"]: v
                     for v in explore["variants"]}
    explore_rows = "".join(
        f"<tr><td>{html.escape(explore_by_id[vid]['label'])}</td>"
        f"<td>{explore_by_id[vid]['demand']['buy_pct']}%</td>"
        f"<td>{explore_by_id[vid]['buy_delta_pp_vs_base']:+.2f} pp</td>"
        f"<td>₹{explore_by_id[vid]['revenue_proxy_inr']:,.0f}</td></tr>"
        for vid in explore["ranking_by_buy"][:5])
    explore_base = explore["variants"][0]
    explore_best = explore["best_variant"]
    explore_proxy = explore["best_by_revenue_proxy"]
    copy = generate_copy(roster, SAMPLE_OFFER, explore=explore)
    copy_rows = "".join(
        f"<tr><td>{html.escape(a['objection'])}<br>"
        f"{a['personas']:,} personas "
        f"({a['pct_of_non_buyers']}% of non-buyers)</td>"
        f"<td>{html.escape(a['headline_angle'])}<br>"
        f"<em>{html.escape(a['hinglish_line'])}</em></td>"
        f"<td>{html.escape(a['honesty_guardrail'])}</td></tr>"
        for a in copy["angles"])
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
<h3>Demand by preferred language (v1.3.0)</h3>
<table><tr><th>Language</th><th>Personas</th><th>Buy %</th>
<th>Maybe %</th><th>No %</th></tr>{language_rows}</table>
<p>Strongest city-tier x language cell:
<strong>{html.escape(top_cell['city_tier'])} /
{html.escape(top_cell['language'])}</strong> —
{top_cell['buy_pct']}% buy ({top_cell['personas']:,} personas).
{html.escape(sim['language_slice_note'])}</p>
<h3>Top objections</h3>
<table><tr><th>Objection</th><th>Personas</th></tr>{objections}</table>
</div>

<div class="card"><h2>See exactly what a paid report looks like</h2>
<p>Read the <a href="sample-report.html">free sample report</a>
(also as <a href="SAMPLE_REPORT.md">Markdown</a>) — a full Janata
Test on a <strong>clearly labelled fictional product</strong>:
verdict, demand, willingness-to-pay curve, segment winners/losers,
top objections, what-if variants, and the price-recommendation
logic. Every number is reproducible:
<code>python3 -m janata650 sample-report</code> regenerates it with
the identical result hash. No customer has paid yet, and the sample
says so — that honesty is the product.</p>
</div>

<div class="card"><h2>Free scan, then A/B compare</h2>
<p>Start free: run the CLI yourself, or open a <strong>Free Demo
Scan</strong> issue on the GitHub repository (issue templates are in
<code>.github/ISSUE_TEMPLATE/</code>). Warning: GitHub issues are
<strong>public</strong> — never post anything private there; the
self-serve CLI is fully private, and paid reports can stay private.
Funnel details, turnaround, and what free includes vs paid:
<a href="FREE_SCAN.md">docs/FREE_SCAN.md</a>.</p>
<p>Choosing between variants is what the Launch Pack sells. The
<code>compare</code> command runs two offers on the same 10,000
personas and reports the winner with margin, per-segment
wins/losses, the price/demand trade-off, and objection differences:
<code>python3 -m janata650 compare --offer-a a.json --offer-b
b.json</code>. Example: the millet snack at ₹249 beats ₹299 on
demand (26.7% vs 24.93% buy) but loses the revenue proxy — which
matters depends on your margins. That judgement is the paid part.</p>
<p>Hinglish me samjho: <a href="FAQ_HINGLISH.md">buyer FAQ
(Hinglish)</a> — Janata kya hai, kya nahi hai, price kitna hai,
free scan aur order kaise hota hai, privacy ka sach. Plain
language, no sales talk.</p>
<p>How to check us against your own real data (rank order, not
absolute %), and the public calibration log — currently
<strong>zero entries</strong>, because empty is the truth:
<a href="CALIBRATION.md">docs/CALIBRATION.md</a>.</p>
</div>


<div class="card"><h2>Delivery readiness (v1.4.0)</h2>
<p>From intake to delivered report in hours, with no improvisation
about money or privacy. The <code>intake</code> command validates a
free-scan / paid-report intake and emits the delivery-ready report
(Markdown + JSON): verdict, demand, willingness-to-pay curve,
segment and language slices, objections, and hashes you can
recompute.</p>
<p><code>python3 -m janata650 intake --file intake.json
--md-out report.md --json-out report.json</code></p>
<p>Customer identity in an intake is stored only as a hash — raw
name, email, and phone never appear in the report or the public
ledger. SLA: free scan 3 working days best effort, Janata Test
48 hours, Launch Pack 4 days, retainer 24-hour priority. Payment
is manual and off-platform; revenue is recorded only when actually
paid. Full step-by-step: <a href="RUNBOOK.md">docs/RUNBOOK.md</a>
(validation, quote, payment confirmation, QA checklist, delivery,
refund/redo draft, calibration follow-up, escalation to
Captain650).</p>
</div>

<div class="card"><h2>What-if variant explorer (v1.6.0)</h2>
<p>"What should I change?" is the Launch Pack question, so the
<code>explore</code> command answers it mechanically: from one base
offer it generates every sensible single-lever variant — price
ladder (-30/-15/+15/+30%), channel alternatives, adding one
supported trust claim, target-segment variants — scores all of them
on the same 10,000 personas, and ranks them twice: by buy %
(demand) and by revenue proxy (buy personas x price), because the
two rankings routinely disagree.</p>
<p><code>python3 -m janata650 explore --offer
examples/offer_sample_makhana.json</code></p>
<p>On the <strong>fictional sample product</strong>
({html.escape(SAMPLE_OFFER['product_name'])},
₹{SAMPLE_OFFER['price_inr']:,.0f}, base
{explore_base['demand']['buy_pct']}% buy, verdict
{html.escape(explore_base['verdict'])}), {explore['variant_count']}
variants tested. Top 5 by buy %:</p>
<table><tr><th>Variant</th><th>Buy %</th><th>vs base</th>
<th>Revenue proxy</th></tr>{explore_rows}</table>
<p>Best single lever: <strong>{html.escape(explore_best['label'])}
</strong> — {explore_best['buy_pct']}% buy
({explore_best['buy_delta_pp_vs_base']:+.2f} pp), verdict
{html.escape(explore_best['verdict'])}. Best by revenue proxy:
<strong>{html.escape(explore_proxy['label'])}</strong> —
₹{explore_proxy['revenue_proxy_inr']:,.0f} proxy at
{explore_proxy['buy_pct']}% buy. Demand and revenue proxy pick
different winners; which matters depends on your margins — that
judgement is the paid Launch Pack. Explore hash:
<code>{explore['explore_hash']}</code></p>
<p><strong>{html.escape(explore['claim_warning'])}</strong></p>
<p>One lever at a time, on purpose: interactions are not explored
here (the sample report's trial-pack + COD <em>combination</em>
reaches the launch threshold; no single lever does). Test a
combination with <code>compare</code>. Revenue proxy is a relative
variant index, not a sales forecast.</p>
</div>

<div class="card"><h2>Objection-to-copy generator (v1.8.0)</h2>
<p>The Launch Pack sells objection-handling copy angles; the
<code>copy</code> command now generates them mechanically. It runs
the simulation, takes the top objections, weakest segments, and
best explore lever, and emits one deterministic angle per
objection: headline angle, proof/trust element to show,
channel-specific note, Hinglish variant line, and an explicit
honesty guardrail — what must be <strong>true</strong> before that
angle may be used.</p>
<p><code>python3 -m janata650 copy --offer
examples/offer_sample_makhana.json</code></p>
<p>On the <strong>fictional sample product</strong>
({html.escape(SAMPLE_OFFER['product_name'])},
₹{SAMPLE_OFFER['price_inr']:,.0f}), the angles are:</p>
<table><tr><th>Objection</th><th>Headline angle + Hinglish line</th>
<th>Honesty guardrail</th></tr>{copy_rows}</table>
<p>What it refuses to generate, listed in every output as
<code>banned_patterns</code> and machine-checked against every
generated copy field: invented testimonials or reviews, fake
urgency or scarcity (countdown timers, "only a few left"), medical
or financial outcome promises, and unprovable superlatives. A
suggested trust claim (for example COD or EMI) is only ever
suggested with its guardrail attached: say it only if you actually
offer it. Copy hash: <code>{copy['copy_hash']}</code></p>
<p>Angles are hypotheses from synthetic votes, in
synthetic-objection order — test them with real buyers before
scaling spend. The paid Launch Pack adds judgement: which angle to
lead with for your margins, channel, and segment.</p>
</div>

<div class="card"><h2>Benchmarks, exports &amp; API (v1.5.0)</h2>
<p>Measure us yourself:
<code>python3 -m janata650 benchmark</code> reports real measured
timings on your machine — roster generation, the full
10,000-persona simulation (90,000 persona scorings including the
willingness-to-pay curve), an A/B compare, and ledger
verification. Honest scope: those milliseconds are deterministic
coordination and rule-based scoring cost in pure Python,
<strong>not model inference</strong> — no LLMs run here. Timings
vary by machine, so they are never hashed or recorded in the
ledger; the hashes in the output are deterministic and must match
the ledger on any machine.</p>
<p>Take the aggregates with you:
<code>python3 -m janata650 export --format csv</code> (or
<code>json</code>) exports segment, language, archetype, city-tier,
income, channel, department, and mohalla tables plus mean category
affinity — <strong>aggregates only</strong>, no individual persona
rows, no persona ids, no personal data. Every count table sums to
exactly 10,000 and the export carries a deterministic
<code>export_hash</code> you can recompute. Counts describe the
generated roster, not real Indian consumers — do not cite them as
market statistics.</p>
<p>Building on Janata? <a href="API.md">docs/API.md</a> is the
stable contract for the 1.x line: every command, the JSON output
keys, the hash rules (including which derived slices are
hash-excluded and why), exit codes, and the versioning promise —
additive only in 1.x, breaking changes wait for 2.0 and are
announced in the open.</p>
</div>

<div class="card"><h2>Pricing (open-source core is free)</h2>
<p>The code, personas, and scoring are free forever. What is sold is
the done-for-you report: variant testing, interpretation, and
Captain650's judgement — with hashes you can verify yourself.</p>
<table><tr><th>Pack</th><th>India</th><th>Global</th>
<th>Billing / turnaround</th></tr>
{packs}</table>
<p>Public revenue so far: <strong>₹{revenue['revenue_inr']:,}</strong> /
<strong>${revenue['revenue_usd']:,}</strong> from
{revenue['paid_orders']} paid orders. Zero means zero — no fake sales.</p>
</div>

<div class="card"><h2>How to order</h2>
<ol>
<li>Try the free demo first:
<code>python3 -m janata650 demo</code>, then test your own offer with
<code>python3 -m janata650 test --name "..." --price 499 ...</code></li>
<li>Read the <a href="sample-report.html">free sample report</a> so
you know exactly what the paid report contains.</li>
<li>Get a verifiable quote:
<code>python3 -m janata650 quote --pack janata_test --currency INR</code></li>
<li>Open an issue on the GitHub repository
(<code>Kunal650/captain650-janata</code>) titled
"Janata Test order" with your offer details (product, category,
price, channel, claims) and the pack you want. Do not post anything
private — offer details only.</li>
<li>Payment is arranged directly (no payment integration, no fake
checkout on this page). When a real payment lands, the order is
recorded with your identity stored only as a hash, and public
revenue moves off zero in the open.</li>
<li>Your report arrives within the pack turnaround (Janata Test:
48 hours), with result hashes you can recompute with the free CLI.</li>
</ol>
<p>Outreach drafts and launch copy live in
<a href="OUTREACH.md">docs/OUTREACH.md</a> — drafts only, nothing is
sent automatically, ever.</p>
</div>

<div class="card"><h2>Live now (v1.7.0 truth update)</h2>
<p>This dashboard is live on GitHub Pages at
<strong>kunal650.github.io/captain650-janata</strong> (built from
the <code>docs/</code> folder on <code>main</code> — regenerate it
locally with <code>python3 -m janata650 dashboard</code> and
compare).</p>
<p>CI runs on GitHub: <code>.github/workflows/ci.yml</code>
executes the test suite plus ledger verification on push and pull
request. See the Actions tab at
<strong>github.com/Kunal650/captain650-janata/actions</strong> for
the latest run's actual result — we do not claim a green badge we
have not verified.</p>
<p>Launch announcement: <strong>issue #1</strong> on the repository
(free demo scans open). Free-scan intake is open via the Free Demo
Scan issue template — public issue, never post anything private;
the CLI is private and paid reports can stay private.</p>
<p>Not yet, said plainly: <strong>no customers yet, revenue
exactly ₹0 / $0, calibration log empty</strong>, Product Hunt
launch planned for Saturday 9 January 2027 (not done). Full
live-vs-not-yet status with a verification step for every claim:
<a href="LAUNCH_STATUS.md">docs/LAUNCH_STATUS.md</a>.</p>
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
