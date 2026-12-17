from __future__ import annotations

import random
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from playwright.sync_api import BrowserContext, Page, sync_playwright

from config import PROFILE_DIR


CAPTCHA_INDICATORS = (
    "verify you are human",
    "cf-turnstile",
    "hcaptcha",
    "recaptcha",
    "security check",
)


@contextmanager
def persistent_browser(
    *,
    headless: bool = False,
    profile_dir: Path = PROFILE_DIR,
) -> Iterator[BrowserContext]:
    """Launch Chromium with a persistent user data dir so portal logins persist."""
    profile_dir.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=str(profile_dir),
            headless=headless,
            viewport={"width": 1366, "height": 860},
            args=["--disable-blink-features=AutomationControlled"],
        )
        try:
            yield context
        finally:
            context.close()


def has_captcha_or_gate(page: Page) -> bool:
    """Detect anti-bot or CAPTCHA gates so the runner pauses for manual review."""
    try:
        content = page.content().lower()
    except Exception:
        return False
    return any(marker in content for marker in CAPTCHA_INDICATORS)


def human_pause(min_sec: float = 1.5, max_sec: float = 3.5) -> None:
    """Sleep a randomized human-like interval between browser actions."""
    time.sleep(random.uniform(min_sec, max_sec))
