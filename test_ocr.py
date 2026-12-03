import sys
from ocr_utils import extract_any

path = sys.argv[1]
force = "--ocr" in sys.argv
text, mode = extract_any(path, force_ocr=force)
print("MODE:", mode)
open("out.txt", "w", encoding="utf-8").write(text)
print("Saved to out.txt")