# Contributing

Welcome. Captain650 Janata is open source (MIT) and built in public.

## Ground rules

1. **Honesty first.** No fake data, sales, customers, or accuracy
   claims. Personas are synthetic archetypes — say so wherever it
   matters.
2. **Determinism is sacred.** Same seed + same offer must always give
   the identical result hash. No wall-clock timestamps, no unseeded
   randomness, no network calls, no new dependencies (stdlib only).
3. **No sensitive attributes.** Never add caste, religion, politics,
   health, or similar attributes to personas.
4. **Builders don't approve their own work.** Captain650 (boss) or a
   reviewer who didn't write the change approves it.
5. **Scoring/price changes are public events.** Update the changelog,
   and note the change for the ledger.

## Workflow

```bash
python3 -m unittest discover -s tests -v   # all tests must pass
python3 -m janata650 verify                # ledger must verify
```

- Keep changes small and explain the *why* in your pull request.
- New behaviour needs a test. Bug fixes need a regression test.
- Match the existing style: plain Python, docstrings that state the
  honest scope, no cleverness for its own sake.

## Good first contributions

- New example offers in `examples/` with expected outputs.
- Better archetype affinity calibration **with citable sources**.
- Report/documentation translations (Hindi and regional languages).
- Dashboard accessibility improvements (keep it self-contained).
