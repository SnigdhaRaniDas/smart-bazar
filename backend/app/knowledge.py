"""Seasons and storage tips for each item, in Bangla and English.

Seasons are general guidance for Bangladesh (peak supply months, when prices are usually
lowest and quality best). They vary by year and region: review them with someone who knows
the local bazar before launch. Months are 1-12.
"""

SEASONS = {
    "potato": [12, 1, 2, 3],
    "onion-local": [2, 3, 4, 5],
    "garlic-local": [3, 4, 5],
    "ginger": [12, 1, 2],
    "green-chili": [11, 12, 1, 2],
    "tomato": [12, 1, 2, 3],
    "brinjal": [11, 12, 1, 2],
    "pointed-gourd": [4, 5, 6, 7, 8],
    "cucumber": [3, 4, 5, 6],
    "bitter-gourd": [4, 5, 6, 7, 8],
    "cauliflower": [11, 12, 1, 2],
    "cabbage": [11, 12, 1, 2],
    "pumpkin": [12, 1, 2, 3, 4],
    "bottle-gourd": [11, 12, 1, 2],
    "carrot": [12, 1, 2, 3],
    "hilsa": [8, 9, 10],
    "shrimp-golda": [9, 10, 11],
}

# Fishing bans: hilsa catching and selling is banned for a period every year to protect
# spawning fish. Dates are set by the government each year; check before showing them.
NOTES = {
    "hilsa": {
        "bn": "প্রজনন মৌসুমে (সাধারণত অক্টোবরে প্রায় ৩ সপ্তাহ) ইলিশ ধরা ও বিক্রি নিষিদ্ধ থাকে। জাটকা (ছোট ইলিশ) কিনবেন না।",
        "en": "Catching and selling hilsa is banned for about 3 weeks in the breeding season (usually October). Don't buy jatka (baby hilsa).",
    },
}

TIPS = {
    "potato": ("ঠান্ডা, অন্ধকার ও বাতাস চলাচল করে এমন জায়গায় রাখুন। পেঁয়াজের পাশে রাখবেন না, সবুজ অংশ কেটে ফেলুন।",
               "Keep in a cool, dark, airy place, away from onions. Cut off any green parts."),
    "onion-local": ("শুকনো, বাতাস চলাচল করে এমন জায়গায় ঝুড়িতে রাখুন; ফ্রিজে নয়।",
                    "Store in a basket in a dry, airy place, not in the fridge."),
    "onion-imported": ("শুকনো, বাতাস চলাচল করে এমন জায়গায় রাখুন; দেশি পেঁয়াজের চেয়ে তাড়াতাড়ি ব্যবহার করুন।",
                       "Store somewhere dry and airy; use sooner than local onions."),
    "garlic-local": ("পুরো কোয়া শুকনো জায়গায় রাখলে কয়েক মাস ভালো থাকে।",
                     "Whole bulbs keep for months in a dry place."),
    "ginger": ("খোসাসহ কাগজে মুড়ে ফ্রিজে রাখলে ৩ সপ্তাহ পর্যন্ত ভালো থাকে।",
               "Wrapped in paper with the skin on, it keeps up to 3 weeks in the fridge."),
    "green-chili": ("বোঁটা ফেলে শুকনো পাত্রে ফ্রিজে রাখুন; এক সপ্তাহের বেশি ভালো থাকে।",
                    "Remove stems and keep dry in a container in the fridge; lasts over a week."),
    "tomato": ("পাকা টমেটো ফ্রিজে, কাঁচা টমেটো ঘরে রেখে পাকান।",
               "Ripe tomatoes in the fridge; let unripe ones ripen at room temperature."),
    "brinjal": ("২-৩ দিনের মধ্যে রান্না করুন; চকচকে ও ভারী বেগুন বেছে নিন।",
                "Cook within 2-3 days; choose shiny, heavy ones."),
    "pointed-gourd": ("শক্ত ও সবুজ পটল বেছে নিন; ফ্রিজে ৪-৫ দিন ভালো থাকে।",
                      "Choose firm, green ones; keeps 4-5 days in the fridge."),
    "cucumber": ("ফ্রিজের সবজির ড্রয়ারে রাখুন; এক সপ্তাহের মধ্যে খান।",
                 "Keep in the fridge's vegetable drawer; eat within a week."),
    "bitter-gourd": ("হলুদ হওয়ার আগে রান্না করুন; ফ্রিজে ৩-৪ দিন ভালো থাকে।",
                     "Cook before it turns yellow; keeps 3-4 days in the fridge."),
    "cauliflower": ("সাদা ও আঁটসাঁট ফুলকপি বেছে নিন; কাগজে মুড়ে ফ্রিজে রাখুন।",
                    "Pick white, tight heads; wrap in paper in the fridge."),
    "cabbage": ("আস্ত বাঁধাকপি ফ্রিজে দুই সপ্তাহ পর্যন্ত ভালো থাকে।",
                "A whole cabbage keeps up to two weeks in the fridge."),
    "pumpkin": ("আস্ত কুমড়া ঘরে এক মাস ভালো থাকে; কাটা টুকরো ফ্রিজে রাখুন।",
                "A whole pumpkin keeps a month at room temperature; refrigerate cut pieces."),
    "bottle-gourd": ("কচি ও হালকা লাউ বেছে নিন; ২-৩ দিনের মধ্যে রান্না করুন।",
                     "Choose young, light ones; cook within 2-3 days."),
    "carrot": ("পাতা কেটে ফ্রিজে রাখুন; দুই সপ্তাহ ভালো থাকে।",
               "Cut off the leaves and refrigerate; keeps two weeks."),
    "hilsa": ("উজ্জ্বল রুপালি রং, লাল কানকো ও শক্ত শরীর দেখে কিনুন। কেটে লবণ-হলুদ মাখিয়ে ফ্রিজারে রাখুন।",
              "Look for bright silver skin, red gills and firm flesh. Clean, rub with salt and turmeric, then freeze."),
    "rui": ("চোখ পরিষ্কার ও কানকো লাল কিনা দেখুন। কেটে ধুয়ে ফ্রিজারে রাখলে এক মাস ভালো থাকে।",
            "Check for clear eyes and red gills. Cleaned and frozen, it keeps a month."),
    "katla": ("চোখ পরিষ্কার ও কানকো লাল কিনা দেখুন। মাথা আলাদা করে ফ্রিজারে রাখুন।",
              "Check for clear eyes and red gills. Freeze the head separately."),
    "pangas": ("দাম কম, কাঁটা কম; শিশুদের জন্য ভালো। কেনার দিনই রান্না বা ফ্রিজারে রাখুন।",
               "Cheap and has few bones, good for children. Cook or freeze the same day."),
    "tilapia": ("জীবন্ত বা টাটকা মাছ কিনুন; কেটে ফ্রিজারে রাখলে দুই সপ্তাহ ভালো থাকে।",
                "Buy live or very fresh; cleaned and frozen, it keeps two weeks."),
    "shrimp-golda": ("মাথা শক্ত ও খোসা চকচকে দেখে কিনুন; কেনার দিনই ফ্রিজারে রাখুন।",
                     "Look for firm heads and shiny shells; freeze the same day."),
    "rice-coarse": ("ঢাকনা দেওয়া পাত্রে শুকনো জায়গায় রাখুন; কয়েকটি শুকনো মরিচ দিলে পোকা কম হয়।",
                    "Keep in a covered container somewhere dry; a few dried chilies help keep insects away."),
    "lentil-coarse": ("বায়ুরোধী পাত্রে রাখুন; কয়েক মাস ভালো থাকে।",
                      "Keep in an airtight container; lasts for months."),
    "egg-farm": ("ফ্রিজে রাখুন; ভাসলে ডিমটি পুরনো।",
                 "Keep in the fridge; if an egg floats in water, it is old."),
    "chicken-broiler": ("কেনার দিনই রান্না করুন বা ফ্রিজারে রাখুন; গোলাপি ও গন্ধহীন মাংস বেছে নিন।",
                        "Cook or freeze the same day; choose pink meat with no smell."),
}


def in_season(slug: str, month: int) -> bool:
    return month in SEASONS.get(slug, [])


def tips_for(slug: str) -> dict:
    bn, en = TIPS.get(slug, ("", ""))
    note = NOTES.get(slug, {})
    return {"tip_bn": bn, "tip_en": en, "note_bn": note.get("bn"), "note_en": note.get("en"),
            "season_months": SEASONS.get(slug, [])}
