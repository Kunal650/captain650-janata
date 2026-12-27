# Launch status — what is live, what is not

Public status page for Captain650 Janata, updated with each release.
Every claim below says how to verify it. If a claim here and reality
ever disagree, reality wins and this page gets corrected in the open.

Last updated: v1.7.0 (truth update + launch-week readiness).

## Live now

- **Source code (public, MIT):**
  <https://github.com/Kunal650/captain650-janata>
  Verify: open it. The README, code, tests, examples, and
  `data/ledger.jsonl` are all there.
- **Public dashboard (GitHub Pages):**
  <https://kunal650.github.io/captain650-janata/>
  Built from the `docs/` folder on the `main` branch; the same page
  is generated locally by `python3 -m janata650 dashboard` as
  `docs/index.html`, so what you see is what the code produces.
- **CI on GitHub:** `.github/workflows/ci.yml` is present in the
  GitHub repository and runs the test suite plus ledger
  verification on push and pull request:
  <https://github.com/Kunal650/captain650-janata/actions>
  Honest phrasing: CI *runs* on GitHub — check the Actions tab for
  the latest run's actual result; this page does not claim a green
  badge it has not verified. (The workflow file lives on GitHub;
  it is intentionally not duplicated in every local checkout.)
- **Launch announcement:**
  [issue #1](https://github.com/Kunal650/captain650-janata/issues/1)
  — free demo scans open, pricing, sample report, and Hinglish FAQ
  linked, honest scope and ₹0 revenue stated.
- **Free-scan intake is open:** open a Free Demo Scan issue from the
  template:
  <https://github.com/Kunal650/captain650-janata/issues/new?template=free-scan.yml>
  Warning, repeated from the form itself: GitHub issues are
  **public** — never post anything private there. The self-serve
  CLI is fully private, and paid reports can stay private. Funnel
  details: [FREE_SCAN.md](FREE_SCAN.md).
- **Paid packs are orderable** (Janata Test ₹2,999 / $79, Launch
  Pack ₹9,999 / $249, Scale Retainer ₹24,999/mo / $599/mo) via the
  Paid Report issue template or a verifiable CLI quote
  (`python3 -m janata650 quote --pack janata_test`). Payment is
  manual and off-platform; there is no checkout on any page here.
- **Transparency ledger:** hash-chained, in `data/ledger.jsonl`.
  Verify: `python3 -m janata650 verify` must print `"ok": true`
  (20 entries at v1.7.0), and
  `python3 -m janata650 demo` must reproduce the recorded result
  hash. Full walkthrough: [AUDIT.md](AUDIT.md).

## Not yet true (said plainly)

- **No customers yet.** Nobody has bought a Janata Test, Launch
  Pack, or retainer as of this update.
- **Revenue is exactly ₹0 / $0**, 0 paid orders. Verify:
  `python3 -m janata650 revenue`. It only moves when a real payment
  is confirmed, and then it moves in the open.
- **Calibration log is empty** — zero entries, no accuracy claim.
  Janata is a directional pre-test with deterministic rule-based
  personas, not LLMs and not real customers; it does not replace
  real research. Method and empty log: [CALIBRATION.md](CALIBRATION.md).
- **Product Hunt launch is planned, not done** — target Saturday
  9 January 2027 (IST afternoon). Until a launch page exists, this
  line stays in the "not yet" list. No upvote asks, ever.
- **No hosted demo-scan web form yet** — the CLI and GitHub issue
  intake are the free routes today; the dashboard is read-only.
- **Outreach is drafts, not sends.** Copy lives in
  [OUTREACH.md](OUTREACH.md); nothing is sent automatically, and no
  draft claims customers or accuracy we do not have.

## How to verify any claim on this page

1. Code, ledger, revenue: clone the repo and run
   `python3 -m janata650 verify`, `python3 -m janata650 revenue`,
   and `python3 -m unittest discover -s tests`.
2. Dashboard: open the Pages URL above, then regenerate
   `docs/index.html` locally and compare.
3. CI: open the Actions tab and read the latest run yourself.
4. Launch/intake: open issue #1 and the issue templates.
5. Anything that cannot be verified this way should be treated as
   unproven — including by us.
