from __future__ import annotations

import argparse
import json
from dataclasses import asdict

from browser import persistent_browser
from config import AppConfig, STATE_FILE
from portals.indeed import IndeedAdapter


DEFAULT_INDEED_URL = (
    "https://in.indeed.com/jobs?q=front+end+developer&l=Bengaluru%2C+Karnataka"
)


def main() -> None:
    parser = argparse.ArgumentParser(description="AutoApply Playwright Runner")
    parser.add_argument(
        "--portal",
        choices=["indeed"],
        default="indeed",
        help="Target job portal adapter",
    )
    parser.add_argument(
        "--mode",
        choices=["login", "dry-run", "check-health"],
        default="dry-run",
        help="Execution mode",
    )
    parser.add_argument(
        "--url",
        default=DEFAULT_INDEED_URL,
        help="Search URL to inspect",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=15,
        help="Maximum jobs to collect",
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        help="Run browser in headless mode",
    )
    args = parser.parse_args()

    cfg = AppConfig()
    adapter = IndeedAdapter()

    if args.mode == "login":
        with persistent_browser(headless=False) as ctx:
            page = ctx.new_page()
            page.goto(adapter.login_url(), wait_until="domcontentloaded")
            print(
                f"[{adapter.portal_name}] Log in manually in the browser window, "
                "then press Enter here to save session cookies..."
            )
            input()
        print("Session saved to .pw_profile/.")
        return

    with persistent_browser(headless=args.headless) as ctx:
        page = ctx.new_page()
        if args.mode == "check-health":
            status = adapter.check_session(page)
            print(json.dumps({"portal": adapter.portal_name, "status": status}, indent=2))
            return

        jobs = adapter.search_jobs(page, args.url, limit=min(args.limit, cfg.limits.daily_applications_max))
        payload = {
            "portal": adapter.portal_name,
            "mode": cfg.targeting.automation_mode,
            "count": len(jobs),
            "jobs": [asdict(j) for j in jobs],
        }
        STATE_FILE.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        print(f"Saved {len(jobs)} discovered jobs to {STATE_FILE}")


if __name__ == "__main__":
    main()
