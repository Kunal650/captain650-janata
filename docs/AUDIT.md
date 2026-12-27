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

Expect `"ok": true`, 9 entries at v1.1.0 (7 at v1.0.0), roster hash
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
privacy (no raw customer name stored), and dashboard generation.

## What this audit does NOT prove

That personas predict real customers. They are transparent,
rule-based archetypes — a cheap directional pre-test, not research.
Anyone claiming more than that (including us, if we ever do) is
overselling. The honesty is the product.
