import re

TYPES = {
    "Circular": ["परिपत्र", "circular"],
    "Notification": ["अधिसूचना", "notification"],
    "Office Order": ["कार्यालय आदेश", "office order", "आदेश", "order"],
    "Notice": ["सूचना", "notice"],
}

def detect_type(text):
    low = text.lower()
    for name, words in TYPES.items():
        if any(w in low for w in words):
            return name
    return "Unknown"

MONTHS = r"(?:जनवरी|फरवरी|मार्च|अप्रैल|मई|जून|जुलाई|अगस्त|सितम्बर|सितंबर|अक्तूबर|अक्टूबर|नवम्बर|नवंबर|दिसम्बर|दिसंबर|January|February|March|April|May|June|July|August|September|October|November|December)"

def extract_metadata(text):
    head = text[:3000]   # the real date and reference are near the top

    # 1) Prefer dates written with a month name: "10 सितम्बर, 2026" / "10th September, 2026"
    date = re.search(rf"\b\d{{1,2}}(?:st|nd|rd|th)?\s*{MONTHS}\s*,?\s*\d{{4}}", head)
    if not date:
        date = re.search(r"\b\d{1,2}[/.\-]\d{1,2}[/.\-]\d{2,4}\b", head)

    # 2) Reference numbers inside square brackets: [फा. सं. 82/...] or [F. No. 82/...]
    ref = re.search(r"\[\s*(?:फा\.?\s*सं\.?|F\.?\s*No\.?)\s*([^\]]+)\]", text)
    if not ref:
        ref = re.search(r"(?:संख्या|No\.)\s*[:\-]?\s*([\w\-/().]{4,})", head)

    # 3) Subject line, if the document has one
    subj = re.search(r"(?:विषय|Subject)\s*[:\-]\s*(.+)", text)

    return {
        "doc_type": detect_type(text),
        "date": date.group(0) if date else None,
        "reference_no": ref.group(1).strip() if ref else None,
        "subject": subj.group(1).strip() if subj else None,
    }