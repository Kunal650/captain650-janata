"""Benchmark: real measured timings for the core operations (v1.5.0).

Measures, on this machine, with time.perf_counter:
  - roster generation (10,000 deterministic personas)
  - one full 10,000-persona simulation (incl. the 8-point
    willingness-to-pay curve, i.e. 90,000 persona scorings)
  - one A/B compare (two offers, same 10,000 personas)
  - public ledger verification (read + hash-chain recompute)

Honest scope: these numbers measure deterministic coordination and
rule-based scoring cost in pure Python — NOT model inference. There
are no LLMs in the loop, so nothing here says anything about AI
model speed or quality. Timings are machine-dependent and vary run
to run; they are therefore never hashed and never recorded in the
public ledger. The result/compare hashes in the output ARE
deterministic and must match the ledger on any machine.
"""
import platform
import statistics
import time

from . import __version__
from .compare import compare_offers
from .dashboard import DEMO_OFFER
from .ledger import DEFAULT_LEDGER, read_ledger, verify_chain
from .personas import generate_roster, roster_hash
from .simulate import PRICE_MULTIPLIERS, run_simulation

HONEST_SCOPE = (
    "Timings measure deterministic roster generation, rule-based "
    "scoring, and hash-chain verification in pure Python on this "
    "machine. They are coordination/scoring cost, not model "
    "inference: no LLMs run here. Timings vary by machine and run, "
    "so they are never hashed or ledger-recorded; the hashes in "
    "this output are deterministic and must match the ledger.")


def _timed(fn, repeat):
    """Run fn `repeat` times; return (last_result, timing dict)."""
    samples_ms = []
    result = None
    for _ in range(repeat):
        start = time.perf_counter()
        result = fn()
        samples_ms.append((time.perf_counter() - start) * 1000.0)
    return result, {
        "repeat": repeat,
        "ms_min": round(min(samples_ms), 2),
        "ms_median": round(statistics.median(samples_ms), 2),
        "ms_max": round(max(samples_ms), 2),
        "samples_ms": [round(s, 2) for s in samples_ms],
    }


def run_benchmark(seed: int = 650,
                  ledger_path: str = DEFAULT_LEDGER,
                  repeat: int = 3) -> dict:
    if not isinstance(repeat, int) or isinstance(repeat, bool) \
            or repeat < 1:
        raise ValueError("repeat must be a positive integer")

    roster, roster_timing = _timed(lambda: generate_roster(seed),
                                   repeat)
    n = len(roster)

    sim, sim_timing = _timed(
        lambda: run_simulation(roster, DEMO_OFFER), repeat)
    scorings = n * (1 + len(PRICE_MULTIPLIERS))

    variant = dict(DEMO_OFFER, price_inr=249)
    compare, compare_timing = _timed(
        lambda: compare_offers(roster, DEMO_OFFER, variant), repeat)

    def _verify():
        return verify_chain(read_ledger(ledger_path))

    chain, ledger_timing = _timed(_verify, repeat)

    def per_second(count, timing):
        median_s = timing["ms_median"] / 1000.0
        return round(count / median_s) if median_s > 0 else None

    return {
        "format": "captain650-janata-benchmark/1",
        "version": __version__,
        "seed": seed,
        "personas": n,
        "machine": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "note": "timings are machine-dependent; compare "
                    "hashes, not milliseconds, across machines",
        },
        "roster_generation": {
            **roster_timing,
            "personas_generated": n,
            "personas_per_second_at_median":
                per_second(n, roster_timing),
            "roster_hash": roster_hash(roster),
        },
        "simulation_10k": {
            **sim_timing,
            "offer": DEMO_OFFER["product_name"],
            "personas_scored": n,
            "wtp_price_points": len(PRICE_MULTIPLIERS),
            "total_persona_scorings": scorings,
            "scorings_per_second_at_median":
                per_second(scorings, sim_timing),
            "buy_pct": sim["demand"]["buy_pct"],
            "result_hash": sim["result_hash"],
        },
        "compare_ab": {
            **compare_timing,
            "offers_compared": 2,
            "personas_per_offer": n,
            "winner": compare["winner"],
            "margin_buy_pp": compare["margin_buy_pp"],
            "compare_hash": compare["compare_hash"],
        },
        "ledger_verify": {
            **ledger_timing,
            "entries": chain["entries"],
            "ok": chain["ok"],
            "head_hash": chain.get("head_hash"),
        },
        "total_ms_median": round(
            roster_timing["ms_median"] + sim_timing["ms_median"]
            + compare_timing["ms_median"]
            + ledger_timing["ms_median"], 2),
        "honest_scope": HONEST_SCOPE,
    }
