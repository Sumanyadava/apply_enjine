import random
import time
from playwright.sync_api import sync_playwright

START_WAIT_SEC = 100
MIN_DELAY_SEC = 10
MAX_DELAY_SEC = 40

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()

    # 1. Pause so you can open Indeed, log in, and apply your filters
    print(f"Browser opened. You have {START_WAIT_SEC}s to navigate and set filters...")
    time.sleep(START_WAIT_SEC)

    # 2. Grab all job title links in the left-hand list
    job_cards = page.locator("a.jcs-JobTitle")
    total_jobs = job_cards.count()
    print(f"Found {total_jobs} job cards on the current page.")

   
    input("\nFinished this page. Press Enter to close the browser...")
    browser.close()