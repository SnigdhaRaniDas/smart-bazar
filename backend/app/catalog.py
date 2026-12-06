"""Item catalogue: the vegetables, fish and staples Smart Bazar tracks.

`aliases` are the Bangla/English spellings that appear in official price
lists (TCB, DAM). The collector uses them to match a row to an item.
"""

ITEMS = [
    # slug, name_en, name_bn, category, unit, aliases
    ("potato", "Potato", "আলু", "vegetable", "kg", ["আলু", "আলু (দেশী)", "potato"]),
    ("onion-local", "Onion (local)", "পেঁয়াজ (দেশী)", "vegetable", "kg", ["পেঁয়াজ (দেশী)", "পিঁয়াজ (দেশী)", "দেশী পেঁয়াজ", "onion (local)"]),
    ("onion-imported", "Onion (imported)", "পেঁয়াজ (আমদানি)", "vegetable", "kg", ["পেঁয়াজ (আমদানি)", "পিঁয়াজ (আমদানি)", "আমদানি পেঁয়াজ", "onion (imported)"]),
    ("garlic-local", "Garlic (local)", "রসুন (দেশী)", "vegetable", "kg", ["রসুন (দেশী)", "দেশী রসুন", "garlic (local)"]),
    ("ginger", "Ginger", "আদা", "vegetable", "kg", ["আদা", "আদা (দেশী)", "আদা (আমদানি)", "ginger"]),
    ("green-chili", "Green chili", "কাঁচা মরিচ", "vegetable", "kg", ["কাঁচা মরিচ", "কাঁচামরিচ", "green chili"]),
    ("tomato", "Tomato", "টমেটো", "vegetable", "kg", ["টমেটো", "tomato"]),
    ("brinjal", "Brinjal", "বেগুন", "vegetable", "kg", ["বেগুন", "brinjal", "eggplant"]),
    ("pointed-gourd", "Pointed gourd", "পটল", "vegetable", "kg", ["পটল", "pointed gourd"]),
    ("cucumber", "Cucumber", "শসা", "vegetable", "kg", ["শসা", "cucumber"]),
    ("bitter-gourd", "Bitter gourd", "করলা", "vegetable", "kg", ["করলা", "bitter gourd"]),
    ("cauliflower", "Cauliflower", "ফুলকপি", "vegetable", "piece", ["ফুলকপি", "cauliflower"]),
    ("cabbage", "Cabbage", "বাঁধাকপি", "vegetable", "piece", ["বাঁধাকপি", "বাধাকপি", "cabbage"]),
    ("pumpkin", "Pumpkin", "মিষ্টি কুমড়া", "vegetable", "kg", ["মিষ্টি কুমড়া", "pumpkin"]),
    ("bottle-gourd", "Bottle gourd", "লাউ", "vegetable", "piece", ["লাউ", "bottle gourd"]),
    ("carrot", "Carrot", "গাজর", "vegetable", "kg", ["গাজর", "carrot"]),
    ("hilsa", "Hilsa (ilish)", "ইলিশ", "fish", "kg", ["ইলিশ", "ইলিশ মাছ", "hilsa"]),
    ("rui", "Rui", "রুই", "fish", "kg", ["রুই", "রুই মাছ", "rui", "rohu"]),
    ("katla", "Katla", "কাতলা", "fish", "kg", ["কাতলা", "কাতলা মাছ", "katla"]),
    ("pangas", "Pangas", "পাঙ্গাস", "fish", "kg", ["পাঙ্গাস", "পাঙ্গাশ", "পাঙ্গাস মাছ", "pangas"]),
    ("tilapia", "Tilapia", "তেলাপিয়া", "fish", "kg", ["তেলাপিয়া", "তেলাপিয়া মাছ", "tilapia"]),
    ("shrimp-golda", "Shrimp (golda)", "গলদা চিংড়ি", "fish", "kg", ["গলদা চিংড়ি", "চিংড়ি (গলদা)", "golda"]),
    ("rice-coarse", "Rice (coarse)", "চাল (মোটা)", "other", "kg", ["চাল (মোটা)", "মোটা চাল", "rice (coarse)"]),
    ("lentil-coarse", "Lentil (coarse)", "মশুর ডাল (বড় দানা)", "other", "kg", ["মশুর ডাল (বড় দানা)", "মসুর ডাল (বড় দানা)", "lentil (coarse)"]),
    ("egg-farm", "Egg (farm, 4 pcs)", "ডিম (ফার্ম)", "other", "hali", ["ডিম (ফার্ম)", "ফার্মের ডিম", "egg (farm)"]),
    ("chicken-broiler", "Chicken (broiler)", "মুরগী (ব্রয়লার)", "other", "kg", ["মুরগী (ব্রয়লার)", "মুরগি (ব্রয়লার)", "ব্রয়লার মুরগী", "broiler"]),
]

# Coordinates are approximate (to the nearest ~100 m) and should be checked on a map
# before launch. Users can still compare prices without location.
MARKETS = [
    # slug, name, city, area, lat, lng, kind
    ("tcb-dhaka", "Dhaka city average (TCB)", "Dhaka", None, 23.8103, 90.4125, "average"),
    ("karwan-bazar", "Karwan Bazar", "Dhaka", "Tejgaon", 23.7509, 90.3935, "market"),
    ("mohammadpur-krishi", "Mohammadpur Krishi Market", "Dhaka", "Mohammadpur", 23.7664, 90.3575, "market"),
    ("hatirpool", "Hatirpool Bazar", "Dhaka", "Hatirpool", 23.7400, 90.3920, "market"),
    ("new-market-kitchen", "New Market Kitchen Market", "Dhaka", "New Market", 23.7330, 90.3840, "market"),
    ("shantinagar", "Shantinagar Bazar", "Dhaka", "Shantinagar", 23.7390, 90.4140, "market"),
    ("malibagh", "Malibagh Bazar", "Dhaka", "Malibagh", 23.7480, 90.4150, "market"),
    ("rampura", "Rampura Bazar", "Dhaka", "Rampura", 23.7620, 90.4210, "market"),
    ("gulshan-1-kitchen", "Gulshan-1 Kitchen Market", "Dhaka", "Gulshan", 23.7800, 90.4160, "market"),
    ("mirpur-1", "Mirpur-1 Kacha Bazar", "Dhaka", "Mirpur", 23.7980, 90.3530, "market"),
    ("mirpur-11", "Mirpur-11 Bazar", "Dhaka", "Mirpur", 23.8190, 90.3650, "market"),
    ("uttara-rajlakshmi", "Uttara Rajlakshmi Kitchen Market", "Dhaka", "Uttara", 23.8640, 90.4000, "market"),
    ("jatrabari", "Jatrabari Kacha Bazar", "Dhaka", "Jatrabari", 23.7100, 90.4340, "market"),
]


def normalise(text: str) -> str:
    """Lower-case, collapse spaces, unify brackets, so names compare reliably."""
    text = (text or "").strip().lower()
    text = text.replace("（", "(").replace("）", ")").replace("‌", "").replace("‍", "")
    text = " ".join(text.split())
    text = text.replace("( ", "(").replace(" )", ")")
    return text


ALIAS_TO_SLUG = {normalise(alias): slug for slug, *_rest, aliases in ITEMS for alias in aliases}


def match_item(name: str) -> str | None:
    """Return the item slug for a price-list name, or None if we don't track it."""
    key = normalise(name)
    if key in ALIAS_TO_SLUG:
        return ALIAS_TO_SLUG[key]
    # Fall back to "name starts with alias" so e.g. "আলু (দেশী) /কেজি" still matches,
    # preferring the longest alias so "পেঁয়াজ (দেশী)" beats "পেঁয়াজ".
    best = None
    for alias, slug in ALIAS_TO_SLUG.items():
        if key.startswith(alias) and (best is None or len(alias) > len(best[0])):
            best = (alias, slug)
    return best[1] if best else None


def seed_catalog(db) -> None:
    """Insert catalogue items and markets that aren't in the database yet."""
    from .models import Item, Market

    existing = {s for (s,) in db.query(Item.slug).all()}
    for slug, en, bn, cat, unit, _aliases in ITEMS:
        if slug not in existing:
            db.add(Item(slug=slug, name_en=en, name_bn=bn, category=cat, unit=unit))
    existing_m = {s for (s,) in db.query(Market.slug).all()}
    for slug, name, city, area, lat, lng, kind in MARKETS:
        if slug not in existing_m:
            db.add(Market(slug=slug, name=name, city=city, area=area, lat=lat, lng=lng, kind=kind))
    db.commit()
