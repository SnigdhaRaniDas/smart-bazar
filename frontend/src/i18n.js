// Interface text in Bangla and English.
export const TEXT = {
  bn: {
    title: "স্মার্ট বাজার",
    tagline: "আজকের বাজার দর, এক নজরে",
    search: "সবজি বা মাছ খুঁজুন…",
    all: "সব", vegetable: "সবজি", fish: "মাছ", other: "অন্যান্য",
    perUnit: { kg: "প্রতি কেজি", piece: "প্রতি পিস", hali: "প্রতি হালি" },
    week: "১ সপ্তাহে", month: "১ মাসে",
    updated: "হালনাগাদ", sample: "নমুনা তথ্য",
    sampleNote: "এগুলো নমুনা দাম, আসল নয়। আসল দাম যোগ হলে এই বার্তা চলে যাবে।",
    loading: "লোড হচ্ছে…", empty: "কিছু পাওয়া যায়নি", error: "দাম আনা যায়নি। আবার চেষ্টা করুন।",
    back: "← ফিরে যান", trend: "দামের ধারা", days: "দিন", low: "সর্বনিম্ন", high: "সর্বোচ্চ",
    source: { tcb: "টিসিবি", csv: "আমদানি করা", user: "ব্যবহারকারী", sample: "নমুনা" },
    compare: "কোন বাজারে কত দাম", useLocation: "আমার কাছের বাজার দেখাও", locating: "অবস্থান খোঁজা হচ্ছে…",
    locationDenied: "অবস্থান পাওয়া যায়নি। দাম অনুযায়ী সাজানো হলো।", within: "এর মধ্যে", anyDistance: "যেকোনো দূরত্ব",
    km: "কিমি", cheapest: "সবচেয়ে সস্তা", cityAvg: "ঢাকার গড় দাম", reports: "জন জানিয়েছেন", noMarkets: "এই এলাকায় এখনো দাম নেই।",
    directions: "পথ দেখুন", report: "আপনার বাজারের দাম জানান", reportHelp: "আজ বাজারে যে দাম দেখলেন, তা লিখুন। এতে সবাই উপকৃত হবে।",
    demoLocation: "ডেমো: আপনার অবস্থান কারওয়ান বাজার ধরা হয়েছে।",
    demoMap: "প্রিভিউতে মানচিত্রের ছবি দেখা যায় না; আসল অ্যাপে রাস্তা ও এলাকা দেখাবে।",
    demoBanner: "ডিজাইন প্রিভিউ: সব দাম নমুনা, আসল নয়।",
    market: "বাজার", price: "দাম (৳)", send: "পাঠান", sending: "পাঠানো হচ্ছে…", thanks: "ধন্যবাদ! আপনার দাম যোগ হয়েছে।",
  },
  en: {
    title: "Smart Bazar",
    tagline: "Today's market prices at a glance",
    search: "Search vegetables or fish…",
    all: "All", vegetable: "Vegetables", fish: "Fish", other: "Other",
    perUnit: { kg: "per kg", piece: "per piece", hali: "per 4 pcs" },
    week: "1 week", month: "1 month",
    updated: "Updated", sample: "Sample data",
    sampleNote: "These are sample prices, not real ones. This note disappears once real prices are loaded.",
    loading: "Loading…", empty: "Nothing found", error: "Couldn't load prices. Please try again.",
    back: "← Back", trend: "Price trend", days: "days", low: "Low", high: "High",
    source: { tcb: "TCB", csv: "Imported", user: "User reports", sample: "Sample" },
    compare: "Prices across markets", useLocation: "Show markets near me", locating: "Finding your location…",
    locationDenied: "Couldn't get your location. Sorted by price instead.", within: "within", anyDistance: "Any distance",
    km: "km", cheapest: "Cheapest", cityAvg: "Dhaka average", reports: "reports", noMarkets: "No prices in this area yet.",
    directions: "Directions", report: "Report a price", reportHelp: "Saw a price at the bazar today? Share it to help everyone.",
    demoLocation: "Demo: your location is set to Karwan Bazar.",
    demoMap: "The preview can't load map images; the real app shows streets and areas here.",
    demoBanner: "Design preview: all prices are sample data, not real.",
    market: "Market", price: "Price (৳)", send: "Send", sending: "Sending…", thanks: "Thanks! Your price was added.",
  },
};

const BN_DIGITS = "০১২৩৪৫৬৭৮৯";
export function num(n, lang) {
  const s = Math.round(n).toLocaleString("en-IN");
  return lang === "bn" ? s.replace(/\d/g, (d) => BN_DIGITS[d]) : s;
}

export function km(n, lang) {
  const s = n.toFixed(1);
  return lang === "bn" ? s.replace(/\d/g, (d) => BN_DIGITS[d]) : s;
}

export function fmtDate(iso, lang) {
  return new Date(iso + "T00:00:00").toLocaleDateString(lang === "bn" ? "bn-BD" : "en-GB", {
    day: "numeric", month: "short", year: "numeric",
  });
}
