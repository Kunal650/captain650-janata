# Delivery runbook — from issue to report in hours

How Captain650 Janata serves a customer, step by step. Written so
the first paying customer can be served the same day, with no
improvisation about money, privacy, or honesty. Captain650 is boss
and final approver at every gate marked **BOSS**.

Honest scope, as everywhere: personas are deterministic, rule-based
synthetic archetypes — not real customers, not LLMs. Every report
is a directional pre-test, not market research and not a sales
prediction. If a customer asks for more than that, we say no
plainly rather than oversell.

## SLA table (matches [FREE_SCAN.md](FREE_SCAN.md))

| Pack | Price | SLA clock | Starts when |
|---|---|---|---|
| Free Demo Scan | ₹0 / $0 | 3 working days, best effort (self-serve CLI: instant) | Complete free-scan issue received |
| Janata Test | ₹2,999 / $79 | 48 hours | Payment confirmed **and** intake complete |
| Launch Pack | ₹9,999 / $249 | 4 days | Payment confirmed **and** intake complete |
| Scale Retainer | ₹24,999/mo / $599/mo | 24-hour priority per test | Active retainer month + complete intake |

Paid work goes before free work. If an SLA is at risk, tell the
customer before it slips, not after — **BOSS** decides any
goodwill gesture; nobody promises one unilaterally.

## Step 1 — Issue received

1. Read the Free Demo Scan / Paid Report issue. Remember: **GitHub
   issues are public.** If the customer posted anything private
   (phone, email, payment details, unreleased product details),
   reply asking them to edit it out, and move the conversation
   off-issue. Never quote private details back in a public comment.
2. Acknowledge with the pack, the SLA from the table above, and
   what happens next. No payment links in issue comments — ever.
   Anyone posting one is not us, and we say so if it appears.
3. Check the honest-scope acknowledgement is ticked. If not, ask
   for it before doing any work.

## Step 2 — Validate the intake

Convert the issue fields to an intake JSON (see
`examples/intake_example.json` for the exact shape — fictional,
labelled) and validate before promising anything:

```bash
python3 -m janata650 intake --file intake.json --no-record \
    --md-out report.md --json-out report.json
```

- Required: `product`, `category`, `price_inr`, `channel`, `pack`.
  Optional: `claims`, `target_segment`, `currency` (INR/USD).
- Validation errors list **every** problem at once. Send the
  customer the specific missing/invalid fields (field names and
  allowed values only) and pause the SLA clock until the intake
  is complete. Do not guess a price, category, or channel.
- Customer identity fields (`customer_name`, email, phone, …) may
  be present in the intake file; the pipeline reduces them to
  `customer_hash` and never echoes raw identity into the report
  or ledger. Keep the raw intake file private and delete it after
  delivery unless the customer asks us to keep it for a re-test.
- Variants (Janata Test: up to 3; Launch Pack: up to 10) are
  separate intakes/offers, or `compare` runs for A/B pairs. Agree
  the variant list with the customer before running — **BOSS**
  approves variant design on paid packs.

## Step 3 — Quote (paid packs)

```bash
python3 -m janata650 quote --pack janata_test --currency INR
```

Send the quote total and `quote_hash` so the customer can verify
the price against the public catalogue. Taxes, if applicable, are
stated on the invoice; no hidden charges; the open-source core
stays free. The quote is the price — no discounting off-catalogue
without a **BOSS** decision recorded in the ledger/changelog.

## Step 4 — Payment confirmation (manual, off-platform)

- There is **no checkout and no payment integration** in this
  project. Payment is arranged directly with the customer,
  off-issue, by whatever manual method Captain650 and the
  customer agree (e.g. bank transfer / UPI / invoice).
- Work starts only when payment is **actually confirmed received**
  — not promised, not screenshot-only if it can be verified in
  the account. Never invent, assume, or round a payment.
- Record the order only then:

  ```bash
  python3 -m janata650 order --customer "<name>" \
      --pack janata_test --currency INR --paid
  ```

  The order book stores the customer only as a hash. Public
  revenue (`python3 -m janata650 revenue`) moves only for
  `--paid` orders. If payment has not landed, the order is not
  recorded as paid and revenue does not move. Full stop.
- Free scans skip this step entirely.

## Step 5 — Run the pipeline

```bash
python3 -m janata650 intake --file intake.json \
    --md-out report.md --json-out report.json
```

This validates, simulates on the 10,000 personas (seed 650), and
emits the delivery-ready Markdown + JSON report: verdict, demand,
willingness-to-pay curve, price recommendation, best/worst
segments, language slice, top objections with advice, hashes,
honest-scope banner, and the pack-appropriate next step (free
scan → Janata Test upsell; paid → no hard upsell, one soft
retainer mention). By default the run is appended to the public
ledger as an `intake_report` entry containing hashes, pack,
buy %, and verdict only — no product name, no raw identity.
Use `--no-record` for drafts and QA re-runs; record the final
delivered run once.

For variant/A/B work, also run `compare` per pair and include the
compare hash. Do not hand-edit report numbers — if a number looks
wrong, fix the intake or the code (code fixes are public,
ledger + changelog events), then re-run.

## Step 6 — QA checklist (before anything is sent)

- [ ] Report hashes present: offer, result, report, roster; and
      `python3 -m janata650 verify` passes.
- [ ] Re-running the same intake with `--no-record` reproduces
      the identical result/report hash (determinism check).
- [ ] Honest-scope banner present at top and bottom of the
      Markdown; no accuracy, sales, or "real customer" language
      anywhere in the report or the covering message.
- [ ] Fictional labelling: present **only** on samples/examples.
      A real customer report must never carry a fictional label,
      and a sample must never be sent as if it were a customer
      report.
- [ ] Privacy: grep the report files for the customer's raw
      name/email/phone — zero hits. Only `customer_hash` appears.
      Check the ledger entry the same way.
- [ ] Pack fit: variant count within pack limits; free report
      contains no paid-only variant/compare write-up; paid report
      contains no hard upsell.
- [ ] Price/currency in the quote matches what was actually paid.
- [ ] **BOSS** sign-off on the final report for paid packs.
      Builders never approve their own work.

## Step 7 — Deliver

- Free scan: reply on the public issue with buy/maybe/no %, top
  objections, verdict, and the result hash (the issue was public,
  so the answer is public — that is the deal stated in the form).
- Paid report: deliver privately through the channel agreed with
  the customer (never post a paid report, or private offer
  details, in a public issue). Send Markdown + JSON, the hashes,
  and the reproduce command so the customer can verify every
  number with the free CLI.
- State the SLA outcome honestly (met / missed by how much).
- Launch Pack includes 1 follow-up re-test after changes; agree
  what changed and re-run through this same runbook.

## Step 8 — Record revenue (only when actually paid)

Revenue is recorded at Step 4 via the order book, and only for
confirmed payments. After delivery, double-check
`python3 -m janata650 revenue` matches reality: paid orders count
and totals, nothing else. Refunds (Step 9) are recorded as
negative reality, not quietly deleted — the public ledger story
must stay true even when it is unflattering. Revenue was ₹0 / $0
until the first real customer paid; it stays honest after that too.

## Step 9 — Refund / redo policy (draft)

Draft policy, stated plainly. This is not legal advice; Captain650
(**BOSS**) makes the final call on any case, and applicable law
wins over this draft.

- **We made an error** (wrong intake fields run, wrong pack,
  hashes don't reproduce, report not delivered): free redo with
  the corrected intake, or a full refund if the customer prefers.
  Our mistake, our cost.
- **SLA missed** without prior warning: customer may choose a
  free re-test of one extra variant, or a partial refund
  proportional to the delay — **BOSS** decides the amount and
  records it.
- **Customer changed their mind before work started** (payment
  confirmed, pipeline not yet run): full refund.
- **Customer dislikes the verdict**: no refund. The verdict is
  mechanical (published thresholds); a "rework" answer is the
  product working as designed, and the sample report shows this
  before anyone pays. We will happily explain the objections and
  what to change — that conversation is free.
- **Intake was wrong** (customer's price/category/channel):
  one corrected re-run free if caught before delivery; after
  delivery, treated as a new variant under the pack limits.
- Refunds go back by the original payment method where possible,
  and are recorded publicly in aggregate (amount + pack, customer
  as hash only).

## Step 10 — Calibration follow-up ask

After delivery, ask once — politely, no chasing:

> "If you pilot this with real customers, we'd love the outcome
> (sold / didn't, at what price, which segment) for our public
> calibration log. It is anonymised, hash-only, and it is how the
> personas get better. No is a complete answer."

Any outcome shared goes into `docs/CALIBRATION.md` under its rules
(rank order, not absolute %; zero entries until real data exists).
Never pressure, never offer a discount for a positive story, and
never record a calibration entry the customer didn't agree to.

## Escalation — Captain650 boss decisions

Escalate to Captain650 (boss, final approver) before acting on:

- Any price/discount/refund outside this runbook or the catalogue.
- Any request to remove the honest-scope banner, soften a verdict,
  hide a ledger entry, or keep a payment off the books. (Answer
  is no; escalate so the no comes from the boss.)
- Any customer data incident: private details posted publicly,
  raw identity found in a report/ledger, wrong report sent.
  Stop, contain, tell the customer, then fix in public.
- Scoring, threshold, persona, or pricing changes — always
  public ledger + changelog events, never mid-delivery.
- Press, partnership, or bulk/agency deals; anything legal,
  tax, or regulatory; anything that smells like fraud (fake
  payment proof, chargeback threats, impersonation).
- SLA at risk on a paid pack.

When in doubt: pause the clock, tell the customer what is
happening in plain language, and ask the boss. A slow honest
answer beats a fast invented one — that is the whole product.
