import argparse
import mimetypes
import os
import re
import smtplib
from email.message import EmailMessage
from pathlib import Path
from dotenv import load_dotenv
from rapidocr import RapidOCR

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

EMAIL_REGEX = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}


def extract_emails_from_image(image_path: Path) -> list[str]:
    """Run RapidOCR on a screenshot and return unique email addresses found."""
    ocr = RapidOCR()
    result = ocr(str(image_path))
    texts = result.txts if hasattr(result, "txts") and result.txts else []
    joined = " ".join(str(t) for t in texts)
    # Remove spaces that OCR sometimes inserts around '@' or '.'
    cleaned = re.sub(r"\s*@\s*", "@", joined)
    return list(dict.fromkeys(EMAIL_REGEX.findall(cleaned)))


def resolve_recipient(cli_to: str | None, cli_image: str | None) -> str:
    """Resolve recipient email from CLI args, screenshot OCR, or interactive input."""
    if cli_to:
        return cli_to.strip()

    user_input = cli_image
    if not user_input:
        default_env = os.getenv("RECIPIENT_EMAIL", "")
        prompt = (
            "Enter recipient email OR drag & drop a screenshot path"
            + (f" [Enter for {default_env}]" if default_env else "")
            + ": "
        )
        user_input = input(prompt).strip().strip('"').strip("'")

    if not user_input:
        fallback = os.getenv("RECIPIENT_EMAIL", "").strip()
        if fallback:
            return fallback
        raise ValueError("No recipient email or screenshot provided.")

    candidate_path = Path(user_input)
    if not candidate_path.is_absolute():
        rel_candidate = BASE_DIR / candidate_path
        if rel_candidate.exists():
            candidate_path = rel_candidate

    if candidate_path.exists() and candidate_path.suffix.lower() in IMAGE_EXTS:
        emails = extract_emails_from_image(candidate_path)
        if not emails:
            raise ValueError(f"No email address found in screenshot: {candidate_path}")
        if len(emails) == 1:
            confirm = input(f"Found '{emails[0]}'. Send to this email? [Y/n]: ").strip().lower()
            if confirm in ("", "y", "yes"):
                return emails[0]
            raise ValueError("Cancelled by user.")

        print("Multiple emails found in screenshot:")
        for idx, addr in enumerate(emails, start=1):
            print(f"  {idx}. {addr}")
        choice = int(input("Pick number: ").strip())
        return emails[choice - 1]

    if EMAIL_REGEX.fullmatch(user_input):
        return user_input

    raise ValueError(f"Invalid email or missing screenshot file: {user_input}")


parser = argparse.ArgumentParser(description="Send Full Stack application email")
parser.add_argument("--to", help="Recipient email address")
parser.add_argument("--image", help="Path to screenshot containing recipient email")
args = parser.parse_args()

SENDER_EMAIL = os.getenv("SENDER_EMAIL", "your_email@gmail.com")
RECIPIENT_EMAIL = resolve_recipient(args.to, args.image)
APP_PASSWORD = os.getenv("EMAIL_APP_PASSWORD")

if not APP_PASSWORD:
    raise RuntimeError(
        "Missing EMAIL_APP_PASSWORD. Add it to .env or set $env:EMAIL_APP_PASSWORD before running."
    )

msg = EmailMessage()
msg["Subject"] = "Application for Full Stack Developer Role — Suman Yadav"
msg["From"] = SENDER_EMAIL
msg["To"] = RECIPIENT_EMAIL

# Plain-text fallback body
msg.set_content(
    "Hello Hiring Team,\n\n"
    "I am Suman Yadav, a Full Stack Developer, writing to apply for the Full Stack Developer position.\n\n"
    "I build fast, production-ready web applications end-to-end using TypeScript, React, Next.js, "
    "Node.js, PostgreSQL, and AWS—with a strong focus on clean UI architecture and reliable APIs.\n\n"
    "You can explore my work here:\n"
    "- Portfolio: https://suman.buzz/\n"
    "- GitHub: https://github.com/Sumanyadava\n"
    "- LinkedIn: https://www.linkedin.com/in/suman-yadav-7a6115227/\n\n"
    "I have attached my resume for your review and would welcome the opportunity to discuss "
    "how I can contribute to your engineering team.\n\n"
    "Best regards,\n"
    "Suman Yadav"
)

# HTML body
msg.add_alternative(
    """
    <!DOCTYPE html>
    <html>
      <body style="margin:0; padding:24px; background-color:#f9fafb; font-family:-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif; color:#111827;">
        <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:600px; margin:0 auto; background-color:#ffffff; border:1px solid #e5e7eb; border-radius:8px; overflow:hidden;">
          <tr>
            <td style="padding:28px 32px;">
              <p style="margin:0 0 16px; font-size:15px; line-height:1.6;">Hello Hiring Team,</p>
              <p style="margin:0 0 16px; font-size:15px; line-height:1.6;">
                I am <strong>Suman Yadav</strong>, a <strong>Full Stack Developer</strong>, writing to apply for the
                <strong>Full Stack Developer</strong> role on your team.
              </p>
              <p style="margin:0 0 16px; font-size:15px; line-height:1.6;">
                I build fast, scalable web applications end-to-end using
                <strong>TypeScript, React, Next.js, Node.js, PostgreSQL, and AWS</strong>,
                combining crisp frontend architecture with reliable backend APIs.
              </p>
              <p style="margin:0 0 20px; font-size:15px; line-height:1.6;">
                Please find my resume attached for your review. I would welcome the chance to connect
                and discuss how I can contribute to your engineering team.
              </p>

              <table role="presentation" cellpadding="0" cellspacing="0" style="margin:0 0 24px;">
                <tr>
                  <td style="padding-right:10px;">
                    <a href="https://suman.buzz/" style="display:inline-block; padding:9px 16px; background-color:#111827; color:#ffffff; text-decoration:none; font-size:13px; font-weight:600; border-radius:6px;">
                      Portfolio
                    </a>
                  </td>
                  <td style="padding-right:10px;">
                    <a href="https://github.com/Sumanyadava" style="display:inline-block; padding:9px 16px; background-color:#f3f4f6; color:#111827; text-decoration:none; font-size:13px; font-weight:600; border:1px solid #d1d5db; border-radius:6px;">
                      GitHub
                    </a>
                  </td>
                  <td>
                    <a href="https://www.linkedin.com/in/suman-yadav-7a6115227/" style="display:inline-block; padding:9px 16px; background-color:#f3f4f6; color:#111827; text-decoration:none; font-size:13px; font-weight:600; border:1px solid #d1d5db; border-radius:6px;">
                      LinkedIn
                    </a>
                  </td>
                </tr>
              </table>

              <p style="margin:0; font-size:14px; line-height:1.6; color:#374151; border-top:1px solid #e5e7eb; padding-top:16px;">
                Best regards,<br />
                <strong style="color:#111827;">Suman Yadav</strong><br />
                <span style="font-size:13px; color:#6b7280;">Full Stack Developer · <a href="https://suman.buzz/" style="color:#2563eb; text-decoration:none;">suman.buzz</a></span>
              </p>
            </td>
          </tr>
        </table>
      </body>
    </html>
    """,
    subtype="html",
)

# Attach resume PDF (resolved relative to this script's folder if not absolute)
raw_path = Path(os.getenv("RESUME_PATH", "Suman_Frontend_resume.pdf"))
file_path = raw_path if raw_path.is_absolute() else BASE_DIR / raw_path

if not file_path.exists():
    raise FileNotFoundError(f"Resume PDF not found at: {file_path}")

mime_type, _ = mimetypes.guess_type(file_path)
maintype, subtype = (mime_type or "application/octet-stream").split("/", 1)
msg.add_attachment(
    file_path.read_bytes(),
    maintype=maintype,
    subtype=subtype,
    filename=file_path.name,
)
print(f"Attached resume: {file_path.name} ({file_path.stat().st_size} bytes)")

with smtplib.SMTP("smtp.gmail.com", 587) as server:
    server.starttls()
    server.login(SENDER_EMAIL, APP_PASSWORD)
    server.send_message(msg)
    print(f"Application email sent to {RECIPIENT_EMAIL}.")
