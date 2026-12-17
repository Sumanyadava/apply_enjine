import re
import sys
from pathlib import Path
from rapidocr import RapidOCR

EMAIL_REGEX = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")

# Accept image path from CLI argument or interactive prompt (supports drag & drop)
raw_input = sys.argv[1] if len(sys.argv) > 1 else input("Drop image path (or type email): ")
cleaned_input = raw_input.strip().strip('"').strip("'")

if EMAIL_REGEX.fullmatch(cleaned_input):
    print(f"Email detected directly: {cleaned_input}")
    sys.exit(0)

image_path = Path(cleaned_input)
if not image_path.is_absolute():
    local_candidate = Path(__file__).resolve().parent / image_path
    if local_candidate.exists():
        image_path = local_candidate

if not image_path.exists():
    print(f"Image not found: {image_path}")
    print("Tip: Drag & drop an image file (.png/.jpg), or run send_email.py to send an email.")
    sys.exit(1)

ocr = RapidOCR()
result = ocr(str(image_path))
texts = result.txts if hasattr(result, "txts") and result.txts else []

joined = " ".join(str(t) for t in texts)
cleaned = re.sub(r"\s*@\s*", "@", joined)
emails = list(dict.fromkeys(EMAIL_REGEX.findall(cleaned)))

print("\n--- Extracted Emails ---")
if emails:
    for email in emails:
        print(email)
else:
    print("No email addresses found.")
