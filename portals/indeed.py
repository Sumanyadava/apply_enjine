from __future__ import annotations

from playwright.sync_api import Page

from browser import has_captcha_or_gate, human_pause
from portals.base import BasePortalAdapter, DiscoveredJob, PortalStatus


class IndeedAdapter(BasePortalAdapter):
    portal_name = "Indeed"

    def login_url(self) -> str:
        return "https://secure.indeed.com/auth"

    def check_session(self, page: Page) -> PortalStatus:
        page.goto("https://in.indeed.com/", wait_until="domcontentloaded")
        human_pause(1.0, 2.0)
        if has_captcha_or_gate(page):
            return "Rate Limited"
        sign_in = page.locator("a[href*='account/login'], a:has-text('Sign in')")
        if sign_in.count() > 0 and sign_in.first.is_visible():
            return "Cookie Expired"
        return "Connected"

    def search_jobs(
        self, page: Page, query_url: str, limit: int = 15
    ) -> list[DiscoveredJob]:
        page.goto(query_url, wait_until="domcontentloaded")
        human_pause(1.5, 2.8)

        if has_captcha_or_gate(page):
            raise RuntimeError(
                "Indeed presented a CAPTCHA / human verification gate. "
                "Complete it manually in headed mode and re-run."
            )

        cards = page.locator("div.job_seen_beacon")
        count = min(cards.count(), limit)
        jobs: list[DiscoveredJob] = []

        for idx in range(count):
            card = cards.nth(idx)
            title_el = card.locator("h2.jobTitle a").first
            title = title_el.inner_text().strip() if title_el.count() else "Unknown Role"
            href = title_el.get_attribute("href") or ""
            url = f"https://in.indeed.com{href}" if href.startswith("/") else href

            company_el = card.locator("[data-testid='company-name']").first
            company = company_el.inner_text().strip() if company_el.count() else "Unknown"

            loc_el = card.locator("[data-testid='text-location']").first
            location = loc_el.inner_text().strip() if loc_el.count() else "Bengaluru"

            easy_el = card.locator("[data-testid='indeedApply']").first
            easy_apply = easy_el.count() > 0

            jobs.append(
                DiscoveredJob(
                    portal=self.portal_name,
                    title=title,
                    company=company,
                    location=location,
                    url=url,
                    easy_apply=easy_apply,
                    status="Queued" if easy_apply else "Needs Manual Review",
                )
            )

        return jobs
