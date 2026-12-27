# Examples

Three example offers. Run any of them and your numbers and result
hash must match exactly (seed 650) — that is the reproducibility
promise. These three runs are also recorded in `data/ledger.jsonl`.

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

Reminder: these are directional signals from synthetic personas,
not predictions about real customers.
