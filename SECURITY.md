# Security

Captain650 Janata is a local, offline, standard-library-only Python
tool. It makes **no network calls**, holds **no secrets**, and stores
customer identity **only as a hash**.

## Reporting a vulnerability

If you find a security issue — for example a way to tamper with the
ledger undetected, leak a customer identity from the order book, or
make results non-deterministic — please report it privately to the
project owner (Kunal, via the repository) rather than opening a
public issue with exploit details. Captain650 will acknowledge,
fix in the open, and credit the reporter in the changelog unless
they prefer anonymity.

## Scope notes

- The ledger's hash chain detects tampering; it does not prevent
  someone with write access from rewriting the whole chain. Anchor
  the head hash somewhere public (release notes, dashboard) to make
  rewrites evident.
- Quote and result hashes prove *consistency* (same inputs → same
  outputs), not that inputs were wise. Garbage in, gospel out is a
  user error we warn about, not a vulnerability.
