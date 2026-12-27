# Free scan → paid report: how the funnel works

The open-source core is free forever. The funnel exists so a founder
can check the numbers themselves first, then pay only for
done-for-you variant testing, interpretation, and judgement.

Hinglish me samjho — price, free scan, order, privacy, sab seedha
jawab: [FAQ_HINGLISH.md](FAQ_HINGLISH.md).

## Step 1 — Free Demo Scan (₹0 / $0)

Two ways, same engine, same numbers:

- **Self-serve, instant:** `python3 -m janata650 demo`, then
  `python3 -m janata650 test --name "..." --category ... --price ...`
  on your own machine. Nothing leaves your computer.
- **Via GitHub issue:** open a **Free Demo Scan** issue
  (`.github/ISSUE_TEMPLATE/free-scan.yml`) with product, category,
  price, channel, claims, and optional target segment. Captain650
  runs it and replies on the issue with buy/maybe/no %, top
  objections, the verdict, and the public result hash.
  Turnaround target: **3 working days, best effort** — it is free,
  so paid work goes first.

Free includes: **1 offer**, demand %, top objections, verdict,
language-wise demand slice, result hash. Free does not include: variant/A/B compares, the
willingness-to-pay write-up, segment targeting plan, objection
copy angles, or a written report. That gap is deliberate and is
exactly what the paid packs sell — no dark patterns, the free
number is the real number.

## ⚠️ Privacy: free-scan issues are public

**Everything in a GitHub issue is public to the whole internet** —
your product name, price, channel, and claims. Do not submit an
unreleased or commercially sensitive offer through the free-scan
form. Use the self-serve CLI instead (fully private, runs locally),
or a paid pack, which can be delivered privately. Never post phone
numbers, payment details, or passwords in any issue. Payment is
arranged directly, off-issue; there is no checkout, and anyone
posting a payment link in issue comments is not us.

## Step 2 — Paid packs

| Pack | Price | Turnaround | What you get |
|---|---|---|---|
| Janata Test | ₹2,999 / $79 | 48 hours | up to 3 variants, WTP curve, segment breakdowns, written report |
| Launch Pack | ₹9,999 / $249 | 4 days | up to 10 variants, **A/B compares** (`compare` command), targeting plan, objection copy angles, 1 re-test |
| Scale Retainer | ₹24,999/mo / $599/mo | 24h priority | up to 40 tests/mo, trend report, quarterly pricing review |

Order via the **Paid Report** issue form
(`.github/ISSUE_TEMPLATE/paid-report.yml`) — offer details only —
or get a verifiable quote first:
`python3 -m janata650 quote --pack janata_test --currency INR`.
See a full sample before paying: [SAMPLE_REPORT.md](SAMPLE_REPORT.md)
(fictional product, labelled). Public revenue starts at ₹0 and
moves only when a real customer pays; your identity is stored only
as a hash in the order book.

## The A/B compare (why Launch Pack exists)

One number rarely decides a launch; the choice between variants
does. The `compare` command runs two offers on the **same** 10,000
personas and reports the winner with margin, per-segment
wins/losses, the price/demand trade-off, and objection differences,
with a deterministic compare hash:

```bash
python3 -m janata650 compare \
  --offer-a examples/offer_millet_snack.json \
  --offer-b examples/offer_millet_snack_249.json --no-record
```

Example result: ₹249 wins demand (26.7% buy vs 24.93% at ₹299,
+1.77 points, wins 62 of 70 segments) — but ₹299 wins the revenue
proxy (buyers × price). Which matters more depends on your margins
and stock. That judgement, across up to 10 variants, is the Launch
Pack.

## Honest scope, every step

Personas are deterministic, rule-based synthetic archetypes — not
real customers, not LLMs. Every scan, free or paid, is a
directional pre-test to catch obvious price/channel/positioning
mistakes before real spend. It does not replace real customer
research and makes no accuracy or sales claim. How to check us
against your own real data: [CALIBRATION.md](CALIBRATION.md).
