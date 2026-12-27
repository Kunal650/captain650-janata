# Earning plan — how Captain650 Janata makes money honestly

## The idea in one line

Founders and D2C brands burn money on stock, ads, and surveys before
knowing whether anyone wants the product at that price. Janata gives
them a ₹2,999, 48-hour, fully reproducible directional answer from
10,000 synthetic Indian customer personas — *before* the big spend.

## Who pays, and why

- **Indie / D2C founders (India-first):** deciding price, pack size,
  channel (quick commerce vs. marketplace vs. local store), and launch
  claims. A wrong first production run costs lakhs; a Janata Test
  costs ₹2,999 and two days.
- **Small brands testing variants:** which of 3 prices / 2 channels /
  4 claim sets has the best demand signal, and in which segments.
- **Agencies / consultants:** a transparent pre-test they can show
  clients, with hashes the client can verify themselves.
- **Global indie makers:** same packs in USD ($79 / $249 / $599/mo),
  for India-market entry questions.

They pay for **done-for-you reporting and judgement**, not for secret
numbers — the core is open source and free, which is exactly why the
numbers are trustworthy.

## Pricing

| Pack | India | Global | Turnaround |
|---|---|---|---|
| Free Demo Scan | ₹0 | $0 | self-serve CLI |
| Janata Test | ₹2,999 | $79 | 48 hours |
| Launch Pack | ₹9,999 | $249 | 4 days |
| Scale Retainer | ₹24,999/mo | $599/mo | ongoing, 24h priority |

Anchoring logic (honest): a traditional consumer survey or a
meaningful ad test typically costs multiples of the Janata Test.
Pricing is low enough for an indie founder's card, high enough that
each order is worth Captain650's review time. Prices are public, in
code (`janata650/earning.py`) and in the ledger; changes are public
events with changelog entries.

## Unit economics (stated assumptions, not promises)

- Compute cost per test: ~zero (deterministic Python on a laptop,
  seconds per run). The real cost is human/agent time: intake,
  variant design, report writing, one review pass.
- Janata Test at ₹2,999: assume ~2 hours of focused work → the pack
  only makes sense if report production is templated and Captain650
  reviews rather than writes from scratch. That templating is the
  first reinvestment from revenue.
- Break-even is trivially low (no inventory, no ads required to
  start); the constraint is **trust and distribution**, not margin.
- No revenue is forecast here. Public revenue starts at ₹0 and the
  ledger will show what actually happens.

## Why this can work

- **Transparency as distribution:** every report carries hashes the
  customer (and their investors) can verify. The free CLI + dashboard
  are the marketing.
- **India-specific personas:** city tiers, languages, channels
  (quick commerce, local store, COD trust) that generic global tools
  ignore.
- **Speed:** 48 hours vs. weeks for panels/surveys.
- **Honest scope:** "directional pre-test" is a claim we can defend
  forever; overclaiming accuracy would kill trust on first contact.

## Risks and competitors (generic)

- **Real research firms / survey panels:** more credible, far slower
  and pricier. We are the cheap first filter, not the replacement.
- **Generic AI persona/chatbot tools:** often opaque, LLM-based,
  non-reproducible, and not India-specific. Our edge is determinism
  and public verification.
- **"Just run ads and see":** the real competitor. Counter: ad tests
  cost money *and* need stock/landing pages; Janata runs before both.
- **Trust risk:** if early customers treat results as predictions,
  disappointment follows. Mitigation: honest scope in every report,
  verdict language that pushes to small real pilots.
- **Calibration risk:** archetype affinities are judgement calls.
  Mitigation: publish them, invite cited corrections, version changes.

## Rules

No fake sales, customers, testimonials, or accuracy claims. Revenue
recorded publicly from zero. Customer identity stored only as a
hash. See [../TRANSPARENCY.md](../TRANSPARENCY.md).
