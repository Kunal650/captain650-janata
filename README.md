# Captain650 Janata

**Before a founder or brand spends on stock, ads, or a ₹1.5 lakh survey,
10,000 synthetic Indian customer personas vote with their wallets.**

Captain650 is the boss of the whole operation:

```
Captain650 (boss)
└── 10 department heads
    └── 100 mohalla captains
        └── 10,000 customer personas  (100 per mohalla)
```

Give Janata an offer — product, category, price, channel, claims — and
every persona scores it: **buy / maybe / no**. You get demand %, a
willingness-to-pay curve, segment and mohalla breakdowns, the top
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

## Quick start

Zero dependencies. Python 3.9+ standard library only. No network calls.

```bash
python3 -m janata650 demo                 # built-in example market test
python3 -m janata650 roster               # who the 10,000 personas are
python3 -m janata650 test --offer examples/offer_millet_snack.json
python3 -m janata650 test --name "My Product" --category fashion \
    --price 999 --channel online_marketplace \
    --claims cod,easy_returns,discount --target young_parent
python3 -m janata650 verify               # recompute ledger + roster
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
To order, open a GitHub issue with your offer or run
`python3 -m janata650 quote --pack janata_test` — no payment
integration, no fake checkout.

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
  the CLI, self-contained, no external assets).

## Project layout

```
janata650/   personas.py  simulate.py  ledger.py  earning.py
             dashboard.py report.py    cli.py     __main__.py
data/        ledger.jsonl (public, hash-chained)
examples/    3 example offers + expected outputs
docs/        EARNING.md  LAUNCH.md  AUDIT.md  OUTREACH.md
             SAMPLE_REPORT.md  sample-report.html
             index.html (dashboard / landing page)
tests/       unittest suite
```

## Roadmap

- Calibrate archetype affinities against published, citable consumer
  research (with sources in-repo) — never against invented data.
- Hindi + regional-language report summaries.
- Hosted demo scan page (the CLI stays free and canonical).
- CI workflow file once repository permissions allow adding it.
- Optional LLM-written report narrative on top of the deterministic
  numbers (numbers themselves stay rule-based and reproducible).

## Governance

Captain650 is boss and final approver. Builders never approve their
own work. See [GOVERNANCE.md](GOVERNANCE.md) and
[CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT — see [LICENSE](LICENSE). Built from scratch, in the open.
