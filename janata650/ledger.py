"""Hash-chained public ledger (JSONL).

Every public fact — genesis, roster creation, pricing catalogue,
revenue opening at zero, each recorded simulation (hashes only, no
private data) — is an entry chained to the previous entry's hash.
Anyone can recompute the chain and detect tampering. Entries carry
no wall-clock timestamps: order is by sequence number, so the ledger
is fully reproducible.
"""
import json
import os

from .personas import canonical, sha256_text

GENESIS_PREV = "0" * 64
DEFAULT_LEDGER = os.path.join("data", "ledger.jsonl")


def entry_hash(seq: int, kind: str, payload: dict, prev_hash: str) -> str:
    return sha256_text(canonical({
        "seq": seq, "kind": kind, "payload": payload,
        "prev_hash": prev_hash}))


def make_entry(seq: int, kind: str, payload: dict, prev_hash: str) -> dict:
    return {"seq": seq, "kind": kind, "payload": payload,
            "prev_hash": prev_hash,
            "hash": entry_hash(seq, kind, payload, prev_hash)}


def read_ledger(path: str = DEFAULT_LEDGER) -> list:
    if not os.path.exists(path):
        return []
    entries = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                entries.append(json.loads(line))
    return entries


def append_entry(path: str, kind: str, payload: dict) -> dict:
    entries = read_ledger(path)
    prev = entries[-1]["hash"] if entries else GENESIS_PREV
    entry = make_entry(len(entries), kind, payload, prev)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(canonical(entry) + "\n")
    return entry


def verify_chain(entries: list) -> dict:
    """Recompute every hash and link. Returns a report dict."""
    prev = GENESIS_PREV
    for i, e in enumerate(entries):
        if e.get("seq") != i:
            return {"ok": False, "entries": len(entries),
                    "error": f"seq mismatch at index {i}"}
        if e.get("prev_hash") != prev:
            return {"ok": False, "entries": len(entries),
                    "error": f"prev_hash mismatch at seq {i}"}
        expected = entry_hash(e["seq"], e["kind"], e["payload"], prev)
        if e.get("hash") != expected:
            return {"ok": False, "entries": len(entries),
                    "error": f"hash mismatch at seq {i} (tampered?)"}
        prev = e["hash"]
    return {"ok": True, "entries": len(entries),
            "head_hash": prev if entries else GENESIS_PREV}
