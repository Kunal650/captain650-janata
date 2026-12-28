# Changelog

All notable changes are recorded here, in public. Scoring, threshold,
or pricing changes will always appear here and in the ledger.

## v1.8.0 — objection-to-copy generator

- Copy command (`janata650/copy.py`,
  `python3 -m janata650 copy --offer offer.json [--no-record]`):
  automates the Launch Pack's "objection-handling copy angles"
  deliverable. Runs the published simulation, takes the top
  objections, weakest segments, and best explore lever, and emits
  one deterministic angle per objection — headline angle,
  proof/trust element to show, channel-specific note, Hinglish
  variant line, and an explicit honesty guardrail stating what
  must be true before the angle may be used (COD only if COD is
  actually offered, discount only against a genuine MRP, and so
  on). Category cautions (beauty, fitness, fintech, education,
  kids) attach to every angle for those offers. Deterministic
  `copy_hash`; recorded runs append a `copy` ledger entry (hashes
  + headline numbers only).
- Refusals, enforced by design: no invented testimonials, reviews,
  ratings, or sales figures; no fake urgency/scarcity; no medical
  or financial outcome promises; no unprovable superlatives. The
  refused list is published in every output as `banned_patterns`
  and machine-checked against every generated copy field
  (`banned_pattern_check`, violations reported, never silently
  shipped). Suggested trust claims are supported seller claims
  only (never `friend_recommendation`), always with the claim
  warning: a claim you cannot honour is fraud, not marketing.
- Fictional sample headline (seed 650, recorded in the ledger):
  top objection channel mismatch (3,337 of 7,330 non-buyers),
  trust angle suggests EMI (+4.45 points to 31.15% buy) with its
  guardrail, copy hash `0b7bce34…49415c6`. Dashboard gains a
  v1.8.0 copy section with the fictional sample angles; README,
  TRANSPARENCY, AUDIT (step 3h), and API updated.
- Ledger: fictional sample `copy` entry + v1.8.0 release entry
  (22 entries total). Revenue still exactly ₹0 / $0.
- Tests: 76/76 (copy determinism + pinned copy hash, angles cover
  top objections, guardrail per angle, banned patterns absent from
  generated copy and checker catches refused copy, old hashes
  pinned, dashboard copy section).
- No scoring, threshold, persona, roster, or pricing changes;
  all existing hashes unchanged.

## v1.7.0 — truth update + launch-week readiness

- Every Pages/CI/launch statement now matches reality: dashboard
  live on GitHub Pages at
  <https://kunal650.github.io/captain650-janata/> (built from
  `docs/` on `main`), CI present on GitHub
  (`.github/workflows/ci.yml`: test suite + ledger verification on
  push and pull request — phrased carefully, latest result lives in
  the Actions tab, no unverified green claim), launch announcement
  issue #1 linked, free-scan intake open. The stale roadmap line
  "CI workflow file once repository permissions allow" is gone.
  The workflow file itself lives on GitHub only and is not
  duplicated in the local tree.
- New `docs/LAUNCH_STATUS.md`: public status page — what is live
  (repo, Pages dashboard, CI on GitHub, issue #1, free-scan intake,
  orderable paid packs, ledger) and what is not (no customers yet,
  revenue exactly ₹0 / $0, calibration log empty, Product Hunt
  planned Saturday 9 January 2027 and not done, no hosted demo
  form, outreach is drafts not sends), each claim with its
  verification step.
- Dashboard gains a "Live now (v1.7.0 truth update)" card (Pages
  address, CI on GitHub, issue #1, free-scan intake, not-yet list,
  link to LAUNCH_STATUS.md) and stays self-contained — no external
  asset URLs. README gains a Live now section; TRANSPARENCY,
  AUDIT (20 entries, new step 6), and LAUNCH updated to match.
- Ledger: v1.7.0 release entry appended, plus a `ci_test_fix`
  entry (20 entries total). Revenue still exactly ₹0 / $0.
- Tests: 70/70 (launch-status honesty, README live status,
  dashboard live-status section + self-containment, version +
  CI workflow consistency).
- CI test fix: CI run #1 (commit `3166ffb`, `ci.yml` added via
  the GitHub web UI) failed 1 of 66 tests —
  `test_no_workflows_directory` asserted `.github/workflows`
  must not exist, which became false the moment CI legitimately
  existed on GitHub (it only passed locally because the file is
  absent from the local tree). The test now accepts local
  absence (the app cannot push workflow files) and, when the
  directory is present as in a GitHub checkout, requires
  `ci.yml` to run `unittest discover` + `janata650 verify`.
  The v1.7.0 version test was aligned the same way. Verified by
  simulating CI locally with the exact GitHub `ci.yml` content,
  then removing it again so it stays out of the push manifest.
- No scoring, threshold, persona, roster, or pricing changes;
  all existing hashes unchanged.

## v1.6.0 — what-if variant explorer

- Explore command (`janata650/explore.py`,
  `python3 -m janata650 explore --offer offer.json [--no-record]`):
  from one base offer, generates every sensible single-lever
  variant — price ladder (-30/-15/+15/+30%), channel alternatives
  (all other channels), adding one supported trust claim, and
  target-segment variants (14 archetypes + 5 city tiers, plus
  no-target when the base has one) — scores each on the same
  10,000 personas with the published rules, and ranks twice: by
  buy % and by revenue proxy (buy personas × price, a relative
  index, not a forecast). Output carries best variant + mechanical
  why, best-by-revenue-proxy, best per family, both full rankings,
  per-variant deltas vs base, and a deterministic `explore_hash`.
  Recorded runs append an `explore` ledger entry (hashes + best
  variant only).
- Claim honesty, enforced by design: only supported trust claims
  are generated (`friend_recommendation` is a persona trust
  driver, not a seller claim; unsupported inventions like
  `money_back`/`free_shipping` are never generated — supported
  equivalents are `easy_returns`/`free_delivery`), exactly one
  claim per variant, and there is deliberately no "add every
  claim" variant. Every output states the claim warning: a claim
  must be true for the real product; adding one you cannot honour
  is fraud, not marketing.
- One lever at a time, stated in the output: interactions are not
  explored; combinations go through `compare`. Target variants
  keep the denominator at all 10,000 personas (positioning fit,
  not audience size) — also stated.
- Fictional sample headline (seed 650, 36 variants, recorded in
  the ledger as an explore example): base 26.7% buy; best single
  lever add-claim `emi` → 31.15% buy (+4.45 pp, still
  test-price); best revenue proxy price +30% (₹324, 24.07% buy).
  No single lever reaches the 35% launch threshold — the sample
  report's trial-pack + COD combination does. Explore hash
  `c67eab8ebd1b82a647a27a43427a9e940ed3e6bc44fa280e431297e3f223fe27`.
  New example file `examples/offer_sample_makhana.json` (the
  fictional sample offer, labelled in its product name).
- Dashboard gains a variant-explorer section with the fictional
  sample's top-5 table and claim warning; README/TRANSPARENCY/
  AUDIT (step 3g)/API/examples updated.
- Ledger: fictional explore example + v1.6.0 release entry
  appended (18 entries total). Revenue still exactly ₹0 / $0.
- Tests: 66/66 (variant-generation families and claim rules,
  explore determinism + pinned hash, base demand identical to a
  full simulation, both rankings sorted/consistent, sample
  headline numbers, claim-warning presence, old hashes pinned,
  dashboard section).
- No scoring, threshold, persona, roster, or pricing changes;
  all existing hashes unchanged.

## v1.5.0 — benchmarks, exports, API contract

- Benchmark command (`janata650/benchmark.py`,
  `python3 -m janata650 benchmark [--repeat N]`): real measured
  timings via `time.perf_counter` for roster generation, one full
  10,000-persona simulation (90,000 persona scorings including
  the 8-point willingness-to-pay curve), one A/B compare, and
  ledger verification — min/median/max plus raw samples.
  Measured on the build machine (Python 3.12, Linux; medians of
  3): roster ~195 ms (~51k personas/sec), simulation ~362 ms
  (~248k scorings/sec), compare ~808 ms, ledger verify ~0.4 ms.
  Honest scope in the output itself: these milliseconds are
  deterministic coordination/scoring cost in pure Python, **not
  model inference** (no LLMs run here). Timings are
  machine-dependent, so they are never hashed and never recorded
  in the ledger; the roster/result/compare hashes in the output
  are deterministic and must match the ledger anywhere.
- Data exports (`janata650/export.py`,
  `python3 -m janata650 export --format csv|json [--out PATH]`):
  roster aggregate tables — archetype, city tier, age band,
  income band, language, channel, segment (70), department,
  mohalla (100), trust drivers, mean category affinity.
  **Aggregates only**: no individual persona rows, no persona
  ids, no personal data. Every count table sums to exactly
  10,000 (trust drivers to 30,000 — 3 per persona, stated in
  the output). Deterministic with an `export_hash` over
  seed + roster hash + tables (seed 650:
  `3f532a82a264215a83ff0fae619847ff427bc476fc5b8ac2b2efda3a4598715b`).
  Counts describe the generated roster, not real consumers.
- API contract (`docs/API.md`): stable 1.x CLI surface (every
  command, flags, writes), top-level JSON output keys, offer
  input shape, exit codes, and the hash rules — canonical JSON,
  roster/offer/result/compare/report/quote/customer/export
  hashes, hash-excluded derived slices (`HASH_EXCLUDED_KEYS`)
  and why they keep pre-v1.3.0 hashes byte-identical, ledger
  entry hashing, benchmark timings never hashed. Versioning
  promise: additive only in 1.x; scoring/threshold/persona/
  pricing changes are public changelog + ledger events; breaking
  changes require 2.0.0.
- Dashboard gains a benchmarks/exports/API section;
  README/TRANSPARENCY/AUDIT updated (audit step 3f).
- Ledger: v1.5.0 release entry appended (16 entries total).
  Revenue still exactly ₹0 / $0.
- Tests: 58/58 (benchmark shape, benchmark hashes pinned to
  published values, honest-scope/validation, export aggregates
  summing to 10,000, export determinism + aggregate-only,
  CSV shape, API doc + dashboard sections).
- No scoring, threshold, persona, roster, or pricing changes;
  all existing hashes unchanged.

## v1.4.0 — delivery readiness

- Intake-to-report pipeline (`janata650/intake.py`,
  `python3 -m janata650 intake --file intake.json`, or stdin):
  validates a free-scan/paid-report intake (product, category,
  price_inr, channel, claims, target_segment, pack, currency),
  rejecting missing/invalid/unknown fields with every problem
  listed at once (field names only — identity/unknown values are
  never quoted back), converts it to an offer, runs the
  simulation, and emits a delivery-ready report as JSON and/or
  Markdown (`--format`, `--md-out`, `--json-out`): verdict,
  demand, willingness-to-pay curve + price recommendation,
  best/worst segments, language slice, top objections with
  advice, offer/result/report/roster hashes, honest-scope
  banner, quote, SLA, and a pack-appropriate next step (free
  scan → Janata Test upsell; paid packs → no hard upsell, one
  soft retainer mention; retainer → none). Deterministic: same
  seed + intake = identical report hash.
- Privacy, enforced and tested: customer identity fields in an
  intake are reduced to `customer_hash` (the order-book hash)
  and never echoed into the report, the ledger, or error
  messages. Recorded runs append an `intake_report` ledger entry
  with hashes/pack/buy %/verdict only — no product name, no raw
  identity.
- Delivery runbook (`docs/RUNBOOK.md`): issue received →
  validate → quote → payment confirmation (manual, off-platform;
  never invent payment) → run intake → QA checklist (hashes,
  fictional labels only on samples, privacy grep, boss sign-off)
  → deliver → record revenue only when actually paid →
  calibration follow-up ask. SLA table matching FREE_SCAN (free
  3 working days best effort, Janata Test 48h, Launch Pack
  4 days, retainer 24h priority), refund/redo policy draft
  (honest, explicitly not legal advice), and escalation to
  Captain650 boss decisions.
- Example: `examples/intake_example.json` (fictional product and
  customer, labelled) — buy 22.03%, verdict test_price, result
  hash
  `a59c13ee43f9412af4ed8002acb923b7d972a21df5875a65ba32036c8dc9d210`,
  report hash
  `83c4fd0e3a2b04593503c1e4e4b9b9d803d4d90f5762a69469973261204292d7`,
  recorded in the ledger as a fictional-labelled intake run.
- Dashboard gains a delivery-readiness section (intake command,
  SLA, privacy, runbook link); README/TRANSPARENCY/AUDIT updated.
- Ledger: fictional intake example and v1.4.0 release entries
  appended (15 entries total). Revenue still exactly ₹0 / $0.
- Tests: 51/51 (intake validation errors, aliases/string inputs,
  pipeline determinism/completeness, identity privacy incl.
  error messages, pack upsell logic, CLI stdin/Markdown,
  runbook/dashboard delivery sections).
- No scoring, threshold, persona, roster, or pricing changes;
  all existing hashes unchanged.

## v1.3.0 — India-language depth

- Language slice in simulation output: every `test`/`demo` result
  now carries additive `by_language` (buy/maybe/no counts and %,
  share of the 10,000, for all 10 preferred languages) and
  `top_tier_language_cells` (top 10 city-tier × language cells by
  buy %; cells under 50 personas are not ranked), plus a
  `language_slice_note`. `compare` gains additive `by_language`
  (buy % A/B, margin, winner per language) and `language_wins`.
  The sample report (section 5) and dashboard show the same
  tables. Honest caveat stated in every rendering: language is
  **not** a scoring input — slices re-aggregate the same votes,
  and differences reflect the mohalla mix (city tier, income,
  channel) correlated with each language, not a claim that a
  language causes demand. Demo headline (millet snack ₹299):
  hindi 29.56% buy (1,238 personas) and gujarati 29.29% lead,
  bengali 20.46% trails; strongest cell metro/punjabi 44.95%
  buy (109 personas).
- Hash stability, by construction: the new slice keys are
  excluded from `result_hash`/`compare_hash`
  (`HASH_EXCLUDED_KEYS` in `simulate.py`/`compare.py`), so every
  hash published since v1.0.0 is byte-identical — demo result
  hash `e3843f05…33334`, compare hash `2c1c86de…722`, sample
  result hash `e6395eee…edfd`. Tests pin all three. Slices are
  recomputable from seed + offer and asserted to sum to the
  hashed totals (10,000 personas, buy/maybe/no counts).
- Hinglish buyer FAQ: `docs/FAQ_HINGLISH.md` — plain Roman-script
  Hinglish covering what Janata is/isn't, prices, free scan, how
  to order, privacy (public issues), the language slice, and how
  to verify us. Linked from README, dashboard, and
  `docs/FREE_SCAN.md`. README also gains a compact Hindi
  (Devanagari) summary block at the top; README stays primarily
  English.
- Sample report regenerated with the language section; fictional
  labelling intact in every section. Result hash unchanged; new
  report hash
  `e4034a5a773d97b4da10e7de35174d79d8bf64eea89979944a075dbadb6e0ffc`
  recorded in the ledger.
- Ledger: sample-report and v1.3.0 release entries appended
  (13 entries total). Revenue still exactly ₹0 / $0.
- Tests: 43/43 (language-slice sums/shape/determinism, pinned
  pre-v1.3.0 hashes, sample language section, FAQ presence and
  links, README Hindi block).
- No scoring, threshold, persona, roster, or pricing changes.

## v1.2.0 — free-to-paid funnel

- A/B compare command (`janata650/compare.py`,
  `python3 -m janata650 compare --offer-a X.json --offer-b Y.json`):
  both offers scored by the same published rules on the same 10,000
  personas; winner by stated rule (buy %, then mean score, then
  maybe %, else honest tie) with margin, per-segment wins/losses,
  price/demand trade-off (revenue proxy labelled not-a-forecast),
  objection differences, deterministic compare hash. This is the
  core of the Launch Pack upsell. Example recorded in the ledger:
  millet snack ₹299 vs ₹249 — B wins demand 26.7% vs 24.93%
  (+1.77 points, 62/70 segments) but loses the revenue proxy.
  Compare hash
  `2c1c86de67cbed2a8fd168f527536321584066ad292f17b27ce2529a1ca79722`.
- Free-scan intake: `.github/ISSUE_TEMPLATE/free-scan.yml` and
  `paid-report.yml` issue forms (templates only, no workflows)
  collecting product/category/price/channel/claims/target (paid
  adds pack, currency, variants) with a required honest-scope
  acknowledgement and an in-form warning that GitHub issues are
  public. `docs/FREE_SCAN.md` explains the funnel: turnaround,
  free vs paid, privacy (free issue = public; CLI and paid can be
  private), no payment links in comments.
- Calibration honesty: `docs/CALIBRATION.md` — validate against
  your own real data by rank order, not absolute %; public
  calibration log starting at **zero entries** (no invented
  accuracy); persona weights change only from logged evidence, as
  public ledger + changelog events.
- Dashboard gains a free-scan/compare/calibration section.
- Ledger: compare example and v1.2.0 release entries appended
  (11 entries total). Revenue still exactly ₹0 / $0.
- Tests: 35/35 (compare determinism, winner flip, identical-offer
  tie, segment/trade-off shape, issue-template fields/warnings).
- No scoring, threshold, persona, roster, or pricing changes;
  all existing hashes unchanged.

## v1.1.0 — selling assets

- Free sample of the paid Janata Test report
  (`docs/SAMPLE_REPORT.md` + self-contained
  `docs/sample-report.html`), generated by the new
  `python3 -m janata650 sample-report` command from a real
  simulation of a **clearly labelled fictional product**
  (label repeated in every section; no customer paid for it).
  Includes verdict, demand, willingness-to-pay curve, segment
  winners/losers, top objections with advice, what-if variants,
  mechanical price-recommendation logic, what the paid report
  adds, and honest limitations. Result hash
  `e6395eeee59b707b622a55256981ecbd626bc072ca09fadf5de54290dc30edfd`,
  recorded in the ledger.
- Outreach kit (`docs/OUTREACH.md`): ready-to-send drafts —
  WhatsApp, email (India + global), LinkedIn, X thread, Indie
  Hackers, Product Hunt, agency pitch — for the free demo →
  ₹2,999 Janata Test funnel. Drafts only; nothing sent. No spam
  tactics, no fake claims, placeholders only for personalization.
- Dashboard (`docs/index.html`) is now also the landing/sales
  page: pricing with pack contents and turnaround, sample-report
  section, and how-to-order steps (GitHub issue / quote command;
  no payment integration, no fake checkout).
- Ledger: sample-report and v1.1.0 release entries appended
  (9 entries total). Revenue still exactly ₹0 / $0.
- Tests: 27/27 (sample-report determinism, fictional labelling in
  every section, dashboard selling sections).
- No scoring, threshold, persona, or pricing changes.

## v1.0.0 — first public release

- Persona engine: exactly 10,000 deterministic synthetic Indian
  customer personas (100 mohallas × 100), Captain650 → 10 department
  heads → 100 mohalla captains → 10,000 personas. Roster hash
  `ce28371b8ae216580b55314e9b1f989071f300b3473e12a082bfda308fa6dde2`
  (seed 650).
- Market-test simulation: transparent 5-component scoring,
  buy/maybe/no votes, willingness-to-pay curve, segment/mohalla
  breakdowns, top objections, Captain650 verdict with stated
  thresholds (launch ≥ 35% buy, test-price ≥ 20%, else rework).
- Hash-chained public ledger (`data/ledger.jsonl`) with genesis,
  roster, pricing catalogue, revenue opening at zero, and the three
  example simulations.
- Earning engine: validated pack catalogue (free demo, Janata Test
  ₹2,999/$79, Launch Pack ₹9,999/$249, Scale Retainer
  ₹24,999/mo/$599/mo), deterministic quotes with verifiable hashes,
  privacy-safe order book (customer stored only as hash), public
  revenue ledger starting at exactly zero.
- Public dashboard generated by the CLI (`docs/index.html`),
  self-contained, no external assets.
- Docs: README, TRANSPARENCY, GOVERNANCE, CONTRIBUTING,
  CODE_OF_CONDUCT, SECURITY, docs/EARNING.md, docs/LAUNCH.md,
  docs/AUDIT.md, examples with expected outputs.
- Python standard library only, zero dependencies, no network calls.
- Known gap: no CI workflow file yet (repository permission);
  tests run locally with `python3 -m unittest discover -s tests -v`.
