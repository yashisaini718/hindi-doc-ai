import re
import cv2
import numpy as np
import pymupdf
import pytesseract

# Keep YOUR Tesseract path here if it was different
pytesseract.pytesseract.tesseract_cmd = r"/opt/homebrew/bin/tesseract"

COMMON_HI = {"का", "के", "की", "है", "हैं", "में", "और", "को", "से",
             "पर", "कि", "यह", "इस", "लिए", "ने", "एक"}


# ---- NEW: digit cleanup ----
def fix_digits(text):
    text = re.sub(r"(?<=\d)[lI|](?![A-Za-z])", "1", text)   # 8l -> 81
    text = re.sub(r"(?<![A-Za-z])[lI|](?=\d)", "1", text)   # l0 -> 10
    return text


def ocr_image(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    _, thr = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    text = pytesseract.image_to_string(thr, lang="hin+eng", config="--oem 1 --psm 3")
    return fix_digits(text)          # <-- NEW: fix applied here (covers images AND PDF pages)


def extract_pdf(path):
    doc = pymupdf.open(path)
    text = "\n".join(page.get_text() for page in doc)
    return text, "native"


def looks_garbled(text):
    words = re.findall(r"[\u0900-\u097F]+", text)
    if len(words) < 20:
        return False
    ratio = sum(w in COMMON_HI for w in words) / len(words)
    return ratio < 0.15


def ocr_pdf(path, dpi=200):
    doc = pymupdf.open(path)
    pages = []
    for i, page in enumerate(doc, 1):
        print(f"OCR page {i}/{len(doc)}...", flush=True)
        pix = page.get_pixmap(dpi=dpi, alpha=False)
        img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.h, pix.w, 3)
        pages.append(ocr_image(cv2.cvtColor(img, cv2.COLOR_RGB2BGR)))
    return "\n".join(pages), "ocr"


def extract_any(path, force_ocr=False):
    if path.lower().endswith(".pdf"):
        if not force_ocr:
            text, mode = extract_pdf(path)
            if not looks_garbled(text):
                return text, mode
        return ocr_pdf(path)
    img = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)
    return ocr_image(img), "ocr"