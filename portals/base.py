from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Literal

from playwright.sync_api import Page

PortalStatus = Literal["Connected", "Rate Limited", "Cookie Expired"]


@dataclass
class DiscoveredJob:
    portal: str
    title: str
    company: str
    location: str
    url: str
    easy_apply: bool
    match_score: int = 0
    missing_keywords: list[str] | None = None
    status: str = "Queued"


class BasePortalAdapter(ABC):
    portal_name: str

    @abstractmethod
    def login_url(self) -> str:
        """URL to open during interactive --login."""

    @abstractmethod
    def check_session(self, page: Page) -> PortalStatus:
        """Return live portal session health."""

    @abstractmethod
    def search_jobs(self, page: Page, query_url: str, limit: int = 15) -> list[DiscoveredJob]:
        """Collect candidate jobs from the search results page."""
