"""Objection-to-copy generator: honest copy angles, mechanically.

This automates the Launch Pack's "objection-handling copy angles"
deliverable. It runs the same published simulation as
`janata650 test`, takes the top objections (and the weakest
segments, and the best single lever from `janata650 explore`), and
turns each objection into one deterministic copy angle: a headline
angle, the proof/trust element to show, a channel-specific note, a
Hinglish variant line, and an explicit honesty guardrail — what
must be TRUE about the real product before that angle may be used.

What this deliberately refuses to generate, listed in every output
as `banned_patterns`: invented testimonials or reviews, fake
urgency or scarcity (countdown timers, "only a few left"), medical
or financial outcome promises, superlatives nobody can prove
("best-selling", "#1"), and any claim the offer does not actually
make. Every generated angle is machine-checked against the banned
patterns before it leaves this module; the check result is in the
output. A suggested trust claim (e.g. COD) is only ever suggested
with its guardrail attached: say it only if you actually offer it.

Honest scope: deterministic rule-based personas, not real customers
and not LLMs. These angles are hypotheses about which objection to
answer first, derived from synthetic votes — not proven copy, and
not a substitute for talking to real buyers. Same seed + same offer
= identical copy hash.
"""
import re

from .explore import CLAIM_WARNING, explore_offer
from .personas import canonical, sha256_text
from .simulate import run_simulation, validate_offer

# Patterns this generator refuses to produce. Checked (regex,
# case-insensitive) against every generated copy field. The list is
# published in the output so a buyer can audit what was refused.
BANNED_PATTERNS = [
    {"pattern": r"\bhurry\b", "label": "fake urgency"},
    {"pattern": r"\blimited time\b", "label": "fake urgency"},
    {"pattern": r"\bonly a few left\b", "label": "fake scarcity"},
    {"pattern": r"\bselling fast\b", "label": "fake scarcity"},
    {"pattern": r"\bcountdown\b", "label": "countdown-timer pressure"},
    {"pattern": r"\boffer ends\b", "label": "fake deadline"},
    {"pattern": r"\bact now\b", "label": "pressure close"},
    {"pattern": r"\bdon'?t miss out\b", "label": "fear-of-missing-out pressure"},
    {"pattern": r"\bguaranteed results\b",
     "label": "outcome guarantee"},
    {"pattern": r"\b100%\s*guaranteed\b", "label": "outcome guarantee"},
    {"pattern": r"\binstant results\b", "label": "outcome promise"},
    {"pattern": r"\bmiracle\b", "label": "miracle claim"},
    {"pattern": r"\bcure[sd]?\b", "label": "medical cure claim"},
    {"pattern": r"\bdoctor recommended\b",
     "label": "unverifiable endorsement"},
    {"pattern": r"\blose weight fast\b", "label": "health outcome promise"},
    {"pattern": r"\bdouble your money\b",
     "label": "financial return promise"},
    {"pattern": r"\bfree money\b", "label": "financial bait"},
    {"pattern": r"\brisk[- ]free\b", "label": "risk denial"},
    {"pattern": r"\bloved by thousands\b",
     "label": "invented social proof"},
    {"pattern": r"\beveryone is buying\b",
     "label": "invented social proof"},
    {"pattern": r"\bbest[- ]selling\b", "label": "unprovable superlative"},
    {"pattern": r"#1\b", "label": "unprovable superlative"},
    {"pattern": r"\bnumber one\b", "label": "unprovable superlative"},
    {"pattern": r"\bas seen on tv\b", "label": "unverifiable endorsement"},
]

# Copy fields the banned-pattern check runs over. Guardrails and the
# banned list itself are excluded: they *describe* the refused
# patterns, they are not copy.
CHECKED_FIELDS = ("headline_angle", "proof_or_trust_element",
                  "channel_note", "hinglish_line")

CATEGORY_LABELS = {
    "food_beverage": "food & beverage",
    "beauty_personal_care": "beauty & personal care",
    "fashion": "fashion",
    "electronics": "electronics",
    "home_kitchen": "home & kitchen",
    "education": "education",
    "fintech": "fintech",
    "travel": "travel",
    "fitness": "fitness",
    "kids_family": "kids & family",
}

CHANNEL_NOTES = {
    "online_marketplace": (
        "Marketplace listing: put the answer in the first two "
        "bullet points and the main image text — most shoppers "
        "never scroll to the description. Keep the price, pack "
        "size, and delivery terms visible without a click."),
    "quick_commerce": (
        "Quick-commerce listing: the card is tiny and the decision "
        "is seconds long. Lead with pack size and per-unit price, "
        "one proof point, nothing else; save detail for the "
        "product page."),
    "local_store": (
        "Local store: the pack and the shelf talker are the copy. "
        "Print the price, pack size, and one proof point large "
        "enough to read at arm's length, in the language the "
        "neighbourhood speaks."),
    "brand_website": (
        "Brand website: you control the whole page, so answer the "
        "objection above the fold and repeat the proof next to the "
        "buy button. State delivery time, returns, and total "
        "price (including delivery) before checkout, not after."),
    "social_commerce": (
        "Social commerce: the post or reel is the listing. Say the "
        "price and pack size out loud and on screen, show the "
        "actual product in hand, and pin the ordering and returns "
        "terms in the first comment."),
    "wholesale_market": (
        "Wholesale: buyers care about margin and movement, not "
        "story. Lead with per-unit cost, pack configuration, and "
        "the retail price it supports; keep consumer copy for the "
        "pack itself."),
}

# Per-claim: the proof element to show, and what must be true.
# Only supported trust claims appear here. `friend_recommendation`
# is a persona trust driver, not a seller claim, so it is never
# suggested (same rule as explore).
CLAIM_COPY = {
    "cod": (
        "Show 'Cash on Delivery available' next to the price, "
        "with any COD fee stated in the same line.",
        "Only say COD if you actually accept cash on delivery for "
        "these orders, in the pincodes you advertise, with any "
        "extra fee stated up front."),
    "free_delivery": (
        "Show the delivered total price, not just the product "
        "price: '₹X, delivery included'.",
        "Only say free delivery if delivery is genuinely free at "
        "this order value — no minimum-basket surprise at "
        "checkout."),
    "warranty": (
        "State the warranty period and what it covers in one "
        "plain line, with how a claim is made.",
        "Only state a warranty you will actually honour, for the "
        "period and parts named, with a claim process a buyer "
        "can really use."),
    "easy_returns": (
        "State the return window and who pays return shipping, "
        "in one plain line next to the buy button.",
        "Only promise easy returns if returns are accepted in "
        "that window, in the condition stated, without a "
        "restocking fee you have not disclosed."),
    "made_in_india": (
        "Show where it is made — city/state and maker — not just "
        "a flag graphic.",
        "Only claim made in India if the product is actually "
        "manufactured in India; imported-and-repacked does not "
        "count."),
    "natural_ingredients": (
        "List the actual ingredients on the listing, in plain "
        "language, with quantities where the label has them.",
        "Only claim natural ingredients if the full ingredient "
        "list backs it up; one natural ingredient in a synthetic "
        "formula is not a natural product."),
    "discount": (
        "Show the real MRP, the selling price, and the saving in "
        "rupees — arithmetic the buyer can check.",
        "Only show a discount against a genuine MRP the product "
        "has actually sold at; an invented MRP is a fake discount."),
    "emi": (
        "Show the monthly EMI amount, the tenure, and the total "
        "payable — all three, in the same line.",
        "Only advertise EMI if it is actually available at this "
        "price and channel, with interest and processing fees "
        "disclosed, not buried."),
    "quality_certified": (
        "Name the certification and the certifying body, and show "
        "the certificate or licence number.",
        "Only claim certification you actually hold, current and "
        "for this product — a supplier's certificate is not "
        "yours."),
    "local_language_support": (
        "Say which languages support actually answers in, and "
        "show a support number or chat link.",
        "Only claim local-language support if a buyer can really "
        "reach a human (or a working chat) in that language."),
    "trial_pack": (
        "Lead with the trial pack: its size, its price, and that "
        "it exists so buyers can judge before committing.",
        "Only advertise a trial pack that actually exists, at "
        "that size and price, orderable on its own."),
}

# Categories where outcome promises are especially dangerous; the
# guardrail is attached to every angle for these offers.
CATEGORY_CAUTIONS = {
    "beauty_personal_care": (
        "Beauty/personal-care caution: describe what the product "
        "is and contains, never what it will do to someone's body "
        "or appearance. No before/after implication, no timelines."),
    "fitness": (
        "Fitness caution: describe the product and its use, never "
        "a body outcome or timeline. Results vary is not a licence "
        "to promise them."),
    "fintech": (
        "Fintech caution: state fees, rates, and risks in the "
        "same breath as any benefit. Never imply returns, "
        "approval, or safety you cannot document."),
    "education": (
        "Education caution: describe the syllabus and teaching, "
        "never a guaranteed exam, job, or salary outcome."),
    "kids_family": (
        "Kids & family caution: state age suitability and safety "
        "facts plainly; never imply a developmental outcome."),
}


def _human(segment: str) -> str:
    return segment.replace("_", " ")


def find_banned_patterns(text: str) -> list:
    """Labels of banned patterns present in one piece of copy."""
    return [b["label"] for b in BANNED_PATTERNS
            if re.search(b["pattern"], text, re.IGNORECASE)]


def _angle(objection_row, headline, proof, channel_note, hinglish,
           guardrail, suggested_claim=None,
           claim_already_in_offer=False):
    return {
        "objection": objection_row["objection"],
        "personas": objection_row["personas"],
        "pct_of_non_buyers": objection_row["pct_of_non_buyers"],
        "headline_angle": headline,
        "proof_or_trust_element": proof,
        "channel_note": channel_note,
        "hinglish_line": hinglish,
        "honesty_guardrail": guardrail,
        "suggested_claim": suggested_claim,
        "claim_already_in_offer": claim_already_in_offer,
    }


def generate_copy(roster: list, offer_raw: dict,
                  simulation: dict = None,
                  explore: dict = None) -> dict:
    """Deterministic copy angles for one offer.

    `simulation` / `explore` may be passed in (dashboard reuse);
    they must be for the same offer or ValueError is raised.
    """
    offer = validate_offer(offer_raw)
    sim = simulation if simulation is not None \
        else run_simulation(roster, offer)
    if sim["offer"] != offer:
        raise ValueError("simulation is for a different offer")
    exp = explore if explore is not None \
        else explore_offer(roster, offer)
    if exp["base_offer"] != offer:
        raise ValueError("explore result is for a different offer")

    name = offer["product_name"]
    price = offer["price_inr"]
    category = CATEGORY_LABELS[offer["category"]]
    channel_note = CHANNEL_NOTES[offer["channel"]]
    best_segment = sim["best_segments"][0]
    weakest = sorted(sim["worst_segments"],
                     key=lambda s: (s["buy_pct"], s["segment"]))[:3]
    variants = {v["variant_id"]: v for v in exp["variants"]}
    best_claim_variant = variants.get(
        exp["best_per_family"].get("claim", ""), None)
    best_claim = (best_claim_variant["change"]["add_claim"]
                  if best_claim_variant else None)
    best_channel_variant = variants.get(
        exp["best_per_family"].get("channel", ""), None)
    curve = {c["multiplier"]: c
             for c in sim["willingness_to_pay_curve"]}
    caution = CATEGORY_CAUTIONS.get(offer["category"])

    def guardrail(base):
        return base + (" " + caution if caution else "")

    angles = []
    for row in sim["top_objections"]:
        objection = row["objection"]
        if objection == "price_too_high":
            lower = curve.get(0.9) or curve[0.5]
            angles.append(_angle(
                row,
                f"Lead with value per use, not the sticker: state "
                f"what ₹{price:,.0f} buys (pack size, servings or "
                f"days of use) so the price is judged against use, "
                f"not in isolation. In this simulation, "
                f"₹{lower['price_inr']:,.0f} lifts buy to "
                f"{lower['buy_pct']}% — if your margins allow that "
                f"price or a smaller trial pack, say so plainly "
                f"instead of discount theatre.",
                "Per-unit or per-use price next to the total price, "
                "pack size in the headline, and the delivered total "
                "(including delivery) before checkout.",
                channel_note,
                f"₹{price:,.0f} mein kya-kya milta hai, pehle woh "
                f"saaf likho — pack size aur per-use cost ke saath. "
                f"Daam chhupane se bharosa nahi banta.",
                guardrail(
                    "Per-use maths must use the real pack size and a "
                    "realistic use rate. A lower price or trial pack "
                    "may only be advertised if it is actually "
                    "orderable at that price; any discount must be "
                    "against a genuine MRP."),
                suggested_claim="trial_pack"
                if "trial_pack" not in offer["claims"] else None,
                claim_already_in_offer="trial_pack"
                in offer["claims"]))
        elif objection == "low_category_interest":
            angles.append(_angle(
                row,
                f"Say who this {category} product is for and the "
                f"one job it does, in the first line. The strongest "
                f"segment here is "
                f"{_human(best_segment['segment'])} "
                f"({best_segment['buy_pct']}% buy) — write for "
                f"them, and say plainly who should skip it. "
                f"Category indifference is not fixed by louder "
                f"claims; it is fixed by a sharper use-case.",
                "A concrete use-case shown, not described: the "
                "product in the situation it is for, with size/"
                "quantity visible. No lifestyle stock imagery "
                "implying results.",
                channel_note,
                f"Yeh kis ke liye hai aur kis kaam aata hai — pehli "
                f"line mein saaf bolo. Sab ke liye hai bolne se koi "
                f"nahi rukta.",
                guardrail(
                    "The use-case shown must be a real, typical use "
                    "of this product. Do not borrow a use-case (or "
                    "imagery) from a different product, and do not "
                    "imply an outcome the product does not deliver.")))
        elif objection == "channel_mismatch":
            if best_channel_variant is not None:
                alt = best_channel_variant["change"]["channel"]
                alt_buy = best_channel_variant["demand"]["buy_pct"]
                headline = (
                    f"These personas do not shop where this offer "
                    f"sells ({offer['channel']}). Copy cannot fix a "
                    f"channel problem: in this simulation, selling "
                    f"via {alt} instead lifts buy to {alt_buy}%. "
                    f"If you add that channel, lead its listing "
                    f"with availability and delivery terms; if you "
                    f"cannot, say exactly where and how to buy, "
                    f"with delivery time and total price.")
            else:
                headline = (
                    f"These personas do not shop where this offer "
                    f"sells ({offer['channel']}). Say exactly where "
                    f"and how to buy, with delivery time and total "
                    f"price, instead of assuming they will find you.")
            angles.append(_angle(
                row, headline,
                "Where to buy, delivery time to typical pincodes, "
                "and the delivered total price — stated, not "
                "implied.",
                channel_note,
                "Kahan milega, kitne din mein milega, kul kitna "
                "padega — teeno saaf likho. Graahak dhoondhne nahi "
                "aayega.",
                guardrail(
                    "Only name channels, delivery times, and pincodes "
                    "you actually serve. Advertising availability "
                    "you cannot fulfil converts a channel problem "
                    "into a trust problem.")))
        elif objection == "missing_trust_signal":
            if best_claim is not None:
                proof, claim_guardrail = CLAIM_COPY[best_claim]
                headline = (
                    f"Answer the trust question before the price "
                    f"question. Of the supported trust signals not "
                    f"already in this offer, adding "
                    f"'{best_claim}' is the strongest single lever "
                    f"in this simulation "
                    f"({best_claim_variant['demand']['buy_pct']}% "
                    f"buy, "
                    f"{best_claim_variant['buy_delta_pp_vs_base']:+.2f}"
                    f" points vs base). Put that signal next to the "
                    f"price, not in a footer.")
                angles.append(_angle(
                    row, headline, proof, channel_note,
                    "Bharosa pehle, daam baad mein. Jo suvidha sach "
                    "mein dete ho — COD, return, trial pack — wohi "
                    "price ke paas bade aksharon mein likho.",
                    guardrail(claim_guardrail),
                    suggested_claim=best_claim,
                    claim_already_in_offer=False))
            else:
                angles.append(_angle(
                    row,
                    "This offer already carries every supported "
                    "trust signal, so the gap is proof, not claims: "
                    "show the evidence behind each claim already "
                    "made (ingredient list, certificate, return "
                    "terms) where the price is.",
                    "Evidence for each existing claim, linked or "
                    "printed next to the claim itself.",
                    channel_note,
                    "Jo daava karte ho, uska saboot bhi wahi dikhao — "
                    "sirf badge lagane se bharosa nahi banta.",
                    guardrail(
                        "Every claim already in the offer must be "
                        "true and evidenced; adding more badges "
                        "instead of proof is claim-stuffing.")))
        elif objection == "not_for_my_segment":
            target = offer["target_segment"]
            if target:
                headline = (
                    f"This offer targets {_human(target)}, and "
                    f"personas outside it are reading the copy as "
                    f"'not for me'. Name the audience in the "
                    f"headline so the right buyers recognise "
                    f"themselves, and do not dilute it trying to "
                    f"also win the weakest segment "
                    f"({_human(weakest[0]['segment'])}, "
                    f"{weakest[0]['buy_pct']}% buy) — copy that "
                    f"claims to be for everyone convinces no one.")
            else:
                headline = (
                    f"No target segment is set, so the copy reads "
                    f"as for-everyone and lands with no one. The "
                    f"strongest segment here is "
                    f"{_human(best_segment['segment'])} "
                    f"({best_segment['buy_pct']}% buy); name an "
                    f"audience like them in the headline, or set a "
                    f"target segment and re-run explore to see the "
                    f"positioning effect before spending on copy.")
            angles.append(_angle(
                row, headline,
                "The named audience and the use-case, in the first "
                "line; pack size and price sized for that audience, "
                "not a generic family pack claim.",
                channel_note,
                "Kis ke liye hai, naam lekar bolo. 'Sab ke liye' "
                "likhne se asal graahak bhi rukta nahi.",
                guardrail(
                    "Only name an audience the product genuinely "
                    "suits (size, price, language, suitability). "
                    "Do not claim suitability for children, patients, "
                    "or any group the product is not made for.")))
        else:  # pragma: no cover - objections are a closed set
            raise ValueError(f"unknown objection: {objection}")

    violations = []
    for angle in angles:
        for field in CHECKED_FIELDS:
            for label in find_banned_patterns(angle[field]):
                violations.append({
                    "objection": angle["objection"],
                    "field": field,
                    "banned_pattern_label": label,
                })

    best_lever = exp["best_variant"]
    top = angles[0] if angles else None
    headline = (
        f"Top objection: {top['objection']} "
        f"({top['personas']:,} of "
        f"{sim['demand']['maybe'] + sim['demand']['no']:,} "
        f"non-buyers). Answer it first: {top['headline_angle']} "
        f"Best single lever overall (explore): "
        f"{best_lever['label']} ({best_lever['buy_pct']}% buy). "
        "Angles are hypotheses from synthetic votes — test them "
        "with real buyers before scaling spend."
        if top else
        "No objections: every persona voted buy. Copy still needs "
        "its guardrails; validate with real buyers.")

    result = {
        "personas": len(roster),
        "offer": offer,
        "offer_hash": sim["offer_hash"],
        "result_hash": sim["result_hash"],
        "demand": sim["demand"],
        "verdict": sim["captain650_verdict"],
        "headline": headline,
        "angles": angles,
        "weakest_segments": [
            {**s, "note": (
                "Weakest segment: do not write copy pretending "
                "this is for them. Either retarget deliberately "
                "(see explore target variants) or accept the loss "
                "and write for the strongest segment instead.")}
            for s in weakest],
        "best_segment": best_segment,
        "best_explore_lever": {
            "variant_id": best_lever["variant_id"],
            "family": best_lever["family"],
            "label": best_lever["label"],
            "buy_pct": best_lever["buy_pct"],
            "buy_delta_pp_vs_base":
                best_lever["buy_delta_pp_vs_base"],
            "why": best_lever["why"],
        },
        "banned_patterns": BANNED_PATTERNS,
        "banned_pattern_check": {
            "checked_fields": list(CHECKED_FIELDS),
            "angles_checked": len(angles),
            "violations": violations,
            "note": (
                "Every generated copy field is machine-checked "
                "against banned_patterns. Guardrails and the "
                "banned list itself are excluded — they describe "
                "the refused patterns, they are not copy. A "
                "violation here usually means the product name "
                "itself contains a refused pattern; rename the "
                "claim, do not ship it."),
        },
        "claim_warning": CLAIM_WARNING,
        "warnings": [
            CLAIM_WARNING,
            "No invented testimonials, reviews, ratings, or sales "
            "figures are generated — ever. If real customers say "
            "something good, quote them with permission and "
            "attribution; until then, proof means evidence about "
            "the product, not praise.",
            "Each angle's honesty_guardrail states what must be "
            "true before the angle may be used. An angle whose "
            "guardrail is not met must not be used, however well "
            "it might convert.",
            "Angles answer objections in synthetic-vote order. "
            "Real buyers may object to different things; treat "
            "the order as a hypothesis to validate, not a fact.",
        ] + ([caution] if caution else []),
        "honest_scope": (
            "Deterministic rule-based personas, not real customers "
            "and not LLMs. Directional pre-test only; these copy "
            "angles are hypotheses to validate with real buyers, "
            "not proven copy."),
    }
    result["copy_hash"] = sha256_text(canonical(
        {k: v for k, v in result.items() if k != "copy_hash"}))
    return result
