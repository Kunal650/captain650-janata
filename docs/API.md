# API — stable CLI surface (v1.8.0)

Captain650 Janata has no server and no network API. The API is the
CLI: `python3 -m janata650 <command>`, Python 3.9+ standard library
only, zero dependencies, no network calls. Machine-readable
commands print one JSON object to stdout (`export --format csv`
prints CSV). This document is the stability contract for the 1.x
line.

Honest scope, as everywhere: deterministic rule-based personas,
not real customers and not LLMs. A directional pre-test only.

## Commands

| Command | What it does | Writes |
|---|---|---|
| `demo [--seed N]` | Built-in example market test (millet snack ₹299) | — |
| `roster [--seed N]` | Summary of the 10,000 personas | — |
| `test (--offer FILE \| --name/--category/--price/--channel/--claims/--target) [--seed N] [--ledger PATH] [--no-record]` | Market-test one offer | Ledger entry unless `--no-record` |
| `compare --offer-a FILE --offer-b FILE [--seed N] [--ledger PATH] [--no-record]` | A/B compare two offers on the same 10,000 personas | Ledger entry unless `--no-record` |
| `explore --offer FILE [--seed N] [--ledger PATH] [--no-record]` | What-if variant explorer: single-lever price/channel/claim/target variants of one offer, ranked by buy % and revenue proxy | Ledger entry unless `--no-record` |
| `copy --offer FILE [--seed N] [--ledger PATH] [--no-record]` | Objection-to-copy generator: honest copy angles per top objection, with guardrails and banned patterns | Ledger entry unless `--no-record` |
| `intake [--file FILE] [--format json\|markdown] [--md-out PATH] [--json-out PATH] [--seed N] [--ledger PATH] [--no-record]` | Validate a free-scan/paid-report intake (file or stdin), emit delivery-ready report | Ledger entry unless `--no-record`; files if `--*-out` given |
| `verify [--seed N] [--ledger PATH]` | Recompute ledger chain + roster | — |
| `benchmark [--seed N] [--ledger PATH] [--repeat N]` | Real measured timings (roster, 10k simulation, compare, ledger verify) | — |
| `export [--format json\|csv] [--seed N] [--out PATH]` | Roster aggregate tables (aggregates only) | File if `--out` given |
| `sample-report [--seed N] [--md-out PATH] [--html-out PATH]` | Regenerate the free sample report (fictional product, labelled) | `docs/SAMPLE_REPORT.md`, `docs/sample-report.html` |
| `dashboard [--seed N] [--out PATH] [--ledger PATH]` | Regenerate the public dashboard | `docs/index.html` |
| `packs` | Pricing catalogue | — |
| `quote --pack PACK [--currency INR\|USD] [--quantity N]` | Deterministic quote with verifiable hash | — |
| `revenue [--orders PATH]` | Public revenue summary (starts at ₹0) | — |
| `order --customer NAME --pack PACK [--currency INR\|USD] [--quantity N] [--paid] [--orders PATH]` | Record an order; customer stored only as hash | `data/orders.jsonl` |
| `--version`, `--help` | Version / usage | — |

Default seed is **650** everywhere. Default ledger is
`data/ledger.jsonl` (relative to the working directory).

Exit codes: `0` success; `1` only from `verify` when the chain or
roster check fails; `2` for validation/usage errors (message on
stderr, `error: ...`). Intake validation lists every problem at
once and quotes field names only — never identity values.

## Offer input (test / compare / explore / copy)

```json
{
  "product_name": "Masala Millet Snack Bar (pack of 6)",
  "category": "food_beverage",
  "price_inr": 299,
  "channel": "quick_commerce",
  "claims": ["natural_ingredients", "made_in_india", "discount"],
  "target_segment": null
}
```

`category` ∈ `food_beverage, beauty_personal_care, fashion,
electronics, home_kitchen, education, fintech, travel, fitness,
kids_family`. `channel` ∈ `online_marketplace, quick_commerce,
local_store, brand_website, social_commerce, wholesale_market`.
`price_inr` must be a positive number. Claims are normalised
(lower-cased, de-duplicated, sorted); recognised trust-driver
claims are listed in the README. `target_segment` is an archetype,
segment (`<archetype>_<city_tier>`), city tier, or `null`.

## JSON output keys (top level)

Keys listed here are stable in 1.x; new keys may be **added**
(additive only, see versioning promise).

- **demo / test** — `offer, offer_hash, personas, demand`
  (`buy, maybe, no, buy_pct, maybe_pct, no_pct, mean_score`),
  `willingness_to_pay_curve` (8 points: `price_inr, multiplier,
  buy_pct`), `top_objections, best_segments, worst_segments,
  by_city_tier, by_language, top_tier_language_cells,
  language_slice_note, by_mohalla_buy_pct, captain650_verdict`
  (`code, text, thresholds, buy_pct, maybe_pct`), `honest_scope,
  result_hash`. Recorded `test` runs add `ledger_entry`
  (`seq, hash`).
- **compare** — `personas, winner` (`a`/`b`/`tie`), `winner_rule,
  margin_buy_pp, margin_mean_score, headline, offer_a, offer_b`
  (each: `offer, offer_hash, result_hash, demand, verdict,
  top_objections`), `segment_wins, by_segment, language_wins,
  by_language, price_demand_tradeoff, objection_differences,
  honest_scope, compare_hash` (+ `ledger_entry` when recorded).
- **explore** — `personas, base_offer, base_offer_hash,
  variant_count, families` (counts per family: `base, price,
  channel, claim, target`), `ranking_rule, headline, best_variant`
  (`variant_id, family, label, buy_pct, verdict,
  buy_delta_pp_vs_base, revenue_proxy_inr, why`),
  `best_by_revenue_proxy, best_per_family, ranking_by_buy,
  ranking_by_revenue_proxy` (variant_id lists, best first),
  `variants` (each: `variant_id, family, label, change, offer,
  offer_hash, demand, verdict, revenue_proxy_inr,
  buy_delta_pp_vs_base, revenue_proxy_delta_pct_vs_base,
  rank_by_buy, rank_by_revenue_proxy`), `claim_warning, warnings,
  honest_scope, explore_hash` (+ `ledger_entry` when recorded).
  Variants are single-lever only; claim variants add exactly one
  supported trust claim (never `friend_recommendation`, never
  unsupported claims, never an add-every-claim variant) and the
  output always carries the claim warning: a claim must be true
  for the real product, adding one you cannot honour is fraud.
- **copy** — `personas, offer, offer_hash, result_hash, demand,
  verdict, headline, angles` (one per top objection, in objection
  order; each: `objection, personas, pct_of_non_buyers,
  headline_angle, proof_or_trust_element, channel_note,
  hinglish_line, honesty_guardrail, suggested_claim,
  claim_already_in_offer`), `weakest_segments` (3, each with a
  do-not-chase `note`), `best_segment, best_explore_lever`
  (`variant_id, family, label, buy_pct, buy_delta_pp_vs_base,
  why`), `banned_patterns` (the refused list: `pattern` regex +
  `label`), `banned_pattern_check` (`checked_fields,
  angles_checked, violations, note`), `claim_warning, warnings,
  honest_scope, copy_hash` (+ `ledger_entry` when recorded).
  Every generated copy field is machine-checked against
  `banned_patterns` (invented testimonials, fake urgency/scarcity,
  medical/financial outcome promises, unprovable superlatives are
  refused); each angle's `honesty_guardrail` states what must be
  true before the angle may be used, and suggested claims are
  supported seller claims only.
- **roster** — `total_personas, mohallas, personas_per_mohalla,
  department_heads, boss, roster_hash, by_archetype, by_city_tier,
  by_income_band, by_language, by_channel`.
- **verify** — `ledger` (`ok, entries, head_hash`), `seed,
  personas_recomputed, roster_hash_recomputed,
  roster_hash_matches_ledger, ok`.
- **intake** — `report_kind, version, fictional, label,
  honest_scope_banner, seed, personas, roster_hash, intake`
  (identity reduced to `customer_hash`), `pack, quote, offer,
  offer_hash, result_hash, demand, verdict,
  willingness_to_pay_curve, price_recommendation, best_segments,
  worst_segments, by_city_tier, by_language,
  top_tier_language_cells, language_slice_note, top_objections,
  next_step, reproduce, privacy_note, report_hash`
  (+ `ledger_entry` when recorded).
- **benchmark** — `format` (`captain650-janata-benchmark/1`),
  `version, seed, personas, machine, roster_generation,
  simulation_10k, compare_ab, ledger_verify, total_ms_median,
  honest_scope`. Each operation block carries `repeat, ms_min,
  ms_median, ms_max, samples_ms` plus its deterministic hashes.
  Timings are real measurements on the local machine —
  coordination/scoring cost, **not model inference** — and vary
  by machine and run.
- **export (JSON)** — `format` (`captain650-janata-export/1`),
  `version, seed, total_personas, roster_hash, tables,
  table_notes, honest_scope, export_hash`. Tables:
  `by_archetype, by_city_tier, by_age_band, by_income_band,
  by_language, by_channel, by_segment, by_department, by_mohalla`
  (each sums to 10,000), `by_trust_driver` (sums to 30,000: 3
  drivers per persona), `category_affinity_mean` (mean 0..1
  affinity per category). Rows are `{key, personas, share_pct}`
  (+ `mean_affinity` for the affinity table). Aggregates only —
  no individual persona rows, no persona ids, no personal data.
  **CSV** flattens the same tables to
  `table,key,personas,share_pct,mean_affinity`, tables in
  alphabetical order, rows by personas desc then key asc.
- **quote** — `pack_id, pack_name, currency, quantity, unit_price,
  total, recurring, catalogue_hash, note, quote_hash`.
- **revenue** — `revenue_inr, revenue_usd, paid_orders, statement`.
- **packs** — the catalogue keyed by pack id (`demo_scan,
  janata_test, launch_pack, scale_retainer`).

## Hash rules (how to recompute everything)

All hashes are SHA-256 hex over **canonical JSON**:
`json.dumps(obj, sort_keys=True, separators=(",", ":"),
ensure_ascii=False)`, UTF-8 encoded (`janata650/personas.py:
canonical`, `sha256_text`).

- `roster_hash` — canonical JSON of the full 10,000-persona roster.
  Seed 650: `ce28371b8ae216580b55314e9b1f989071f300b3473e12a082bfda308fa6dde2`.
- `offer_hash` — canonical JSON of the normalised offer.
- `result_hash` — canonical JSON of the simulation result
  **excluding** `result_hash` itself and the hash-excluded derived
  slice keys `by_language, top_tier_language_cells,
  language_slice_note` (`simulate.HASH_EXCLUDED_KEYS`, v1.3.0).
  Exclusion is why result hashes published since v1.0.0 are
  byte-identical; slices are pure re-aggregations, recomputable
  from seed + offer, and tests assert they sum to the hashed
  totals.
- `compare_hash` — same pattern, excluding `compare_hash`,
  `by_language`, `language_wins` (`compare.HASH_EXCLUDED_KEYS`).
- `explore_hash` — canonical JSON of the explore result excluding
  `explore_hash` itself (and before any `ledger_entry` is attached
  by the CLI). Same seed + same base offer ⇒ identical variants,
  rankings, and hash.
- `copy_hash` — canonical JSON of the copy result excluding
  `copy_hash` itself (and before any `ledger_entry` is attached
  by the CLI). Same seed + same offer ⇒ identical angles and
  hash. Fictional sample (seed 650):
  `0b7bce34ece810496b50a27d8cc203155355539af9807a7bcdd16e74949415c6`.
- `report_hash` (intake / sample report) — canonical JSON of the
  report body before the hash is inserted (and before any
  `ledger_entry` is attached by the CLI).
- `quote_hash` — canonical JSON of the quote body before the hash
  is inserted; `catalogue_hash` hashes the whole price catalogue,
  so a quote proves which prices it was computed from.
- `customer_hash` — salted hash of the customer identity string;
  the raw identity is never stored or echoed.
- `export_hash` — canonical JSON of `{seed, roster_hash, tables}`.
  Same seed ⇒ identical export and hash.
- Ledger entry hash — canonical JSON of `{seq, kind, payload,
  prev_hash}`; genesis `prev_hash` is 64 zeroes. Entries carry no
  wall-clock timestamps, so the ledger is fully reproducible.
- **Benchmark timings are never hashed and never ledger-recorded**
  (they are machine-dependent measurements, not public facts).
  The hashes inside benchmark output are the ordinary
  deterministic ones above and must match the ledger.

## Versioning promise (1.x)

- **Additive only**: new commands, new flags with safe defaults,
  and new JSON keys may appear in any 1.x release. Existing
  commands, flags, JSON keys, and their meanings do not change
  or disappear in 1.x.
- **Hash stability**: hashes published for a given seed + input
  stay byte-identical across 1.x. New derived data that would
  change a hash is either hash-excluded (documented above) or
  waits for 2.0.
- **Scoring, thresholds, personas, pricing**: any change is a
  public event — changelog entry + ledger entry, announced with
  the hash break it causes. Never silent. (Calibration-driven
  weight changes follow `docs/CALIBRATION.md` rules.)
- **Breaking changes** (removed/renamed commands or keys, changed
  hash inputs, changed scoring) require a **2.0.0** release with
  the same public announcement.
- `format` strings (`captain650-janata-benchmark/1`,
  `captain650-janata-export/1`) version their payload shapes
  independently; a shape break bumps the suffix.
