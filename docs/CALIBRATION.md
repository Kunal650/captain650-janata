# Calibration: how to check Janata against reality

Janata makes **no accuracy claim**. The personas are transparent,
rule-based archetypes whose affinities are judgement calls,
published in code. This document is how anyone — buyer, critic, or
Captain650 — can measure whether the signals are useful, in public,
without invented numbers.

## The right comparison: rank order, not absolute %

Do **not** compare "Janata said 24.93% buy" with "3.1% of ad clicks
converted" and call the difference error. Synthetic buy % and real
conversion % measure different things on different populations.

Compare **rank order and direction** instead:

1. Pick 2–5 variants you can also test in reality (two prices, two
   channels, two claim sets). Run them through Janata first —
   `compare` for pairs — and **write down the predicted ranking and
   the compare/result hashes before** running the real test. Hashes
   in the ledger (or your own notes with a date) stop hindsight.
2. Run a small real test: a survey to your own audience, a landing
   page A/B, a small ad spend split evenly, a pilot batch in one
   store/city. Small and real beats big and synthetic.
3. Compare: did reality rank the variants in the same order? Did
   the top Janata objection (price / channel / trust / interest)
   match what real customers said? Did the best Janata segment
   respond best in reality?
4. Log the outcome (template below), including when Janata was
   wrong. Misses are data, not embarrassments.

A tool that ranks variants correctly more often than chance is
useful as a pre-test even if its absolute percentages never match
reality. A tool that cannot beat chance should not be sold as a
pre-test at all — and this log is how everyone finds out.

## Public calibration log

**Entries so far: 0.** No customer has reported a real-world outcome
yet, revenue is ₹0, and we will not invent calibration data. The log
starts empty because empty is the truth.

| # | Date | Offer (hash) | Janata prediction (rank/verdict) | Real test (method, n) | Real outcome | Rank match? | Notes |
|---|---|---|---|---|---|---|---|
| — | — | — | — | — | — | — | no entries yet |

New entries are appended as rows here **and** as `calibration`
entries in `data/ledger.jsonl` (hashes and headline outcome only;
customer identity only as a hash, and only with the customer's
permission to publish the outcome).

### Entry template (copy per outcome)

```markdown
| N | YYYY-MM-DD | <offer_hash> | A>B by X pp, verdict test_price |
  landing-page A/B, n=412 | B converted better (4.2% vs 3.6%) |
  NO | Janata over-weighted COD trust for this category |
```

## Rules for changing persona weights

Persona affinities, sensitivities, and scoring weights may change
**only** from logged evidence:

1. **Evidence first.** A weight change must cite calibration-log
   entries above, or published, citable consumer research with the
   source named in the repo. "It felt wrong" is not evidence.
2. **Public event.** Every change lands as a changelog entry plus a
   ledger entry recording what changed, why, and the evidence —
   before or with the code change, never silently after.
3. **Hash break is announced.** Weight changes change the roster
   and/or result hashes. The release notes must say so plainly, and
   old hashes stay in the ledger as history. Reproducibility is
   per-version, forever.
4. **No fitting to one customer.** A single outcome, good or bad,
   never justifies a weight change. Look for repeated patterns
   across entries.
5. **No accuracy marketing.** Until the log has enough entries to
   say something statistical — and even then, with the method
   stated — Janata claims only "directional pre-test". If the log
   ever shows rank-order performance no better than chance, that
   gets published too, and the packs get repriced or withdrawn.

## For buyers

Before paying: run the free CLI on an offer whose real outcome you
already know (a past launch, a price you already tested). If the
ranking and objections look like your reality, a paid pack is a
reasonable bet. If they don't, don't pay — and tell us via an
issue; that is calibration data too.
