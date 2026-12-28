"""Command line interface: python3 -m janata650 <command>"""
import argparse
import json
import os
import sys

from . import DEFAULT_SEED, __version__
from .benchmark import run_benchmark
from .compare import compare_offers
from .copy import generate_copy
from .dashboard import DEMO_OFFER, write_dashboard
from .earning import catalogue, quote, record_order, revenue_summary
from .explore import explore_offer
from .export import build_export, export_csv
from .intake import build_intake_report, render_intake_markdown
from .ledger import DEFAULT_LEDGER, append_entry, read_ledger, verify_chain
from .personas import generate_roster, roster_hash, roster_summary
from .report import write_sample_report
from .simulate import run_simulation


def _print(obj):
    print(json.dumps(obj, indent=2, ensure_ascii=False))


def _load_offer(args):
    if args.offer:
        with open(args.offer, encoding="utf-8") as fh:
            return json.load(fh)
    return {
        "product_name": args.name,
        "category": args.category,
        "price_inr": args.price,
        "channel": args.channel,
        "claims": [c.strip() for c in args.claims.split(",") if c.strip()],
        "target_segment": args.target,
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="janata650",
        description="Captain650 Janata: 10,000 synthetic Indian customer "
                    "personas market-test your offer. Deterministic, "
                    "open source, fully transparent.")
    parser.add_argument("--version", action="version",
                        version=f"janata650 {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("demo", help="run the built-in example market test")
    p.add_argument("--seed", type=int, default=DEFAULT_SEED)

    p = sub.add_parser("roster", help="summarise the 10,000 personas")
    p.add_argument("--seed", type=int, default=DEFAULT_SEED)

    p = sub.add_parser("test", help="market-test an offer")
    p.add_argument("--offer", help="path to offer JSON file")
    p.add_argument("--name", default="Unnamed product")
    p.add_argument("--category", default="food_beverage")
    p.add_argument("--price", type=float, default=299)
    p.add_argument("--channel", default="online_marketplace")
    p.add_argument("--claims", default="",
                   help="comma-separated, e.g. cod,free_delivery,discount")
    p.add_argument("--target", default=None,
                   help="target archetype/segment/city tier (optional)")
    p.add_argument("--seed", type=int, default=DEFAULT_SEED)
    p.add_argument("--ledger", default=DEFAULT_LEDGER)
    p.add_argument("--no-record", action="store_true",
                   help="do not append this run to the public ledger")

    p = sub.add_parser(
        "compare",
        help="A/B compare two offers on the same 10,000 personas "
             "(the Launch Pack engine)")
    p.add_argument("--offer-a", required=True,
                   help="path to offer A JSON file")
    p.add_argument("--offer-b", required=True,
                   help="path to offer B JSON file")
    p.add_argument("--seed", type=int, default=DEFAULT_SEED)
    p.add_argument("--ledger", default=DEFAULT_LEDGER)
    p.add_argument("--no-record", action="store_true",
                   help="do not append this run to the public ledger")

    p = sub.add_parser(
        "explore",
        help="what-if variant explorer: price ladder, channel, "
             "claim and target variants of one offer, ranked by "
             "buy %% and revenue proxy (the Launch Pack engine)")
    p.add_argument("--offer", required=True,
                   help="path to base offer JSON file")
    p.add_argument("--seed", type=int, default=DEFAULT_SEED)
    p.add_argument("--ledger", default=DEFAULT_LEDGER)
    p.add_argument("--no-record", action="store_true",
                   help="do not append this run to the public ledger")

    p = sub.add_parser(
        "copy",
        help="objection-to-copy generator: honest copy angles per "
             "top objection, with guardrails and banned patterns "
             "(the Launch Pack deliverable)")
    p.add_argument("--offer", required=True,
                   help="path to offer JSON file")
    p.add_argument("--seed", type=int, default=DEFAULT_SEED)
    p.add_argument("--ledger", default=DEFAULT_LEDGER)
    p.add_argument("--no-record", action="store_true",
                   help="do not append this run to the public ledger")

    p = sub.add_parser("verify",
                       help="verify ledger chain + recompute roster")
    p.add_argument("--seed", type=int, default=DEFAULT_SEED)
    p.add_argument("--ledger", default=DEFAULT_LEDGER)

    p = sub.add_parser("dashboard", help="generate docs/index.html")
    p.add_argument("--seed", type=int, default=DEFAULT_SEED)
    p.add_argument("--out", default=os.path.join("docs", "index.html"))
    p.add_argument("--ledger", default=DEFAULT_LEDGER)

    p = sub.add_parser(
        "sample-report",
        help="generate the free sample Janata Test report "
             "(fictional product, clearly labelled)")
    p.add_argument("--seed", type=int, default=DEFAULT_SEED)
    p.add_argument("--md-out",
                   default=os.path.join("docs", "SAMPLE_REPORT.md"))
    p.add_argument("--html-out",
                   default=os.path.join("docs", "sample-report.html"))

    p = sub.add_parser(
        "intake",
        help="validate a free-scan/paid-report intake JSON and emit "
             "a delivery-ready report (Markdown + JSON)")
    p.add_argument("--file",
                   help="path to intake JSON file ('-' or omitted: "
                        "read stdin)")
    p.add_argument("--format", default="json",
                   choices=["json", "markdown"],
                   help="stdout format (default json)")
    p.add_argument("--md-out", help="also write Markdown report here")
    p.add_argument("--json-out", help="also write JSON report here")
    p.add_argument("--seed", type=int, default=DEFAULT_SEED)
    p.add_argument("--ledger", default=DEFAULT_LEDGER)
    p.add_argument("--no-record", action="store_true",
                   help="do not append this run to the public ledger")

    p = sub.add_parser(
        "benchmark",
        help="real measured timings: roster, 10k simulation, "
             "compare, ledger verify (coordination/scoring cost, "
             "not model inference)")
    p.add_argument("--seed", type=int, default=DEFAULT_SEED)
    p.add_argument("--ledger", default=DEFAULT_LEDGER)
    p.add_argument("--repeat", type=int, default=3,
                   help="runs per operation (default 3)")

    p = sub.add_parser(
        "export",
        help="export roster aggregates (segment/language/etc "
             "tables, aggregates only) as CSV or JSON")
    p.add_argument("--format", default="json",
                   choices=["csv", "json"])
    p.add_argument("--seed", type=int, default=DEFAULT_SEED)
    p.add_argument("--out", help="write to this file instead "
                                  "of stdout")

    p = sub.add_parser("quote", help="deterministic price quote")
    p.add_argument("--pack", required=True,
                   choices=sorted(catalogue()))
    p.add_argument("--currency", default="INR", choices=["INR", "USD"])
    p.add_argument("--quantity", type=int, default=1)

    p = sub.add_parser("packs", help="show the pricing catalogue")

    p = sub.add_parser("revenue", help="public revenue summary (from zero)")
    p.add_argument("--orders",
                   default=os.path.join("data", "orders.jsonl"))

    p = sub.add_parser("order",
                       help="record an order (customer stored as hash)")
    p.add_argument("--customer", required=True)
    p.add_argument("--pack", required=True, choices=sorted(catalogue()))
    p.add_argument("--currency", default="INR", choices=["INR", "USD"])
    p.add_argument("--quantity", type=int, default=1)
    p.add_argument("--paid", action="store_true")
    p.add_argument("--orders",
                   default=os.path.join("data", "orders.jsonl"))

    args = parser.parse_args(argv)
    try:
        if args.command == "demo":
            _print(run_simulation(generate_roster(args.seed), DEMO_OFFER))
        elif args.command == "roster":
            _print(roster_summary(generate_roster(args.seed)))
        elif args.command == "test":
            roster = generate_roster(args.seed)
            result = run_simulation(roster, _load_offer(args))
            if not args.no_record:
                entry = append_entry(args.ledger, "simulation", {
                    "seed": args.seed,
                    "roster_hash": roster_hash(roster),
                    "offer_hash": result["offer_hash"],
                    "result_hash": result["result_hash"],
                    "buy_pct": result["demand"]["buy_pct"],
                    "verdict": result["captain650_verdict"]["code"],
                })
                result["ledger_entry"] = {"seq": entry["seq"],
                                          "hash": entry["hash"]}
            _print(result)
        elif args.command == "compare":
            with open(args.offer_a, encoding="utf-8") as fh:
                offer_a = json.load(fh)
            with open(args.offer_b, encoding="utf-8") as fh:
                offer_b = json.load(fh)
            roster = generate_roster(args.seed)
            result = compare_offers(roster, offer_a, offer_b)
            if not args.no_record:
                entry = append_entry(args.ledger, "compare", {
                    "seed": args.seed,
                    "roster_hash": roster_hash(roster),
                    "offer_a_hash": result["offer_a"]["offer_hash"],
                    "offer_b_hash": result["offer_b"]["offer_hash"],
                    "result_a_hash": result["offer_a"]["result_hash"],
                    "result_b_hash": result["offer_b"]["result_hash"],
                    "compare_hash": result["compare_hash"],
                    "winner": result["winner"],
                    "margin_buy_pp": result["margin_buy_pp"],
                })
                result["ledger_entry"] = {"seq": entry["seq"],
                                          "hash": entry["hash"]}
            _print(result)
        elif args.command == "explore":
            with open(args.offer, encoding="utf-8") as fh:
                base_offer = json.load(fh)
            roster = generate_roster(args.seed)
            result = explore_offer(roster, base_offer)
            if not args.no_record:
                entry = append_entry(args.ledger, "explore", {
                    "seed": args.seed,
                    "roster_hash": roster_hash(roster),
                    "base_offer_hash": result["base_offer_hash"],
                    "explore_hash": result["explore_hash"],
                    "variant_count": result["variant_count"],
                    "base_buy_pct": result["variants"][0]
                    ["demand"]["buy_pct"],
                    "best_variant_id":
                        result["best_variant"]["variant_id"],
                    "best_buy_pct": result["best_variant"]["buy_pct"],
                })
                result["ledger_entry"] = {"seq": entry["seq"],
                                          "hash": entry["hash"]}
            _print(result)
        elif args.command == "copy":
            with open(args.offer, encoding="utf-8") as fh:
                copy_offer = json.load(fh)
            roster = generate_roster(args.seed)
            result = generate_copy(roster, copy_offer)
            if not args.no_record:
                entry = append_entry(args.ledger, "copy", {
                    "seed": args.seed,
                    "roster_hash": roster_hash(roster),
                    "offer_hash": result["offer_hash"],
                    "result_hash": result["result_hash"],
                    "copy_hash": result["copy_hash"],
                    "buy_pct": result["demand"]["buy_pct"],
                    "verdict": result["verdict"]["code"],
                    "angle_count": len(result["angles"]),
                    "top_objection": (result["angles"][0]
                                      ["objection"]
                                      if result["angles"]
                                      else None),
                })
                result["ledger_entry"] = {"seq": entry["seq"],
                                          "hash": entry["hash"]}
            _print(result)
        elif args.command == "verify":
            entries = read_ledger(args.ledger)
            chain = verify_chain(entries)
            roster = generate_roster(args.seed)
            rh = roster_hash(roster)
            recorded = [e["payload"].get("roster_hash") for e in entries
                        if e["kind"] in ("roster", "simulation")]
            report = {
                "ledger": chain,
                "seed": args.seed,
                "personas_recomputed": len(roster),
                "roster_hash_recomputed": rh,
                "roster_hash_matches_ledger": all(
                    h == rh for h in recorded) if recorded else None,
            }
            report["ok"] = bool(chain["ok"] and
                                report["roster_hash_matches_ledger"]
                                is not False)
            _print(report)
            return 0 if report["ok"] else 1
        elif args.command == "dashboard":
            path = write_dashboard(args.out, args.seed, args.ledger)
            print(f"Dashboard written to {path}")
        elif args.command == "sample-report":
            _print(write_sample_report(args.md_out, args.html_out,
                                       args.seed))
        elif args.command == "intake":
            if args.file and args.file != "-":
                with open(args.file, encoding="utf-8") as fh:
                    raw_intake = json.load(fh)
            else:
                raw_intake = json.load(sys.stdin)
            roster = generate_roster(args.seed)
            report = build_intake_report(roster, raw_intake,
                                         args.seed)
            markdown = render_intake_markdown(report)
            if not args.no_record:
                entry = append_entry(args.ledger, "intake_report", {
                    "seed": args.seed,
                    "roster_hash": report["roster_hash"],
                    "offer_hash": report["offer_hash"],
                    "result_hash": report["result_hash"],
                    "report_hash": report["report_hash"],
                    "pack": report["intake"]["pack"],
                    "currency": report["intake"]["currency"],
                    "buy_pct": report["demand"]["buy_pct"],
                    "verdict": report["verdict"]["code"],
                    "fictional": report["fictional"],
                    "customer_hash":
                        report["intake"]["customer_hash"],
                })
                report["ledger_entry"] = {"seq": entry["seq"],
                                          "hash": entry["hash"]}
            for path, text in ((args.md_out, markdown),
                               (args.json_out, json.dumps(
                                   report, indent=2,
                                   ensure_ascii=False) + "\n")):
                if path:
                    parent = os.path.dirname(os.path.abspath(path))
                    os.makedirs(parent, exist_ok=True)
                    with open(path, "w", encoding="utf-8") as fh:
                        fh.write(text)
            if args.format == "markdown":
                print(markdown, end="")
            else:
                _print(report)
        elif args.command == "benchmark":
            _print(run_benchmark(args.seed, args.ledger,
                                 args.repeat))
        elif args.command == "export":
            export = build_export(generate_roster(args.seed),
                                  args.seed)
            if args.format == "csv":
                text = export_csv(export)
            else:
                text = json.dumps(export, indent=2,
                                  ensure_ascii=False) + "\n"
            if args.out:
                parent = os.path.dirname(
                    os.path.abspath(args.out))
                os.makedirs(parent, exist_ok=True)
                with open(args.out, "w", encoding="utf-8",
                          newline="") as fh:
                    fh.write(text)
                print(f"Export written to {args.out} "
                      f"(export_hash {export['export_hash']})")
            else:
                print(text, end="")
        elif args.command == "quote":
            _print(quote(args.pack, args.currency, args.quantity))
        elif args.command == "packs":
            _print(catalogue())
        elif args.command == "revenue":
            _print(revenue_summary(args.orders))
        elif args.command == "order":
            _print(record_order(args.orders, args.customer, args.pack,
                                args.currency, args.quantity, args.paid))
    except (ValueError, FileNotFoundError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
