"""Data exports: roster aggregates as CSV or JSON (v1.5.0).

Exports AGGREGATES ONLY — counts and shares per archetype, city
tier, age band, income band, language, channel, segment,
department, mohalla, trust driver, plus mean category affinity.
No individual persona rows, no persona ids, and no personal data:
personas are synthetic archetypes, and even they are only exported
in aggregate. Every count table sums to exactly 10,000 personas
(trust drivers sum to 30,000: each persona carries 3, stated in
the output). Deterministic: same seed = byte-identical export and
identical export_hash, so anyone can recompute and check.
"""
import csv
import io
from collections import Counter

from . import __version__
from .personas import (CATEGORIES, TRUST_DRIVERS, canonical,
                       roster_hash, sha256_text)

HONEST_SCOPE = (
    "Aggregates over 10,000 synthetic rule-based personas — no "
    "individual rows, no persona ids, no personal data. Counts "
    "describe the generated roster, not real Indian consumers; "
    "do not cite them as market statistics.")

# Count tables: export name -> persona field. Each sums to 10,000.
COUNT_TABLES = {
    "by_archetype": "archetype",
    "by_city_tier": "city_tier",
    "by_age_band": "age_band",
    "by_income_band": "income_band",
    "by_language": "language",
    "by_channel": "channel",
    "by_segment": "segment",
    "by_department": "department",
    "by_mohalla": "mohalla_id",
}


def _count_rows(roster, field):
    counts = Counter(str(p[field]) for p in roster)
    n = len(roster)
    # Deterministic order: personas desc, then key asc.
    return [{"key": key, "personas": count,
             "share_pct": round(100.0 * count / n, 2)}
            for key, count in sorted(counts.items(),
                                     key=lambda kv: (-kv[1], kv[0]))]


def build_export(roster: list, seed: int = 650) -> dict:
    n = len(roster)
    tables = {name: _count_rows(roster, field)
              for name, field in COUNT_TABLES.items()}

    # Trust drivers: 3 per persona, so this table sums to 3 * n.
    trust_counts = Counter()
    for p in roster:
        trust_counts.update(p["trust_drivers"])
    tables["by_trust_driver"] = [
        {"key": key, "personas": trust_counts[key],
         "share_pct": round(100.0 * trust_counts[key] / n, 2)}
        for key in sorted(TRUST_DRIVERS,
                          key=lambda k: (-trust_counts[k], k))]

    # Mean category affinity across all personas (0..1 scale).
    affinity_rows = []
    for cat in CATEGORIES:
        mean = sum(p["category_affinities"][cat]
                   for p in roster) / n
        affinity_rows.append({"key": cat, "personas": n,
                              "share_pct": 100.0,
                              "mean_affinity": round(mean, 4)})
    affinity_rows.sort(key=lambda r: (-r["mean_affinity"], r["key"]))
    tables["category_affinity_mean"] = affinity_rows

    export = {
        "format": "captain650-janata-export/1",
        "version": __version__,
        "seed": seed,
        "total_personas": n,
        "roster_hash": roster_hash(roster),
        "tables": tables,
        "table_notes": {
            "count_tables_sum_to": n,
            "by_trust_driver_sums_to": 3 * n,
            "by_trust_driver_note":
                "each persona carries exactly 3 trust drivers, so "
                "personas here counts persona-driver pairs and "
                "share_pct is the % of personas carrying it",
            "category_affinity_mean_note":
                "mean of the 0..1 category affinity over all "
                "personas; personas/share_pct are the full roster",
        },
        "honest_scope": HONEST_SCOPE,
    }
    export["export_hash"] = sha256_text(canonical({
        "seed": seed,
        "roster_hash": export["roster_hash"],
        "tables": tables,
    }))
    return export


def export_csv(export: dict) -> str:
    """Flat CSV: one row per (table, key). Deterministic order."""
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["table", "key", "personas", "share_pct",
                     "mean_affinity"])
    for table in sorted(export["tables"]):
        for row in export["tables"][table]:
            writer.writerow([table, row["key"], row["personas"],
                             row["share_pct"],
                             row.get("mean_affinity", "")])
    return buffer.getvalue()
