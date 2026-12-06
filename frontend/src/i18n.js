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
    source: { tcb: "TCB", csv: "Imported", user: "User report", sample: "Sample" },
  },
};

const BN_DIGITS = "০১২৩৪৫৬৭৮৯";
export function num(n, lang) {
  const s = Math.round(n).toLocaleString("en-IN");
  return lang === "bn" ? s.replace(/\d/g, (d) => BN_DIGITS[d]) : s;
}

export function fmtDate(iso, lang) {
  return new Date(iso + "T00:00:00").toLocaleDateString(lang === "bn" ? "bn-BD" : "en-GB", {
    day: "numeric", month: "short", year: "numeric",
  });
}
