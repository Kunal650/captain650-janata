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

Expect `"ok": true`, 13 entries at v1.3.0 (11 at v1.2.0, 9 at
v1.1.0, 7 at v1.0.0), roster hash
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
issue warning, no workflows), language-slice sums/shape with
pre-v1.3.0 hashes pinned, and the Hinglish FAQ + README Hindi
summary.

## What this audit does NOT prove

That personas predict real customers. They are transparent,
rule-based archetypes — a cheap directional pre-test, not research.
Anyone claiming more than that (including us, if we ever do) is
overselling. The honesty is the product.
