# Examples

Example offers. Run any of them and your numbers and result
hash must match exactly (seed 650) — that is the reproducibility
promise. The first three runs and the A/B compare below are also
recorded in `data/ledger.jsonl`.

```bash
python3 -m janata650 test --offer examples/offer_millet_snack.json --no-record
python3 -m janata650 test --offer examples/offer_ayurvedic_shampoo.json --no-record
python3 -m janata650 test --offer examples/offer_budget_earbuds.json --no-record
```

## Expected outputs (headline numbers)

### offer_millet_snack.json — Masala Millet Snack Bar, ₹299, quick commerce
- Buy **24.93%** (2,493) · Maybe **63.07%** · No **12.0%**
- Verdict: **test_price** — real interest; price/channel fit unproven
- Top objection: channel_mismatch (many personas don't shop on
  quick commerce) — try the same offer on `local_store`
- Result hash:
  `e3843f058e6633d2f00a010042b1832837b8d191afb6ab7ab4cab303d3433334`

### offer_ayurvedic_shampoo.json — Herbal Shampoo, ₹449, online marketplace
- Buy **13.11%** (1,311) · Maybe **62.44%** · No **24.45%**
- Verdict: **rework**
- Result hash:
  `ed25016906a75abde828113149091cb77c988aa6636bbf3f2aba1e785121077f`

### offer_budget_earbuds.json — Wireless Earbuds, ₹1,499, target: students
- Buy **7.54%** (754) · Maybe **42.16%** · No **50.3%**
- Verdict: **rework** — ₹1,499 is a big share of a student budget;
  the willingness-to-pay curve shows demand roughly doubling near ₹750
- Result hash:
  `5e5f12c60f1d54821a79411c9156ac661cda2244bd6b2a41222b794257c7702d`

### A/B compare — millet snack ₹299 (A) vs ₹249 (B)

```bash
python3 -m janata650 compare \
  --offer-a examples/offer_millet_snack.json \
  --offer-b examples/offer_millet_snack_249.json --no-record
```

- **B wins demand:** 26.7% buy vs 24.93% (margin **1.77 points**),
  winning 62 of 70 segments, 8 tied, 0 lost
- **A wins the revenue proxy** (buyers × price: ₹745,407 vs
  ₹664,830 over 10,000 personas — a relative index, not a forecast)
- Objections shrink across the board at ₹249 (price objection
  disappears entirely: 10 → 0 personas)
- Compare hash:
  `2c1c86de67cbed2a8fd168f527536321584066ad292f17b27ce2529a1ca79722`

This trade-off — more buyers vs more rupees per buyer — is exactly
the judgement the paid Launch Pack sells across up to 10 variants.
See [../docs/FREE_SCAN.md](../docs/FREE_SCAN.md).

### intake_example.json — intake-to-report pipeline (v1.4.0)

```bash
python3 -m janata650 intake --file examples/intake_example.json --no-record
python3 -m janata650 intake --file examples/intake_example.json \
    --no-record --format markdown
```

Fictional product and fictional customer, labelled in the file and
in every report rendering; nobody paid for it. The customer name in
the intake appears **nowhere** in the output — only its
`customer_hash`.

- Jaggery Peanut Chikki Bites (fictional), ₹179, quick commerce,
  target homemakers, free demo scan
- Buy **22.03%** (2,203) · Maybe **63.56%** · No **14.41%**
- Verdict: **test_price**; free pack, so the report ends with the
  Janata Test next step (paid packs get no hard upsell)
- Result hash:
  `a59c13ee43f9412af4ed8002acb923b7d972a21df5875a65ba32036c8dc9d210`
- Report hash:
  `83c4fd0e3a2b04593503c1e4e4b9b9d803d4d90f5762a69469973261204292d7`

Reminder: these are directional signals from synthetic personas,
not predictions about real customers.

### offer_sample_makhana.json — what-if variant explorer (v1.6.0)

```bash
python3 -m janata650 explore \
  --offer examples/offer_sample_makhana.json --no-record
```

The fictional sample-report product (labelled in its name; nobody
paid for it), explored across every single lever: 36 variants
(base + 4 price + 5 channel + 7 claim + 19 target), ranked by
buy % and by revenue proxy separately.

- Base: **26.7% buy**, verdict **test_price**
- Best single lever: **add claim `emi`** → **31.15% buy**
  (+4.45 points), still test-price — and only valid if EMI is
  actually offered; the output's claim warning says a claim you
  cannot honour is fraud, not marketing
- Best revenue proxy: **price +30% (₹324)** → 24.07% buy,
  ₹779,146 proxy (relative index, not a forecast)
- No single lever reaches the 35% launch threshold; the sample
  report's trial-pack + COD *combination* does — interactions
  are `compare` territory, by design
- Explore hash:
  `c67eab8ebd1b82a647a27a43427a9e940ed3e6bc44fa280e431297e3f223fe27`
