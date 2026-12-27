# Transparency

Captain650 Janata is built in public, for the public. These are the
rules, and the code enforces as many of them as code can.

## What is public

- **All source code** (MIT). No hidden scoring, no secret sauce.
- **The roster**: 10,000 personas generated deterministically from
  seed 650. Anyone can regenerate them and check the roster hash:
  `ce28371b8ae216580b55314e9b1f989071f300b3473e12a082bfda308fa6dde2`
- **The ledger** (`data/ledger.jsonl`): hash-chained entries for
  genesis, roster creation, the pricing catalogue, revenue opening,
  and every recorded simulation. Simulations record hashes and
  headline numbers only — never private customer data.
- **Pricing**: the full catalogue, in code and in the ledger.
- **Revenue**: starts at exactly ₹0 / $0 and only moves when a real
  customer pays. Paid orders are counted publicly; customer identity
  is stored only as a salted hash, never as a name.

## What we will never do

- Fake sales, customers, testimonials, or accuracy claims.
- Claim personas are real people or LLMs. They are deterministic
  rule-based archetypes.
- Model caste, religion, politics, or health attributes.
- Quietly change scoring rules, thresholds, or prices. Changes land
  as new ledger entries and changelog entries, in the open.
- Sell the open-source core. It is free forever; paid packs sell
  done-for-you reporting and judgement, not secret numbers.

## Verify us

```bash
python3 -m janata650 verify     # ledger chain + roster recomputation
python3 -m janata650 demo       # result hash must match the ledger
python3 -m unittest discover -s tests -v
```

Full walkthrough: [docs/AUDIT.md](docs/AUDIT.md).
