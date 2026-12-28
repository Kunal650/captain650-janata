# Audit Janata in 5 minutes (stranger's guide)

You don't need to trust Captain650. Check everything yourself.
Requirements: Python 3.9+, nothing to install, no network.

## 1. The 10,000 personas are real (as code) and reproducible

```bash
python3 -m janata650 roster
```

Expect `"total_personas": 10000`, 100 mohallas, 10 department heads,
and roster hash
`ce28371b8ae216580b55314e9b1f989071f300b3473e12a082bfda308fa6dde2`.
Run it twice — identical output. Change `--seed` and the hash changes,
proving the roster is generated, not hard-coded theatre.

## 2. A simulation is reproducible

```bash
python3 -m janata650 test --offer examples/offer_millet_snack.json --no-record
```

Expect buy 24.93% and result hash
`e3843f058e6633d2f00a010042b1832837b8d191afb6ab7ab4cab303d3433334`.
That hash is recorded in `data/ledger.jsonl`. Your machine just
recomputed a public claim and it matched.

## 3. The ledger chain is intact

```bash
python3 -m janata650 verify
```

Expect `"ok": true`, 22 entries at v1.8.0 (20 at v1.7.0,
18 at v1.6.0, 16 at
v1.5.0, 15 at
v1.4.0, 13 at
v1.3.0, 11 at v1.2.0, 9 at v1.1.0, 7 at v1.0.0), roster hash
matching the ledger. Now tamper: edit any number in
`data/ledger.jsonl` and run verify again — it must fail. (Undo your
edit afterwards.)

## 3b. The sample report is fictional — and reproducible

```bash
python3 -m janata650 sample-report
```

Expect verdict `test_price`, buy 26.7%, result hash
`e6395eeee59b707b622a55256981ecbd626bc072ca09fadf5de54290dc30edfd`.
That hash is recorded in the ledger. Open
`docs/SAMPLE_REPORT.md`: every section is labelled
"FREE SAMPLE — FICTIONAL PRODUCT", because no customer has paid
yet and we will not pretend otherwise.

## 3c. An A/B compare is reproducible

```bash
python3 -m janata650 compare \
  --offer-a examples/offer_millet_snack.json \
  --offer-b examples/offer_millet_snack_249.json --no-record
```

Expect offer B (₹249) to win on demand, 26.7% vs 24.93% buy
(margin 1.77 points), with compare hash
`2c1c86de67cbed2a8fd168f527536321584066ad292f17b27ce2529a1ca79722`
— recorded in the ledger. Note B loses the revenue proxy; the
compare reports both, because the trade-off is the decision.

## 3d. The language slice adds up (v1.3.0)

```bash
python3 -m janata650 demo
```

In the output, `by_language` must cover all 10 languages, its
personas must sum to exactly 10,000, and its buy/maybe/no counts
must sum to the headline `demand` counts. `top_tier_language_cells`
lists the strongest city-tier × language cells (none under 50
personas). The slice keys are excluded from `result_hash` by
design, so the demo hash above is unchanged since v1.0.0 — the
slices are recomputable from seed + offer, which is what you just
did. Note the `language_slice_note`: language is not a scoring
input, so slice differences reflect mohalla mix, not causation.
The Hinglish buyer FAQ ([FAQ_HINGLISH.md](FAQ_HINGLISH.md)) states
the same limits in plain language.

## 3e. The intake pipeline is reproducible and private (v1.4.0)

```bash
python3 -m janata650 intake --file examples/intake_example.json --no-record
```

The example intake is fictional and labelled as such in the file
and the report. Expect verdict `test_price`, buy 22.03%, result
hash
`a59c13ee43f9412af4ed8002acb923b7d972a21df5875a65ba32036c8dc9d210`
and report hash
`83c4fd0e3a2b04593503c1e4e4b9b9d803d4d90f5762a69469973261204292d7`
— both recorded in the ledger. Note what is **absent**: the
example's customer name appears nowhere in the output, only its
`customer_hash`. Feed it a broken intake (missing price, unknown
pack) and it must reject it listing every problem, quoting field
names only. How a real order flows through this pipeline —
validation, quote, manual payment confirmation, QA, delivery,
revenue recorded only when actually paid — is public in
[RUNBOOK.md](RUNBOOK.md).

## 3f. Benchmarks and exports are honest (v1.5.0)

```bash
python3 -m janata650 benchmark
python3 -m janata650 export --format csv | head
python3 -m janata650 export --format json
```

Benchmark timings are real measurements on your machine (roster
generation, 10,000-persona simulation, A/B compare, ledger
verify) and will differ from ours — that is expected. What must
NOT differ: the roster hash, demo result hash
`e3843f05…33334`, and compare hash `2c1c86de…722` inside the
output. Note the honest-scope line: milliseconds here are
deterministic coordination/scoring cost, not model inference.
In the export, every count table must sum to exactly 10,000
(trust drivers to 30,000 — 3 per persona, stated in the output),
there must be no individual persona rows or ids anywhere, and
running export twice must give the identical `export_hash`
(seed 650: `3f532a82a264215a83ff0fae619847ff427bc476fc5b8ac2b2efda3a4598715b`).
The stable CLI/JSON/hash contract behind all of this — including
which derived slices are hash-excluded and why — is
[API.md](API.md).

## 3g. The variant explorer ranks honestly (v1.6.0)

```bash
python3 -m janata650 explore \
  --offer examples/offer_sample_makhana.json --no-record
```

This is the fictional sample product, labelled in its name.
Expect 36 variants (base + 4 price + 5 channel + 7 claim + 19
target), base 26.7% buy, best single lever add-claim `emi` at
31.15% buy (+4.45 points, verdict still test-price), best revenue
proxy at price +30% (₹324, 24.07% buy) — demand and revenue proxy
picking different winners is the point — and explore hash
`c67eab8ebd1b82a647a27a43427a9e940ed3e6bc44fa280e431297e3f223fe27`,
identical on every run. Check the claim rules in the output:
exactly one claim added per claim variant, no "add every claim"
variant, no unsupported claims (`money_back`, `free_shipping`),
and the claim warning stating that a claim you cannot honour is
fraud, not marketing. The recorded explore example in the ledger
(seq 16) carries this same explore hash.

## 3h. Copy angles carry their guardrails (v1.8.0)

```bash
python3 -m janata650 copy \
  --offer examples/offer_sample_makhana.json --no-record
```

Fictional sample again. Expect top objection `channel_mismatch`
(3,337 personas), one angle per top objection, the trust angle
suggesting `emi` with the guardrail that EMI must actually be
available at that price and channel, `banned_pattern_check`
violations empty, and copy hash
`0b7bce34ece810496b50a27d8cc203155355539af9807a7bcdd16e74949415c6`
— recorded in the ledger. Check what is **refused**: the
`banned_patterns` list (fake urgency/scarcity, invented social
proof, outcome guarantees, unprovable superlatives) is published
in the output and machine-checked against every generated copy
field. No testimonials are generated, ever.

## 4. Revenue really starts at zero

```bash
python3 -m janata650 revenue
python3 -m janata650 packs
python3 -m janata650 quote --pack janata_test --currency INR
```

Expect revenue ₹0 / $0, the published catalogue, and a quote whose
hash you can recompute from the catalogue. No fake sales anywhere.

## 5. The tests pass

```bash
python3 -m unittest discover -s tests -v
```

Covers determinism, the exact 10,000 count, scoring bounds, price
curve sanity, ledger tamper detection, quote determinism, order
privacy (no raw customer name stored), dashboard generation, A/B
compare determinism/winner/tie logic, the free-scan/paid-report
issue templates (required fields, honest-scope checkbox, public-
issue warning; CI itself runs on GitHub via
`.github/workflows/ci.yml`), language-slice sums/shape with
pre-v1.3.0 hashes pinned, the Hinglish FAQ + README Hindi
summary, the intake pipeline (validation errors, determinism,
identity privacy, pack upsell logic, runbook/SLA presence), and
benchmark shape/honest scope, export determinism with every
aggregate table summing to 10,000, and the variant explorer
(generation families, supported-claim rules, both rankings,
pinned explore hash, claim warning), and the objection-to-copy
generator (determinism, pinned copy hash, guardrail per angle,
banned patterns absent from generated copy).

## 6. Launch claims match reality (v1.7.0)

Open [LAUNCH_STATUS.md](LAUNCH_STATUS.md) and check each claim:
dashboard live at <https://kunal650.github.io/captain650-janata/>,
CI running on GitHub (Actions tab — read the latest run yourself;
no green claim is made here), launch announcement issue #1,
free-scan intake open — and the not-yet list: no customers,
revenue ₹0 / $0, calibration log empty, Product Hunt planned
9 January 2027, not done.

## What this audit does NOT prove

That personas predict real customers. They are transparent,
rule-based archetypes — a cheap directional pre-test, not research.
Anyone claiming more than that (including us, if we ever do) is
overselling. The honesty is the product.
