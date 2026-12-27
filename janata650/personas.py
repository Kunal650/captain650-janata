"""Deterministic persona engine.

Hierarchy (Captain650 is boss):
    Captain650 -> 10 department heads -> 100 mohalla captains -> 10,000 personas

Every persona is a synthetic archetype generated from a seed. No real
people. No caste, religion, politics, or health attributes — ever.
Same seed always produces the identical roster and roster hash.
"""
import hashlib
import json
import random
from collections import Counter

MOHALLAS = 100
PER_MOHALLA = 100
TOTAL = MOHALLAS * PER_MOHALLA  # exactly 10,000
DEPARTMENTS = 10

ARCHETYPES = [
    "student", "homemaker", "salaried_professional", "small_shop_owner",
    "gig_worker", "farmer", "retired", "young_parent", "tech_worker",
    "teacher", "driver", "artisan", "nurse", "salesperson",
]
CITY_TIERS = ["metro", "tier1", "tier2", "tier3", "rural"]
AGE_BANDS = ["18-24", "25-34", "35-44", "45-54", "55+"]
# (label, approx monthly household income INR midpoint used only for scoring)
INCOME_BANDS = [
    ("under_15k", 12000), ("15k_30k", 22000), ("30k_60k", 45000),
    ("60k_1l", 80000), ("1l_2l", 150000), ("above_2l", 300000),
]
LANGUAGES = ["hindi", "english", "tamil", "telugu", "bengali", "marathi",
             "kannada", "malayalam", "gujarati", "punjabi"]
CHANNELS = ["online_marketplace", "quick_commerce", "local_store",
            "brand_website", "social_commerce", "wholesale_market"]
TRUST_DRIVERS = ["cod", "free_delivery", "warranty", "easy_returns",
                 "made_in_india", "natural_ingredients", "discount",
                 "emi", "quality_certified", "local_language_support",
                 "friend_recommendation", "trial_pack"]
CATEGORIES = ["food_beverage", "beauty_personal_care", "fashion",
              "electronics", "home_kitchen", "education", "fintech",
              "travel", "fitness", "kids_family"]

# Archetype -> categories they lean towards (affinity bias, transparent).
ARCHETYPE_LEAN = {
    "student": ["education", "electronics", "food_beverage", "fashion"],
    "homemaker": ["home_kitchen", "food_beverage", "kids_family"],
    "salaried_professional": ["fintech", "travel", "electronics"],
    "small_shop_owner": ["fintech", "electronics", "home_kitchen"],
    "gig_worker": ["fintech", "food_beverage", "electronics"],
    "farmer": ["home_kitchen", "food_beverage", "fintech"],
    "retired": ["travel", "home_kitchen", "food_beverage"],
    "young_parent": ["kids_family", "education", "home_kitchen"],
    "tech_worker": ["electronics", "fitness", "fintech", "travel"],
    "teacher": ["education", "travel", "beauty_personal_care"],
    "driver": ["food_beverage", "fintech", "fashion"],
    "artisan": ["fashion", "home_kitchen", "fintech"],
    "nurse": ["fitness", "beauty_personal_care", "education"],
    "salesperson": ["fashion", "travel", "electronics"],
}


def canonical(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def mohalla_profile(mohalla_id: int, rng: random.Random) -> dict:
    """Each mohalla (neighbourhood) has a stable character."""
    return {
        "mohalla_id": mohalla_id,
        "captain": f"mohalla-captain-{mohalla_id:03d}",
        "department": mohalla_id // (MOHALLAS // DEPARTMENTS),
        "city_tier": rng.choices(CITY_TIERS, weights=[18, 22, 26, 20, 14])[0],
        "primary_language": rng.choice(LANGUAGES),
        "dominant_channel": rng.choice(CHANNELS),
    }


def generate_roster(seed: int = 650) -> list:
    """Generate exactly 10,000 personas deterministically from `seed`."""
    rng = random.Random(seed)
    mohallas = [mohalla_profile(i, rng) for i in range(MOHALLAS)]
    roster = []
    for m in mohallas:
        for slot in range(PER_MOHALLA):
            archetype = rng.choice(ARCHETYPES)
            # Income skews with city tier, transparently.
            tier_bias = {"metro": 2, "tier1": 1, "tier2": 0,
                         "tier3": -1, "rural": -1}[m["city_tier"]]
            income_idx = min(len(INCOME_BANDS) - 1,
                             max(0, rng.randint(0, 4) + tier_bias))
            if archetype in ("student", "gig_worker", "driver"):
                income_idx = min(income_idx, 2)
            if archetype in ("tech_worker", "salaried_professional"):
                income_idx = max(income_idx, 2)
            income_label, income_mid = INCOME_BANDS[income_idx]
            language = (m["primary_language"] if rng.random() < 0.7
                        else rng.choice(LANGUAGES))
            channel = (m["dominant_channel"] if rng.random() < 0.55
                       else rng.choice(CHANNELS))
            affinities = {}
            for cat in CATEGORIES:
                base = rng.uniform(0.05, 0.65)
                if cat in ARCHETYPE_LEAN[archetype]:
                    base += rng.uniform(0.15, 0.35)
                affinities[cat] = round(min(0.98, base), 4)
            persona = {
                "id": f"janata-{m['mohalla_id']:03d}-{slot:03d}",
                "mohalla_id": m["mohalla_id"],
                "captain": m["captain"],
                "department": m["department"],
                "archetype": archetype,
                "segment": f"{archetype}_{m['city_tier']}",
                "city_tier": m["city_tier"],
                "age_band": rng.choice(AGE_BANDS),
                "income_band": income_label,
                "income_mid_inr": income_mid,
                "language": language,
                "channel": channel,
                "price_sensitivity": round(rng.uniform(0.1, 1.0), 4),
                "trust_drivers": sorted(rng.sample(TRUST_DRIVERS, 3)),
                "category_affinities": affinities,
            }
            roster.append(persona)
    assert len(roster) == TOTAL
    return roster


def roster_hash(roster: list) -> str:
    return sha256_text(canonical(roster))


def roster_summary(roster: list) -> dict:
    def top(key):
        return dict(Counter(p[key] for p in roster).most_common())
    return {
        "total_personas": len(roster),
        "mohallas": MOHALLAS,
        "personas_per_mohalla": PER_MOHALLA,
        "department_heads": DEPARTMENTS,
        "boss": "Captain650",
        "roster_hash": roster_hash(roster),
        "by_archetype": top("archetype"),
        "by_city_tier": top("city_tier"),
        "by_income_band": top("income_band"),
        "by_language": top("language"),
        "by_channel": top("channel"),
    }
