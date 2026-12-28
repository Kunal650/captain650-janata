# Captain650 Janata

**Before a founder or brand spends on stock, ads, or a ₹1.5 lakh survey,
10,000 synthetic Indian customer personas vote with their wallets.**

> **हिंदी में सारांश:** Captain650 Janata एक ओपन-सोर्स मार्केट-टेस्ट
> टूल है। इसमें 10,000 कृत्रिम (synthetic) भारतीय ग्राहक personas हैं —
> 100 मोहल्ले, हर मोहल्ले में 100 personas, और सबसे ऊपर बॉस Captain650।
> आप अपना product, price, channel और claims देते हैं; हर persona
> buy / maybe / no वोट देता है। नतीजे में demand %, price curve,
> segment और भाषा-वार (language-wise) breakdown, मुख्य आपत्तियाँ
> (objections) और Captain650 का verdict — launch / test-price /
> rework — मिलता है। ईमानदार सीमा: ये असली ग्राहक नहीं हैं और यह
> असली market research का विकल्प नहीं है; यह सिर्फ़ स्टॉक, विज्ञापन
> या बड़े सर्वे पर पैसा लगाने से पहले की एक सस्ती, पारदर्शी
> directional जाँच है। कोड हमेशा मुफ़्त है; paid report ₹2,999 से
> शुरू होती है और public revenue अभी ₹0 है। Hinglish में पूरी
> जानकारी: [docs/FAQ_HINGLISH.md](docs/FAQ_HINGLISH.md).

Captain650 is the boss of the whole operation:

```
Captain650 (boss)
└── 10 department heads
    └── 100 mohalla captains
        └── 10,000 customer personas  (100 per mohalla)
```

Give Janata an offer — product, category, price, channel, claims — and
every persona scores it: **buy / maybe / no**. You get demand %, a
willingness-to-pay curve, segment, mohalla, and preferred-language
breakdowns (plus top city-tier × language cells), the top
objections with counts, best/worst segments, and a Captain650 verdict
(**launch / test-price / rework**) with publicly stated thresholds.

Everything is open source, deterministic, and publicly verifiable:
same seed + same offer = identical result hash, every time, on any
machine. Every recorded run goes into a hash-chained public ledger.

## Honest scope (read this first)

- Personas are **deterministic, rule-based synthetic archetypes** —
  **not 10,000 LLMs** and not real people.
- This is a **directional pre-test** to catch obvious price, channel,
  and positioning mistakes cheaply. It **does not replace real
  customer research**, and no accuracy claim is made.
- No caste, religion, politics, or health attributes are modelled.
- Public revenue starts at **exactly zero**. No fake sales, customers,
  testimonials, or results — ever. See [TRANSPARENCY.md](TRANSPARENCY.md).

## Live now (v1.7.0 truth update)

- **Dashboard:** <https://kunal650.github.io/captain650-janata/>
  (GitHub Pages, built from `docs/` on `main`).
- **CI:** `.github/workflows/ci.yml` runs on GitHub — test suite +
  ledger verification on push and pull request. Check the
  [Actions tab](https://github.com/Kunal650/captain650-janata/actions)
  for the latest run's actual result; we do not claim a green badge
  we have not verified.
- **Launch announcement:**
  [issue #1](https://github.com/Kunal650/captain650-janata/issues/1)
  — free demo scans are open.
- **Free-scan intake:**
  [open a Free Demo Scan issue](https://github.com/Kunal650/captain650-janata/issues/new?template=free-scan.yml)
  (public issue — never post anything private; the CLI is private).
- **Not yet:** no customers, revenue exactly ₹0 / $0, calibration
  log empty, Product Hunt launch planned for Saturday 9 January
  2027 (not done). Full status with verification steps:
  [docs/LAUNCH_STATUS.md](docs/LAUNCH_STATUS.md).

## Quick start

Zero dependencies. Python 3.9+ standard library only. No network calls.

```bash
python3 -m janata650 demo                 # built-in example market test
python3 -m janata650 roster               # who the 10,000 personas are
python3 -m janata650 test --offer examples/offer_millet_snack.json
python3 -m janata650 test --name "My Product" --category fashion \
    --price 999 --channel online_marketplace \
    --claims cod,easy_returns,discount --target young_parent
python3 -m janata650 compare --offer-a examples/offer_millet_snack.json \
    --offer-b examples/offer_millet_snack_249.json --no-record
                                          # A/B compare (Launch Pack engine)
python3 -m janata650 explore --offer examples/offer_sample_makhana.json \
    --no-record                           # what-if variant explorer:
                                          # price/channel/claim/target
                                          # variants, ranked two ways
python3 -m janata650 copy --offer examples/offer_sample_makhana.json \
    --no-record                           # objection-to-copy angles
                                          # + honesty guardrails
python3 -m janata650 intake --file examples/intake_example.json --no-record
                                          # intake -> delivery report
                                          # (fictional example, labelled)
python3 -m janata650 verify               # recompute ledger + roster
python3 -m janata650 benchmark            # real measured timings
                                          # (scoring cost, not inference)
python3 -m janata650 export --format csv  # roster aggregates only
                                          # (segment/language/etc tables)
python3 -m janata650 sample-report        # free sample paid report
                                          # (fictional product, labelled)
python3 -m janata650 dashboard            # regenerate docs/index.html
python3 -m janata650 packs                # pricing catalogue
python3 -m janata650 quote --pack janata_test --currency INR
python3 -m janata650 revenue              # public revenue (starts at 0)
python3 -m unittest discover -s tests -v  # run the test suite
```

## How scoring works (fully transparent)

Each persona scores an offer 0–100 from five published components:

| Component | Max | What it measures |
|---|---|---|
| Category affinity | 40 | persona's affinity for the product category |
| Affordability | 30 | price vs. monthly income, scaled by price sensitivity |
| Channel match | 12 | offer channel = persona's preferred channel |
| Trust match | 12 | overlap of your claims with persona's trust drivers |
| Segment match | 6 | target segment matches the persona |

**Buy ≥ 65 · Maybe 45–64 · No < 45.**

Captain650 verdict thresholds (applied mechanically, no vibes):
**launch** if buy ≥ 35%, **test-price** if buy ≥ 20%, else **rework**.

Trust-driver claims you can use: `cod`, `free_delivery`, `warranty`,
`easy_returns`, `made_in_india`, `natural_ingredients`, `discount`,
`emi`, `quality_certified`, `local_language_support`,
`friend_recommendation`, `trial_pack`.

Categories: `food_beverage`, `beauty_personal_care`, `fashion`,
`electronics`, `home_kitchen`, `education`, `fintech`, `travel`,
`fitness`, `kids_family`. Channels: `online_marketplace`,
`quick_commerce`, `local_store`, `brand_website`, `social_commerce`,
`wholesale_market`.

## Example results (seed 650, reproducible)

| Offer | Price | Buy | Maybe | No | Verdict |
|---|---|---|---|---|---|
| Masala Millet Snack Bar (6) | ₹299 | 24.93% | 63.07% | 12.0% | test-price |
| Herbal Anti-Hairfall Shampoo | ₹449 | 13.11% | 62.44% | 24.45% | rework |
| True-Wireless Earbuds (target: students) | ₹1,499 | 7.54% | 42.16% | 50.3% | rework |

Run them yourself from `examples/` — the result hashes must match
`data/ledger.jsonl`. See [examples/README.md](examples/README.md).

## Pricing — the earning model

The open-source core is **free forever**. What is sold is the
done-for-you report: variant testing, interpretation, and
Captain650's judgement. India-first INR + global USD.

| Pack | India | Global | What you get |
|---|---|---|---|
| Free Demo Scan | ₹0 | $0 | 1 offer, demand %, objections, verdict (self-serve CLI) |
| Janata Test | ₹2,999 | $79 | up to 3 variants, WTP curve, segment breakdowns, written report, 48h |
| Launch Pack | ₹9,999 | $249 | up to 10 variants, targeting plan, objection copy angles, 1 re-test |
| Scale Retainer | ₹24,999/mo | $599/mo | up to 40 tests/mo, trend report, 24h priority, quarterly pricing review |

Why would anyone pay? A traditional survey or a failed ad test costs
far more than ₹2,999, and a wrong first production run costs lakhs.
Janata is the cheap, transparent sanity check *before* that spend —
with every number reproducible by the customer themselves.
Full plan: [docs/EARNING.md](docs/EARNING.md) ·
[docs/LAUNCH.md](docs/LAUNCH.md).

**See what you'd be buying:**
[docs/SAMPLE_REPORT.md](docs/SAMPLE_REPORT.md) (or
[docs/sample-report.html](docs/sample-report.html)) is a complete
sample Janata Test on a **clearly labelled fictional product** —
verdict, demand, WTP curve, segment winners/losers, objections,
variants, price logic, limitations. Regenerate it with
`python3 -m janata650 sample-report`; the hashes must match.
Outreach drafts (nothing sent): [docs/OUTREACH.md](docs/OUTREACH.md).

**Start free, then compare:** open a **Free Demo Scan** issue
(template in `.github/ISSUE_TEMPLATE/`) or run the CLI yourself —
but note GitHub issues are **public**, so never post anything
private there; paid reports can stay private. Funnel, turnaround,
and free-vs-paid details: [docs/FREE_SCAN.md](docs/FREE_SCAN.md). Buyer questions in
plain Hinglish: [docs/FAQ_HINGLISH.md](docs/FAQ_HINGLISH.md).
Choosing between variants is the Launch Pack's core: the `compare`
command runs two offers on the same 10,000 personas and reports the
winner with margin, per-segment wins/losses, price/demand
trade-off, and objection differences (example: millet snack ₹249
beats ₹299 on demand, 26.7% vs 24.93% buy, but loses the revenue
proxy — margin judgement is the paid part). To order a paid pack,
use the **Paid Report** issue template or run
`python3 -m janata650 quote --pack janata_test` — no payment
integration, no fake checkout. How to check Janata against your
own real data, and the public calibration log (currently zero
entries — empty is the truth): [docs/CALIBRATION.md](docs/CALIBRATION.md).

**Delivery readiness (v1.4.0):** the `intake` command turns a
free-scan/paid-report intake JSON into a delivery-ready report
(Markdown + JSON) — validated fields, verdict, demand, WTP curve,
segment + language slices, objections, hashes, honest-scope banner,
and a pack-appropriate next step (free → Janata Test upsell; paid →
no hard upsell). Customer identity in an intake is reduced to a
hash and never echoed into the report or ledger. The full
step-by-step — issue → validate → quote → manual off-platform
payment confirmation → run → QA checklist → deliver → record
revenue only when actually paid → calibration follow-up — is in
[docs/RUNBOOK.md](docs/RUNBOOK.md), with the SLA table (free 3
working days best effort, Janata Test 48h, Launch Pack 4 days),
a refund/redo draft, and escalation to Captain650. So the first
paying customer can be served in hours.

**Benchmarks, exports & API (v1.5.0):** `benchmark` reports real
measured timings on your machine — roster generation, the full
10,000-persona simulation (90,000 persona scorings including the
WTP curve), an A/B compare, and ledger verification. Those
milliseconds are deterministic coordination/scoring cost in pure
Python, **not model inference** (no LLMs run here); timings vary
by machine and are never hashed or ledger-recorded, while the
hashes in the output must match the ledger anywhere. `export
--format csv|json` emits roster aggregate tables (archetype, city
tier, age/income band, language, channel, segment, department,
mohalla, trust drivers, mean category affinity) — aggregates
only, no individual rows or ids, every count table summing to
exactly 10,000, with a deterministic `export_hash`. Counts
describe the generated roster, not real consumers. The stable
1.x contract — commands, JSON keys, hash rules (including
hash-excluded derived slices), exit codes, versioning promise —
is [docs/API.md](docs/API.md).

**What-if variant explorer (v1.6.0):** `explore` generates every
sensible single-lever variant of a base offer — price ladder
(-30/-15/+15/+30%), channel alternatives, adding one supported
trust claim, target-segment variants — scores all of them on the
same 10,000 personas, and ranks them twice: by buy % (demand) and
by revenue proxy (buy personas × price), because the two rankings
routinely disagree and that disagreement is the decision. On the
fictional sample product (36 variants), the best single lever is a
trust claim (+4.45 points to 31.15% buy, still test-price), while
the revenue proxy prefers +30% price — and no single lever reaches
the launch threshold, which the sample report's trial-pack + COD
*combination* does. One lever at a time on purpose; combinations
go through `compare`. Every explore output carries the claim
warning in plain words: a claim must be true for the real product,
and adding one you cannot honour is fraud, not marketing. Explore
never generates an "add every claim" variant. Deterministic
`explore_hash`; recorded runs append an `explore` ledger entry.

**Objection-to-copy generator (v1.8.0):** the Launch Pack's
objection-handling copy angles, automated. `copy` runs the
simulation, takes the top objections, weakest segments, and best
explore lever, and emits one deterministic angle per objection —
headline angle, proof/trust element to show, channel-specific
note, Hinglish variant line, and an explicit honesty guardrail
stating what must be true before that angle may be used (a COD
angle only if COD is actually offered, and so on). It refuses to
generate invented testimonials, fake urgency/scarcity, medical or
financial outcome promises, and unprovable superlatives: the
refused list is published in every output as `banned_patterns`
and machine-checked against every generated copy field. On the
fictional sample, the top objection is channel mismatch (3,337 of
7,330 non-buyers) and the trust angle suggests EMI (+4.45 points)
with its guardrail attached. Deterministic `copy_hash`; recorded
runs append a `copy` ledger entry. Angles are hypotheses from
synthetic votes — test them with real buyers.

**Public revenue so far: ₹0 / $0.** That is the truth, and it will be
updated in the open as real orders arrive.

## Transparency

- `data/ledger.jsonl` — hash-chained public ledger: genesis, roster
  creation, pricing catalogue, revenue opening at zero, and every
  recorded simulation (hashes only, no private data).
- `python3 -m janata650 verify` recomputes the chain and the roster.
- Roster hash (seed 650):
  `ce28371b8ae216580b55314e9b1f989071f300b3473e12a082bfda308fa6dde2`
- Stranger's 5-minute audit: [docs/AUDIT.md](docs/AUDIT.md).
- Public dashboard: [docs/index.html](docs/index.html) (generated by
  the CLI, self-contained, no external assets), live at
  <https://kunal650.github.io/captain650-janata/>.
- Launch status (live vs not-yet, with verification steps):
  [docs/LAUNCH_STATUS.md](docs/LAUNCH_STATUS.md).

## Project layout

```
janata650/   personas.py  simulate.py  compare.py  explore.py
             copy.py      ledger.py    earning.py   dashboard.py
             report.py
             intake.py    benchmark.py export.py    cli.py
             __main__.py
data/        ledger.jsonl (public, hash-chained)
examples/    example offers + A/B compare example, expected outputs
docs/        EARNING.md  LAUNCH.md  LAUNCH_STATUS.md  AUDIT.md
             OUTREACH.md
             FREE_SCAN.md  CALIBRATION.md  FAQ_HINGLISH.md
             API.md (stable 1.x CLI/JSON/hash contract)
             RUNBOOK.md (delivery: intake -> report, SLA, QA)
             SAMPLE_REPORT.md  sample-report.html
             index.html (dashboard / landing page)
.github/     ISSUE_TEMPLATE/free-scan.yml + paid-report.yml
             workflows/ci.yml (on GitHub: tests + ledger verify
             on push/PR; see Actions tab for latest result)
tests/       unittest suite
```

## Roadmap

- Calibrate archetype affinities against published, citable consumer
  research and the public calibration log
  ([docs/CALIBRATION.md](docs/CALIBRATION.md), currently zero
  entries) — never against invented data.
- Report summaries in more Indian languages (Hinglish buyer FAQ
  and this README's Hindi summary shipped in v1.3.0; full report
  summaries still to come).
- Hosted demo scan page (the CLI stays free and canonical; the
  read-only dashboard is live on GitHub Pages, and CI runs on
  GitHub — see [docs/LAUNCH_STATUS.md](docs/LAUNCH_STATUS.md)).
- Product Hunt launch, planned Saturday 9 January 2027.
- Optional LLM-written report narrative on top of the deterministic
  numbers (numbers themselves stay rule-based and reproducible).

## Governance

Captain650 is boss and final approver. Builders never approve their
own work. See [GOVERNANCE.md](GOVERNANCE.md) and
[CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT — see [LICENSE](LICENSE). Built from scratch, in the open.
