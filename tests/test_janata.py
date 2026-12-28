import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from janata650.benchmark import run_benchmark
from janata650.compare import compare_offers
from janata650.copy import (BANNED_PATTERNS, CHECKED_FIELDS,
                            find_banned_patterns, generate_copy)
from janata650.dashboard import DEMO_OFFER, build_dashboard
from janata650.earning import (catalogue, customer_hash, quote,
                               record_order, revenue_summary)
from janata650.explore import (ADDABLE_CLAIMS, CLAIM_WARNING,
                               explore_offer, generate_variants)
from janata650.export import COUNT_TABLES, build_export, export_csv
from janata650.intake import (build_intake_report, next_step,
                              render_intake_markdown,
                              validate_intake)
from janata650.ledger import (append_entry, make_entry, read_ledger,
                              verify_chain, GENESIS_PREV)
from janata650.personas import (ARCHETYPES, CHANNELS, CITY_TIERS,
                               LANGUAGES, TRUST_DRIVERS, canonical,
                               generate_roster, roster_hash,
                               sha256_text)
from janata650.report import (FICTIONAL_LABEL, SAMPLE_OFFER,
                              build_sample_report,
                              price_recommendation, render_html,
                              render_markdown)
from janata650.simulate import (MIN_CELL_PERSONAS,
                                run_simulation, score_persona,
                                validate_offer)

OFFER = {"product_name": "Test Snack", "category": "food_beverage",
         "price_inr": 299, "channel": "quick_commerce",
         "claims": ["discount", "free_delivery"], "target_segment": None}


class RosterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.roster = generate_roster(650)

    def test_exactly_10000(self):
        self.assertEqual(len(self.roster), 10000)

    def test_100_mohallas_100_each(self):
        from collections import Counter
        counts = Counter(p["mohalla_id"] for p in self.roster)
        self.assertEqual(len(counts), 100)
        self.assertTrue(all(v == 100 for v in counts.values()))

    def test_deterministic(self):
        self.assertEqual(roster_hash(generate_roster(650)),
                         roster_hash(self.roster))

    def test_different_seed_differs(self):
        self.assertNotEqual(roster_hash(generate_roster(651)),
                            roster_hash(self.roster))

    def test_no_sensitive_attributes(self):
        banned = {"caste", "religion", "politics", "health", "gender"}
        for p in self.roster[:200]:
            self.assertFalse(banned & set(p.keys()))

    def test_hierarchy(self):
        depts = {p["department"] for p in self.roster}
        captains = {p["captain"] for p in self.roster}
        self.assertEqual(len(depts), 10)
        self.assertEqual(len(captains), 100)


class SimulationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.roster = generate_roster(650)
        cls.result = run_simulation(cls.roster, OFFER)

    def test_votes_sum_to_10000(self):
        d = self.result["demand"]
        self.assertEqual(d["buy"] + d["maybe"] + d["no"], 10000)
        self.assertAlmostEqual(
            d["buy_pct"] + d["maybe_pct"] + d["no_pct"], 100.0, places=1)

    def test_deterministic_result_hash(self):
        again = run_simulation(self.roster, OFFER)
        self.assertEqual(again["result_hash"], self.result["result_hash"])

    def test_score_bounds(self):
        offer = validate_offer(OFFER)
        for p in self.roster[::37]:
            score, _ = score_persona(p, offer)
            self.assertGreaterEqual(score, 0)
            self.assertLessEqual(score, 100)

    def test_price_curve_monotonic_non_increasing(self):
        curve = self.result["willingness_to_pay_curve"]
        pcts = [c["buy_pct"] for c in curve]
        self.assertEqual(pcts, sorted(pcts, reverse=True))

    def test_higher_price_never_helps(self):
        expensive = dict(OFFER, price_inr=2999)
        r = run_simulation(self.roster, expensive)
        self.assertLess(r["demand"]["buy_pct"],
                        self.result["demand"]["buy_pct"])

    def test_verdict_thresholds_stated(self):
        v = self.result["captain650_verdict"]
        self.assertIn(v["code"], ("launch", "test_price", "rework"))
        self.assertEqual(v["thresholds"]["launch_buy_pct_gte"], 35.0)

    def test_invalid_offer_rejected(self):
        with self.assertRaises(ValueError):
            validate_offer({"product_name": "x", "category": "nope",
                            "price_inr": 10})
        with self.assertRaises(ValueError):
            validate_offer({"product_name": "x",
                            "category": "fashion", "price_inr": -5})


class LedgerTests(unittest.TestCase):
    def test_chain_and_tamper_detection(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "ledger.jsonl")
            append_entry(path, "genesis", {"project": "test"})
            append_entry(path, "revenue_opening", {"revenue_inr": 0})
            entries = read_ledger(path)
            self.assertTrue(verify_chain(entries)["ok"])
            entries[1]["payload"]["revenue_inr"] = 999999
            self.assertFalse(verify_chain(entries)["ok"])

    def test_genesis_link(self):
        e = make_entry(0, "genesis", {}, GENESIS_PREV)
        self.assertEqual(e["prev_hash"], "0" * 64)
        self.assertTrue(verify_chain([e])["ok"])


class EarningTests(unittest.TestCase):
    def test_catalogue_prices(self):
        packs = catalogue()
        self.assertEqual(packs["demo_scan"]["price_inr"], 0)
        self.assertEqual(packs["janata_test"]["price_inr"], 2999)
        self.assertEqual(packs["launch_pack"]["price_usd"], 249)
        self.assertEqual(packs["scale_retainer"]["recurring"], "monthly")

    def test_quote_deterministic(self):
        self.assertEqual(quote("janata_test", "INR"),
                         quote("janata_test", "INR"))
        self.assertEqual(quote("launch_pack", "USD", 2)["total"], 498)

    def test_quote_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            quote("nope")
        with self.assertRaises(ValueError):
            quote("janata_test", "EUR")

    def test_order_privacy_and_revenue_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "orders.jsonl")
            self.assertEqual(revenue_summary(path)["revenue_inr"], 0)
            record_order(path, "Priya Sharma Secret", "janata_test",
                         "INR", paid=True)
            raw = open(path, encoding="utf-8").read()
            self.assertNotIn("Priya", raw)
            self.assertNotIn("Sharma", raw)
            summary = revenue_summary(path)
            self.assertEqual(summary["revenue_inr"], 2999)
            self.assertEqual(summary["paid_orders"], 1)

    def test_unpaid_order_not_revenue(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "orders.jsonl")
            record_order(path, "Someone", "launch_pack", "INR",
                         paid=False)
            self.assertEqual(revenue_summary(path)["revenue_inr"], 0)


class DashboardTests(unittest.TestCase):
    def test_dashboard_self_contained(self):
        html_doc = build_dashboard(650, ledger_path="/nonexistent/x.jsonl")
        self.assertIn("10,000", html_doc)
        self.assertNotIn("http://", html_doc)
        self.assertNotIn("https://", html_doc)
        self.assertIn("₹0", html_doc)

    def test_dashboard_selling_sections(self):
        html_doc = build_dashboard(650, ledger_path="/nonexistent/x.jsonl")
        self.assertIn("sample-report.html", html_doc)
        self.assertIn("SAMPLE_REPORT.md", html_doc)
        self.assertIn("fictional product", html_doc)
        self.assertIn("How to order", html_doc)
        self.assertIn("quote --pack janata_test", html_doc)
        self.assertIn("no fake", html_doc)
        self.assertIn("OUTREACH.md", html_doc)
        # Pricing section shows what each pack includes + turnaround.
        self.assertIn("48 hours", html_doc)
        self.assertIn("₹2,999", html_doc)
        self.assertIn("FREE_SCAN.md", html_doc)
        self.assertIn("CALIBRATION.md", html_doc)
        self.assertIn("compare --offer-a", html_doc)
        self.assertIn("zero entries", html_doc)


class SampleReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_sample_report(650)
        cls.markdown = render_markdown(cls.report)
        cls.html_doc = render_html(cls.report)

    def test_deterministic_hashes(self):
        again = build_sample_report(650)
        self.assertEqual(again["result_hash"],
                         self.report["result_hash"])
        self.assertEqual(again["report_hash"],
                         self.report["report_hash"])
        self.assertEqual(render_markdown(again), self.markdown)

    def test_fictional_labelling_every_section(self):
        self.assertTrue(self.report["fictional"])
        # Banner repeats per section in both renderings.
        self.assertGreaterEqual(self.markdown.count(FICTIONAL_LABEL), 9)
        self.assertGreaterEqual(self.html_doc.count(FICTIONAL_LABEL), 9)
        self.assertIn("Fictional:", self.markdown)
        self.assertIn("no customer paid", self.markdown)

    def test_report_contents(self):
        r = self.report
        self.assertEqual(r["personas"], 10000)
        d = r["demand"]
        self.assertEqual(d["buy"] + d["maybe"] + d["no"], 10000)
        self.assertIn(r["verdict"]["code"],
                      ("launch", "test_price", "rework"))
        self.assertEqual(len(r["price_recommendation"]["curve"]), 8)
        self.assertTrue(r["best_segments"])
        self.assertTrue(r["worst_segments"])
        self.assertTrue(r["top_objections"])
        self.assertTrue(all(o["advice"]
                            for o in r["top_objections"]))
        self.assertEqual(len(r["variants"]), 5)
        self.assertIn("What the paid report adds", self.markdown)
        self.assertIn("Honest limitations", self.markdown)
        self.assertIn("₹2,999", self.markdown)
        self.assertIn(r["result_hash"], self.markdown)
        self.assertIn(r["result_hash"], self.html_doc)

    def test_html_self_contained(self):
        self.assertNotIn("http://", self.html_doc)
        self.assertNotIn("https://", self.html_doc)

    def test_price_recommendation_logic(self):
        rec = price_recommendation({
            "offer": {"price_inr": 100.0},
            "demand": {"buy_pct": 10.0},
            "willingness_to_pay_curve": [
                {"price_inr": 50.0, "multiplier": 0.5,
                 "buy_pct": 40.0},
                {"price_inr": 100.0, "multiplier": 1.0,
                 "buy_pct": 10.0}]})
        self.assertEqual(
            rec["highest_price_at_launch_threshold_inr"], 50.0)
        self.assertIn("₹50", rec["advice"])


class CompareTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.roster = generate_roster(650)
        cls.cheaper = dict(OFFER, price_inr=199)
        cls.result = compare_offers(cls.roster, OFFER, cls.cheaper)

    def test_deterministic_compare_hash(self):
        again = compare_offers(self.roster, OFFER, self.cheaper)
        self.assertEqual(again["compare_hash"],
                         self.result["compare_hash"])
        self.assertEqual(again["winner"], self.result["winner"])

    def test_cheaper_offer_wins(self):
        r = self.result
        self.assertEqual(r["winner"], "b")
        self.assertGreater(r["margin_buy_pp"], 0)
        self.assertGreater(r["offer_b"]["demand"]["buy_pct"],
                           r["offer_a"]["demand"]["buy_pct"])
        self.assertEqual(r["personas"], 10000)

    def test_winner_flips_with_argument_order(self):
        flipped = compare_offers(self.roster, self.cheaper, OFFER)
        self.assertEqual(flipped["winner"], "a")
        self.assertEqual(flipped["margin_buy_pp"],
                         self.result["margin_buy_pp"])

    def test_identical_offers_tie(self):
        r = compare_offers(self.roster, OFFER, dict(OFFER))
        self.assertEqual(r["winner"], "tie")
        self.assertEqual(r["margin_buy_pp"], 0)
        self.assertEqual(r["margin_mean_score"], 0)
        self.assertEqual(r["segment_wins"]["a"], 0)
        self.assertEqual(r["segment_wins"]["b"], 0)
        self.assertTrue(all(
            d["difference_b_minus_a"] == 0
            for d in r["objection_differences"]))

    def test_segment_and_tradeoff_shape(self):
        r = self.result
        wins = r["segment_wins"]
        self.assertEqual(wins["a"] + wins["b"] + wins["tie"],
                         len(r["by_segment"]))
        for seg in r["by_segment"].values():
            self.assertIn(seg["winner"], ("a", "b", "tie"))
        t = r["price_demand_tradeoff"]
        self.assertEqual(t["price_difference_inr_b_minus_a"], -100.0)
        self.assertIn("not a sales forecast",
                      t["revenue_proxy_note"])
        self.assertIn("higher buy_pct wins", r["winner_rule"])
        self.assertIn("Directional pre-test", r["honest_scope"])


class LanguageSliceTests(unittest.TestCase):
    """v1.3.0: language slices are additive derived breakdowns;
    every hash published before v1.3.0 must stay identical."""

    @classmethod
    def setUpClass(cls):
        cls.roster = generate_roster(650)
        cls.result = run_simulation(cls.roster, DEMO_OFFER)

    def test_language_slice_sums_to_totals(self):
        by_lang = self.result["by_language"]
        self.assertEqual(set(by_lang), set(LANGUAGES))
        self.assertEqual(sum(v["personas"] for v in by_lang.values()),
                         10000)
        d = self.result["demand"]
        for vote in ("buy", "maybe", "no"):
            self.assertEqual(
                sum(v[vote] for v in by_lang.values()), d[vote])
        self.assertAlmostEqual(
            sum(v["share_pct"] for v in by_lang.values()), 100.0,
            places=1)
        for v in by_lang.values():
            self.assertEqual(v["buy"] + v["maybe"] + v["no"],
                             v["personas"])
            self.assertAlmostEqual(
                v["buy_pct"] + v["maybe_pct"] + v["no_pct"], 100.0,
                places=1)

    def test_top_tier_language_cells_shape(self):
        cells = self.result["top_tier_language_cells"]
        self.assertTrue(0 < len(cells) <= 10)
        pcts = [c["buy_pct"] for c in cells]
        self.assertEqual(pcts, sorted(pcts, reverse=True))
        for c in cells:
            self.assertGreaterEqual(c["personas"], MIN_CELL_PERSONAS)
            self.assertIn(c["language"], LANGUAGES)
            self.assertEqual(c["buy"] + c["maybe"] + c["no"],
                             c["personas"])

    def test_language_slice_deterministic_and_honest(self):
        again = run_simulation(self.roster, DEMO_OFFER)
        self.assertEqual(again["by_language"],
                         self.result["by_language"])
        self.assertEqual(again["top_tier_language_cells"],
                         self.result["top_tier_language_cells"])
        # Language is not a scoring input; the output must say so.
        self.assertIn("not a scoring input",
                      self.result["language_slice_note"])

    def test_pre_v130_hashes_unchanged(self):
        # Demo result hash recorded in the ledger at v1.0.0.
        self.assertEqual(
            self.result["result_hash"],
            "e3843f058e6633d2f00a010042b1832837b8d191afb6ab7ab4"
            "cab303d3433334")
        # Compare hash recorded in the ledger at v1.2.0.
        offer_b = dict(DEMO_OFFER, price_inr=249)
        cmp_result = compare_offers(self.roster, DEMO_OFFER, offer_b)
        self.assertEqual(
            cmp_result["compare_hash"],
            "2c1c86de67cbed2a8fd168f527536321584066ad292f17b27ce"
            "2529a1ca79722")
        # Compare language slice sums and wins add up.
        self.assertEqual(
            sum(v["personas"]
                for v in cmp_result["by_language"].values()), 10000)
        wins = cmp_result["language_wins"]
        self.assertEqual(wins["a"] + wins["b"] + wins["tie"],
                         len(LANGUAGES))

    def test_sample_report_has_language_section(self):
        report = build_sample_report(650)
        self.assertEqual(
            sum(v["personas"]
                for v in report["by_language"].values()), 10000)
        self.assertTrue(report["top_tier_language_cells"])
        markdown = render_markdown(report)
        self.assertIn("By preferred language", markdown)
        self.assertIn("city-tier x language", markdown)
        self.assertIn("not a scoring input", markdown)
        html_doc = render_html(report)
        self.assertIn("By preferred language", html_doc)
        # Fictional labelling intact with the new section.
        self.assertGreaterEqual(markdown.count(FICTIONAL_LABEL), 9)


class FaqTests(unittest.TestCase):
    ROOT = os.path.join(os.path.dirname(__file__), "..")

    def _read(self, *parts):
        with open(os.path.join(self.ROOT, *parts),
                  encoding="utf-8") as fh:
            return fh.read()

    def test_hinglish_faq_covers_buyer_questions(self):
        faq = self._read("docs", "FAQ_HINGLISH.md")
        for needle in ("Janata hai kya", "kya NAHI hai", "₹2,999",
                       "₹9,999", "Free Demo Scan", "PUBLIC",
                       "real customers nahi", "₹0",
                       "language", "verify"):
            self.assertIn(needle, faq)

    def test_faq_linked_from_readme_dashboard_free_scan(self):
        self.assertIn("FAQ_HINGLISH.md", self._read("README.md"))
        self.assertIn("FAQ_HINGLISH.md",
                      self._read("docs", "FREE_SCAN.md"))
        dashboard = build_dashboard(
            650, ledger_path="/nonexistent/x.jsonl")
        self.assertIn("FAQ_HINGLISH.md", dashboard)
        self.assertIn("Demand by preferred language", dashboard)

    def test_readme_hindi_summary_block(self):
        readme = self._read("README.md")
        self.assertIn("हिंदी में सारांश", readme)
        self.assertIn("Captain650", readme)



class IssueTemplateTests(unittest.TestCase):
    ROOT = os.path.join(os.path.dirname(__file__), "..")

    def _read(self, name):
        path = os.path.join(self.ROOT, ".github", "ISSUE_TEMPLATE",
                            name)
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    def test_templates_exist_with_required_fields(self):
        for name in ("free-scan.yml", "paid-report.yml"):
            text = self._read(name)
            for field in ("product_name", "category", "price_inr",
                          "channel", "claims", "target_segment",
                          "honest_scope"):
                self.assertIn(f"id: {field}", text, f"{name}:{field}")
            # Honest-scope checkbox is required, scope stated.
            self.assertIn("type: checkboxes", text)
            self.assertIn("directional pre-test", text)
            self.assertIn("not real customer research", text)
            # Privacy warning: issues are public.
            self.assertIn("PUBLIC", text)
            # Templates only - no workflow machinery.
            self.assertNotIn("jobs:", text)
            self.assertNotIn("runs-on", text)

    def test_paid_template_has_pack_and_variants(self):
        text = self._read("paid-report.yml")
        for field in ("pack", "currency", "variants"):
            self.assertIn(f"id: {field}", text)
        self.assertIn("launch_pack", text)
        self.assertIn("off-issue", text)

    def test_ci_workflow_if_present(self):
        # CI legitimately exists on GitHub (added via the web UI in
        # commit 3166ffb); it may be absent from a local tree because
        # the app cannot push workflow files. Either way is fine —
        # but if the workflows directory is present (as it is in a
        # GitHub checkout, where CI itself runs), ci.yml must exist
        # and must run the test suite plus ledger verification.
        workflows = os.path.join(self.ROOT, ".github", "workflows")
        if not os.path.isdir(workflows):
            return
        ci_path = os.path.join(workflows, "ci.yml")
        self.assertTrue(os.path.isfile(ci_path))
        with open(ci_path, encoding="utf-8") as fh:
            ci = fh.read()
        self.assertIn("unittest discover", ci)
        self.assertIn("janata650 verify", ci)


class IntakeTests(unittest.TestCase):
    """v1.4.0: intake-to-report delivery pipeline."""

    ROOT = os.path.join(os.path.dirname(__file__), "..")
    INTAKE = {"product": "Test Snack", "category": "food_beverage",
              "price_inr": 299, "channel": "quick_commerce",
              "claims": ["discount", "free_delivery"],
              "target_segment": None, "pack": "demo_scan",
              "currency": "INR"}

    @classmethod
    def setUpClass(cls):
        cls.roster = generate_roster(650)
        cls.report = build_intake_report(cls.roster, dict(cls.INTAKE))

    def test_validation_collects_all_errors(self):
        with self.assertRaises(ValueError) as ctx:
            validate_intake({"product": "", "category": "nope",
                             "price_inr": -5, "channel": "moon",
                             "claims": ["magic"], "pack": "gold",
                             "currency": "EUR",
                             "target_segment": "aliens",
                             "surprise_field": "x"})
        msg = str(ctx.exception)
        for field in ("product", "category", "price_inr", "channel",
                      "magic", "pack", "currency", "target_segment",
                      "surprise_field"):
            self.assertIn(field, msg)

    def test_validation_aliases_and_string_inputs(self):
        intake = validate_intake({
            "product_name": "  Snack  ", "category": "food_beverage",
            "price_inr": "\u20b91,499", "channel": "local_store",
            "claims": "cod, discount", "pack": "free",
            "currency": "usd"})
        self.assertEqual(intake["product"], "Snack")
        self.assertEqual(intake["price_inr"], 1499.0)
        self.assertEqual(intake["claims"], ["cod", "discount"])
        self.assertEqual(intake["pack"], "demo_scan")
        self.assertEqual(intake["currency"], "USD")
        self.assertIsNone(intake["customer_hash"])

    def test_pipeline_deterministic_and_complete(self):
        again = build_intake_report(self.roster, dict(self.INTAKE))
        self.assertEqual(again["report_hash"],
                         self.report["report_hash"])
        self.assertEqual(again["result_hash"],
                         self.report["result_hash"])
        for key in ("verdict", "demand", "willingness_to_pay_curve",
                    "best_segments", "worst_segments", "by_language",
                    "top_tier_language_cells", "top_objections",
                    "offer_hash", "result_hash", "report_hash",
                    "roster_hash", "honest_scope_banner", "next_step",
                    "quote", "pack"):
            self.assertIn(key, self.report)
        self.assertEqual(sum(s["personas"] for s in
                             self.report["by_language"].values()),
                         10000)
        md = render_intake_markdown(self.report)
        for section in ("## Verdict", "## Willingness to pay",
                        "## Demand by preferred language",
                        "## Top objections", "## Next step",
                        "Honest scope"):
            self.assertIn(section, md)
        self.assertNotIn("FICTIONAL", md)

    def test_privacy_raw_identity_never_echoed(self):
        raw = dict(self.INTAKE, pack="janata_test",
                   customer_name="Priya Sharma Secretname",
                   customer_email="priya.secret@example.com",
                   customer_phone="+91-99999-88888")
        report = build_intake_report(self.roster, raw)
        blob = json.dumps(report) + render_intake_markdown(report)
        for secret in ("Priya", "Secretname", "priya.secret",
                       "99999", "88888"):
            self.assertNotIn(secret, blob)
        # Hash matches the order-book hash for the same customer.
        self.assertEqual(report["intake"]["customer_hash"],
                         customer_hash("Priya Sharma Secretname"))
        # Error messages never quote identity/unknown values either.
        with self.assertRaises(ValueError) as ctx:
            validate_intake(dict(raw, category="bad",
                                 mystery="topsecretvalue"))
        self.assertNotIn("topsecretvalue", str(ctx.exception))
        self.assertNotIn("Priya", str(ctx.exception))

    def test_pack_upsell_logic(self):
        free = next_step("demo_scan", "INR")
        self.assertEqual(free["kind"], "upsell")
        self.assertIn("Janata Test", free["text"])
        self.assertIn("2,999", free["text"])
        for paid in ("janata_test", "launch_pack"):
            step = next_step(paid, "USD")
            self.assertEqual(step["kind"], "soft_mention")
            self.assertIn("No upsell", step["text"])
        self.assertEqual(next_step("scale_retainer", "INR")["kind"],
                         "none")
        # And through the full pipeline:
        paid_report = build_intake_report(
            self.roster, dict(self.INTAKE, pack="janata_test"))
        self.assertEqual(paid_report["next_step"]["kind"],
                         "soft_mention")
        self.assertEqual(paid_report["quote"]["total"], 2999)
        self.assertIn("48 hours", paid_report["pack"]["sla"])

    def test_example_intake_fictional_and_valid(self):
        with open(os.path.join(self.ROOT, "examples",
                               "intake_example.json"),
                  encoding="utf-8") as fh:
            raw = json.load(fh)
        self.assertTrue(raw["fictional"])
        self.assertIn("Fictional", raw["product"])
        report = build_intake_report(self.roster, raw)
        self.assertTrue(report["fictional"])
        self.assertEqual(report["demand"]["buy_pct"], 22.03)
        self.assertEqual(report["verdict"]["code"], "test_price")
        md = render_intake_markdown(report)
        self.assertIn("FICTIONAL EXAMPLE", md)
        self.assertNotIn("Fictional Example Customer", md)
        self.assertNotIn("Fictional Example Customer",
                         json.dumps(report))

    def test_cli_intake_stdin_markdown(self):
        import io
        from contextlib import redirect_stdout
        from unittest.mock import patch
        from janata650.cli import main
        out = io.StringIO()
        with patch.object(sys, "stdin",
                          io.StringIO(json.dumps(self.INTAKE))), \
                redirect_stdout(out):
            code = main(["intake", "--no-record",
                         "--format", "markdown"])
        self.assertEqual(code, 0)
        self.assertIn("## Verdict", out.getvalue())
        # Invalid intake via CLI: exit 2, no crash.
        out = io.StringIO()
        with patch.object(sys, "stdin", io.StringIO('{"x": 1}')), \
                redirect_stdout(out):
            code = main(["intake", "--no-record"])
        self.assertEqual(code, 2)

    def test_runbook_and_dashboard_delivery_sections(self):
        with open(os.path.join(self.ROOT, "docs", "RUNBOOK.md"),
                  encoding="utf-8") as fh:
            runbook = fh.read()
        for phrase in ("3 working days", "48 hours", "4 days",
                       "Payment confirmation (manual, off-platform)",
                       "Never invent", "QA checklist",
                       "only when actually paid",
                       "Refund / redo policy",
                       "not legal advice",
                       "Calibration follow-up",
                       "Escalation", "Captain650"):
            self.assertIn(phrase, runbook)
        dashboard = build_dashboard()
        self.assertIn("RUNBOOK.md", dashboard)
        self.assertIn("janata650 intake", dashboard)


class BenchmarkTests(unittest.TestCase):
    """v1.5.0: real measured timings, honest scope."""

    @classmethod
    def setUpClass(cls):
        cls.bench = run_benchmark(650, repeat=1)

    def test_benchmark_shape(self):
        b = self.bench
        self.assertEqual(b["format"],
                         "captain650-janata-benchmark/1")
        self.assertEqual(b["personas"], 10000)
        for block in ("roster_generation", "simulation_10k",
                      "compare_ab", "ledger_verify"):
            timing = b[block]
            self.assertEqual(timing["repeat"], 1)
            self.assertEqual(len(timing["samples_ms"]), 1)
            self.assertGreater(timing["ms_median"], 0)
            self.assertLessEqual(timing["ms_min"],
                                 timing["ms_median"])
            self.assertLessEqual(timing["ms_median"],
                                 timing["ms_max"])
        sim = b["simulation_10k"]
        self.assertEqual(sim["personas_scored"], 10000)
        self.assertEqual(sim["wtp_price_points"], 8)
        self.assertEqual(sim["total_persona_scorings"], 90000)
        self.assertGreater(
            sim["scorings_per_second_at_median"], 0)
        self.assertTrue(b["ledger_verify"]["ok"])
        self.assertGreater(b["total_ms_median"], 0)

    def test_benchmark_hashes_match_published(self):
        # Timings vary; hashes must not.
        b = self.bench
        self.assertEqual(
            b["roster_generation"]["roster_hash"],
            "ce28371b8ae216580b55314e9b1f989071f300b3473e12a082bf"
            "da308fa6dde2")
        self.assertEqual(b["simulation_10k"]["buy_pct"], 24.93)
        self.assertEqual(
            b["simulation_10k"]["result_hash"],
            "e3843f058e6633d2f00a010042b1832837b8d191afb6ab7ab4cab"
            "303d3433334")
        self.assertEqual(
            b["compare_ab"]["compare_hash"],
            "2c1c86de67cbed2a8fd168f527536321584066ad292f17b27ce"
            "2529a1ca79722")
        self.assertEqual(b["compare_ab"]["winner"], "b")

    def test_benchmark_honest_scope_and_validation(self):
        scope = self.bench["honest_scope"]
        self.assertIn("not model inference", scope)
        self.assertIn("never hashed", scope)
        with self.assertRaises(ValueError):
            run_benchmark(650, repeat=0)


class ExportTests(unittest.TestCase):
    """v1.5.0: aggregate-only deterministic data exports."""

    @classmethod
    def setUpClass(cls):
        cls.roster = generate_roster(650)
        cls.export = build_export(cls.roster, 650)

    def test_aggregates_sum_to_10000(self):
        tables = self.export["tables"]
        for name in COUNT_TABLES:
            self.assertEqual(
                sum(r["personas"] for r in tables[name]), 10000,
                name)
            self.assertAlmostEqual(
                sum(r["share_pct"] for r in tables[name]), 100.0,
                delta=0.1, msg=name)
        self.assertEqual(len(tables["by_language"]), 10)
        self.assertEqual(len(tables["by_segment"]), 70)
        self.assertEqual(len(tables["by_mohalla"]), 100)
        # 3 trust drivers per persona, stated in the output.
        self.assertEqual(
            sum(r["personas"]
                for r in tables["by_trust_driver"]), 30000)
        self.assertEqual(
            self.export["table_notes"]
            ["by_trust_driver_sums_to"], 30000)
        for row in tables["category_affinity_mean"]:
            self.assertEqual(row["personas"], 10000)
            self.assertGreaterEqual(row["mean_affinity"], 0)
            self.assertLessEqual(row["mean_affinity"], 1)

    def test_export_deterministic_and_aggregate_only(self):
        again = build_export(self.roster, 650)
        self.assertEqual(again["export_hash"],
                         self.export["export_hash"])
        self.assertEqual(
            self.export["export_hash"],
            "3f532a82a264215a83ff0fae619847ff427bc476fc5b8ac2b2ef"
            "da3a4598715b")
        self.assertEqual(self.export["roster_hash"],
                         roster_hash(self.roster))
        blob = json.dumps(self.export)
        # No individual persona rows or ids, ever.
        self.assertNotIn("janata-000", blob)
        self.assertNotIn("category_affinities", blob)
        self.assertIn("Aggregates", self.export["honest_scope"])

    def test_export_csv_shape_and_determinism(self):
        text = export_csv(self.export)
        self.assertEqual(text, export_csv(self.export))
        lines = text.strip().split("\n")
        self.assertEqual(
            lines[0],
            "table,key,personas,share_pct,mean_affinity")
        expected_rows = sum(len(rows) for rows in
                            self.export["tables"].values())
        self.assertEqual(len(lines) - 1, expected_rows)
        self.assertIn("by_language,hindi,", text)
        self.assertNotIn("janata-000", text)

    def test_api_doc_and_dashboard_sections(self):
        root = os.path.join(os.path.dirname(__file__), "..")
        with open(os.path.join(root, "docs", "API.md"),
                  encoding="utf-8") as fh:
            api = fh.read()
        for phrase in ("benchmark", "export", "HASH_EXCLUDED",
                       "result_hash", "compare_hash",
                       "export_hash", "Versioning promise",
                       "Additive only", "2.0.0",
                       "never hashed"):
            self.assertIn(phrase, api)
        dashboard = build_dashboard()
        self.assertIn("API.md", dashboard)
        self.assertIn("janata650 benchmark", dashboard)
        self.assertIn("janata650 export", dashboard)
        self.assertIn("not model inference", dashboard)


class ExploreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.roster = generate_roster(650)
        cls.result = explore_offer(cls.roster, SAMPLE_OFFER)
        cls.by_id = {v["variant_id"]: v
                     for v in cls.result["variants"]}

    def test_variant_generation_families(self):
        variants = generate_variants(SAMPLE_OFFER)
        self.assertEqual(variants[0]["variant_id"], "base")
        self.assertEqual(
            [v["change"]["multiplier"] for v in variants
             if v["family"] == "price"],
            [0.7, 0.85, 1.15, 1.3])
        self.assertEqual(
            {v["change"]["channel"] for v in variants
             if v["family"] == "channel"},
            set(CHANNELS) - {SAMPLE_OFFER["channel"]})
        # Only supported trust claims, never ones already present,
        # never friend_recommendation (not a seller claim), never
        # unsupported inventions like money_back/free_shipping.
        added = {v["change"]["add_claim"] for v in variants
                 if v["family"] == "claim"}
        self.assertEqual(
            added,
            set(ADDABLE_CLAIMS) - set(SAMPLE_OFFER["claims"]))
        self.assertTrue(added <= set(TRUST_DRIVERS))
        self.assertNotIn("friend_recommendation", added)
        self.assertNotIn("money_back", added)
        self.assertNotIn("free_shipping", added)
        # No claim-stuffing variant: exactly one claim added each.
        for v in variants:
            if v["family"] == "claim":
                self.assertEqual(
                    len(v["offer"]["claims"]),
                    len(SAMPLE_OFFER["claims"]) + 1)
        self.assertEqual(
            {v["change"]["target_segment"] for v in variants
             if v["family"] == "target"},
            set(ARCHETYPES) | set(CITY_TIERS))
        self.assertEqual(self.result["variant_count"],
                         len(variants))
        self.assertEqual(sum(self.result["families"].values()),
                         len(variants))

    def test_explore_deterministic_and_hash(self):
        again = explore_offer(self.roster, SAMPLE_OFFER)
        self.assertEqual(again["explore_hash"],
                         self.result["explore_hash"])
        self.assertEqual(
            self.result["explore_hash"],
            "c67eab8ebd1b82a647a27a43427a9e940ed3e6bc44fa280e4312"
            "97e3f223fe27")
        recomputed = sha256_text(canonical(
            {k: v for k, v in self.result.items()
             if k != "explore_hash"}))
        self.assertEqual(recomputed, self.result["explore_hash"])

    def test_base_demand_matches_full_simulation(self):
        sim = run_simulation(self.roster, SAMPLE_OFFER)
        self.assertEqual(self.by_id["base"]["demand"],
                         sim["demand"])
        self.assertEqual(self.by_id["base"]["offer_hash"],
                         sim["offer_hash"])

    def test_rankings_sorted_and_consistent(self):
        by_buy = [self.by_id[vid] for vid in
                  self.result["ranking_by_buy"]]
        self.assertEqual(
            [v["demand"]["buy_pct"] for v in by_buy],
            sorted((v["demand"]["buy_pct"] for v in by_buy),
                   reverse=True))
        by_proxy = [self.by_id[vid] for vid in
                    self.result["ranking_by_revenue_proxy"]]
        self.assertEqual(
            [v["revenue_proxy_inr"] for v in by_proxy],
            sorted((v["revenue_proxy_inr"] for v in by_proxy),
                   reverse=True))
        for rank, v in enumerate(by_buy, start=1):
            self.assertEqual(v["rank_by_buy"], rank)
        for rank, v in enumerate(by_proxy, start=1):
            self.assertEqual(v["rank_by_revenue_proxy"], rank)
        self.assertEqual(
            self.result["best_variant"]["variant_id"],
            by_buy[0]["variant_id"])
        self.assertEqual(
            self.result["best_by_revenue_proxy"]["variant_id"],
            by_proxy[0]["variant_id"])
        for family, vid in self.result["best_per_family"].items():
            self.assertEqual(self.by_id[vid]["family"], family)
            fam_best = max(
                (v for v in self.result["variants"]
                 if v["family"] == family),
                key=lambda v: v["demand"]["buy_pct"])
            self.assertEqual(fam_best["variant_id"], vid)

    def test_sample_headline_numbers(self):
        # Fictional sample: no single lever reaches launch; the
        # trial-pack + COD combination in the sample report does.
        best = self.result["best_variant"]
        self.assertEqual(best["variant_id"], "claim_add_emi")
        self.assertEqual(best["buy_pct"], 31.15)
        self.assertEqual(best["verdict"], "test_price")
        self.assertEqual(
            self.result["best_by_revenue_proxy"]["variant_id"],
            "price_130")
        self.assertIn("why", best)
        self.assertIn("trust-signal", best["why"])

    def test_claim_warning_and_honest_scope(self):
        self.assertEqual(self.result["claim_warning"],
                         CLAIM_WARNING)
        self.assertIn("fraud", CLAIM_WARNING)
        self.assertIn("cannot honour", CLAIM_WARNING)
        blob = json.dumps(self.result)
        self.assertIn("fraud, not marketing", blob)
        self.assertIn("not a sales forecast", blob)
        self.assertIn("One lever at a time", blob)
        self.assertIn("not LLMs", self.result["honest_scope"])

    def test_old_hashes_unchanged(self):
        demo = run_simulation(self.roster, DEMO_OFFER)
        self.assertEqual(
            demo["result_hash"],
            "e3843f058e6633d2f00a010042b1832837b8d191afb6ab7ab4"
            "cab303d3433334")
        self.assertEqual(
            roster_hash(self.roster),
            "ce28371b8ae216580b55314e9b1f989071f300b3473e12a082b"
            "fda308fa6dde2")

    def test_dashboard_explore_section(self):
        dashboard = build_dashboard()
        self.assertIn("What-if variant explorer (v1.6.0)",
                      dashboard)
        self.assertIn("janata650 explore", dashboard)
        self.assertIn(self.result["explore_hash"], dashboard)
        self.assertIn("fraud, not marketing", dashboard)


class LaunchStatusTests(unittest.TestCase):
    """v1.7.0 truth update: Pages/CI/launch claims match reality."""
    ROOT = os.path.join(os.path.dirname(__file__), "..")

    def _read(self, *parts):
        with open(os.path.join(self.ROOT, *parts),
                  encoding="utf-8") as fh:
            return fh.read()

    def test_launch_status_page_honesty(self):
        doc = self._read("docs", "LAUNCH_STATUS.md")
        self.assertIn(
            "https://kunal650.github.io/captain650-janata/", doc)
        self.assertIn(".github/workflows/ci.yml", doc)
        self.assertIn("issues/1", doc)
        self.assertIn("free-scan.yml", doc)
        # Not-yet list stays plainly stated.
        for phrase in ("No customers yet", "₹0", "zero entries",
                       "9 January 2027", "not done"):
            self.assertIn(phrase, doc)
        # CI phrasing never claims an unverified green result.
        self.assertIn("does not claim a green", doc)

    def test_readme_live_status(self):
        readme = self._read("README.md")
        self.assertIn("kunal650.github.io/captain650-janata", readme)
        self.assertIn("workflows/ci.yml", readme)
        self.assertIn("LAUNCH_STATUS.md", readme)
        self.assertIn("issue #1", readme)
        self.assertNotIn("once repository permissions allow", readme)
        self.assertNotIn("intake forms only — no workflows", readme)

    def test_dashboard_live_status_section(self):
        dashboard = build_dashboard()
        self.assertIn("Live now (v1.7.0 truth update)", dashboard)
        self.assertIn("kunal650.github.io/captain650-janata",
                      dashboard)
        self.assertIn(".github/workflows/ci.yml", dashboard)
        self.assertIn("issue #1", dashboard)
        self.assertIn("LAUNCH_STATUS.md", dashboard)
        self.assertIn("no customers yet", dashboard)
        self.assertIn("9 January 2027", dashboard)
        # Still self-contained: no external asset URLs.
        self.assertNotIn("https://", dashboard)
        self.assertNotIn("http://", dashboard)

    def test_version_and_ci_workflow_consistency(self):
        import janata650
        self.assertEqual(janata650.__version__, "1.8.0")
        # CI exists on GitHub (commit 3166ffb, added via the web
        # UI). A local tree may lack the file because the app cannot
        # push workflow files; a GitHub checkout (where CI runs)
        # has it. Absence locally is acceptable, but if ci.yml is
        # present it must run tests + ledger verification — the
        # docs' CI claim must match the file.
        ci_path = os.path.join(
            self.ROOT, ".github", "workflows", "ci.yml")
        if os.path.isfile(ci_path):
            with open(ci_path, encoding="utf-8") as fh:
                ci = fh.read()
            self.assertIn("unittest discover", ci)
            self.assertIn("janata650 verify", ci)


class CopyTests(unittest.TestCase):
    """v1.8.0 objection-to-copy generator."""
    @classmethod
    def setUpClass(cls):
        cls.roster = generate_roster(650)
        cls.result = generate_copy(cls.roster, SAMPLE_OFFER)
        cls.sim = run_simulation(cls.roster, SAMPLE_OFFER)

    def test_deterministic_and_hash(self):
        again = generate_copy(self.roster, SAMPLE_OFFER)
        self.assertEqual(again["copy_hash"],
                         self.result["copy_hash"])
        self.assertEqual(
            self.result["copy_hash"],
            "0b7bce34ece810496b50a27d8cc203155355539af9807a7bcdd16"
            "e74949415c6")
        recomputed = sha256_text(canonical(
            {k: v for k, v in self.result.items()
             if k != "copy_hash"}))
        self.assertEqual(recomputed, self.result["copy_hash"])
        # Reused simulation/explore inputs give the identical hash.
        reused = generate_copy(
            self.roster, SAMPLE_OFFER, simulation=self.sim,
            explore=explore_offer(self.roster, SAMPLE_OFFER))
        self.assertEqual(reused["copy_hash"],
                         self.result["copy_hash"])
        with self.assertRaises(ValueError):
            generate_copy(self.roster, SAMPLE_OFFER,
                          simulation=run_simulation(
                              self.roster, DEMO_OFFER))

    def test_angles_cover_top_objections(self):
        self.assertEqual(
            [(a["objection"], a["personas"])
             for a in self.result["angles"]],
            [(o["objection"], o["personas"])
             for o in self.sim["top_objections"]])
        self.assertEqual(self.result["demand"], self.sim["demand"])
        self.assertEqual(self.result["result_hash"],
                         self.sim["result_hash"])
        self.assertEqual(
            self.result["best_explore_lever"]["variant_id"],
            "claim_add_emi")
        self.assertEqual(len(self.result["weakest_segments"]), 3)
        weakest_buy = [s["buy_pct"]
                       for s in self.result["weakest_segments"]]
        self.assertEqual(weakest_buy, sorted(weakest_buy))
        for s in self.result["weakest_segments"]:
            self.assertIn("do not write copy", s["note"])

    def test_guardrail_and_fields_per_angle(self):
        for angle in self.result["angles"]:
            for field in CHECKED_FIELDS + ("honesty_guardrail",):
                self.assertTrue(angle[field].strip(), field)
            # Guardrail states what must be true / only-if.
            self.assertTrue(
                "Only" in angle["honesty_guardrail"]
                or "must" in angle["honesty_guardrail"],
                angle["objection"])
            claim = angle["suggested_claim"]
            if claim is not None:
                # Only supported seller claims are ever suggested.
                self.assertIn(claim, TRUST_DRIVERS)
                self.assertNotEqual(claim, "friend_recommendation")
                self.assertNotIn(claim, SAMPLE_OFFER["claims"])
                self.assertFalse(angle["claim_already_in_offer"])
        trust = [a for a in self.result["angles"]
                 if a["objection"] == "missing_trust_signal"][0]
        self.assertEqual(trust["suggested_claim"], "emi")
        self.assertIn("actually available",
                      trust["honesty_guardrail"])

    def test_banned_patterns_absent_from_copy(self):
        self.assertEqual(self.result["banned_patterns"],
                         BANNED_PATTERNS)
        labels = {b["label"] for b in BANNED_PATTERNS}
        for expected in ("fake urgency", "fake scarcity",
                         "outcome guarantee",
                         "invented social proof",
                         "unprovable superlative"):
            self.assertIn(expected, labels)
        self.assertEqual(
            self.result["banned_pattern_check"]["violations"], [])
        for angle in self.result["angles"]:
            for field in CHECKED_FIELDS:
                self.assertEqual(
                    find_banned_patterns(angle[field]), [],
                    (angle["objection"], field))
        # The checker itself catches refused copy.
        self.assertIn("fake urgency",
                      find_banned_patterns("Hurry, limited time!"))
        self.assertIn("medical cure claim",
                      find_banned_patterns("This cures everything"))
        blob = json.dumps(self.result["warnings"])
        self.assertIn("No invented testimonials", blob)
        self.assertIn("fraud, not marketing", blob)

    def test_old_hashes_unchanged(self):
        demo = run_simulation(self.roster, DEMO_OFFER)
        self.assertEqual(
            demo["result_hash"],
            "e3843f058e6633d2f00a010042b1832837b8d191afb6ab7ab4"
            "cab303d3433334")
        self.assertEqual(
            roster_hash(self.roster),
            "ce28371b8ae216580b55314e9b1f989071f300b3473e12a082b"
            "fda308fa6dde2")
        self.assertEqual(
            explore_offer(self.roster, SAMPLE_OFFER)["explore_hash"],
            "c67eab8ebd1b82a647a27a43427a9e940ed3e6bc44fa280e4312"
            "97e3f223fe27")

    def test_dashboard_copy_section(self):
        dashboard = build_dashboard()
        self.assertIn("Objection-to-copy generator (v1.8.0)",
                      dashboard)
        self.assertIn("janata650 copy", dashboard)
        self.assertIn(self.result["copy_hash"], dashboard)
        self.assertIn("banned_patterns", dashboard)
        self.assertIn("channel_mismatch", dashboard)
        self.assertNotIn("https://", dashboard)


if __name__ == "__main__":
    unittest.main()
