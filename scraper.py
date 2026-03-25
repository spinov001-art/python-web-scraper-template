"""
Production-ready async web scraper template.
Customize the `parse()` method for your use case.
"""

import asyncio
import logging
import time
from dataclasses import dataclass, field
from typing import Any

import aiohttp
from bs4 import BeautifulSoup

from config import SCRAPER_CONFIG
from middleware import RateLimiter, RetryHandler, ProxyRotator, UserAgentRotator

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


@dataclass
class ScraperStats:
    total_urls: int = 0
    successful: int = 0
    failed: int = 0
    errors: dict = field(default_factory=dict)
    start_time: float = field(default_factory=time.time)

    @property
    def success_rate(self) -> float:
        return self.successful / max(self.total_urls, 1)

    @property
    def elapsed(self) -> float:
        return time.time() - self.start_time

    def record_error(self, error_type: str):
        self.errors[error_type] = self.errors.get(error_type, 0) + 1
        self.failed += 1

    def summary(self) -> dict:
        return {
            "total_urls": self.total_urls,
            "successful": self.successful,
            "failed": self.failed,
            "success_rate": round(self.success_rate, 2),
            "elapsed_seconds": round(self.elapsed, 1),
            "errors": self.errors,
        }


class Scraper:
    """Base scraper class. Subclass and override `parse()` for your use case."""

    def __init__(
        self,
        urls: list[str],
        output: str = "results.json",
        rate_limit: float | None = None,
        proxies: list[str] | None = None,
        rotate_proxies: bool = False,
        retry_count: int | None = None,
        exporter: Any = None,
    ):
        self.urls = urls
        self.output = output
        self.config = SCRAPER_CONFIG.copy()
        self.stats = ScraperStats(total_urls=len(urls))
        self.results: list[dict] = []
        self.exporter = exporter

        # Middleware
        self.rate_limiter = RateLimiter(rate_limit or self.config["rate_limit"])
        self.retry_handler = RetryHandler(retry_count or self.config["retry_count"])
        self.proxy_rotator = ProxyRotator(proxies or []) if rotate_proxies else None
        self.ua_rotator = UserAgentRotator()

    def get_soup(self, html: str) -> BeautifulSoup:
        return BeautifulSoup(html, "html.parser")

    async def fetch(self, session: aiohttp.ClientSession, url: str) -> str | None:
        """Fetch a URL with retry logic and rate limiting."""
        await self.rate_limiter.wait()

        headers = {"User-Agent": self.ua_rotator.get()}
        proxy = self.proxy_rotator.get() if self.proxy_rotator else None

        for attempt in range(self.retry_handler.max_retries):
            try:
                async with session.get(
                    url,
                    headers=headers,
                    proxy=proxy,
                    timeout=aiohttp.ClientTimeout(total=self.config["timeout"]),
                ) as response:
                    if response.status == 200:
                        self.stats.successful += 1
                        return await response.text()
                    elif response.status == 429:
                        wait = self.retry_handler.get_delay(attempt)
                        logger.warning(f"Rate limited on {url}, waiting {wait}s")
                        await asyncio.sleep(wait)
                    else:
                        self.stats.record_error(str(response.status))
                        logger.error(f"HTTP {response.status} for {url}")
                        return None
            except asyncio.TimeoutError:
                self.stats.record_error("timeout")
                logger.warning(f"Timeout on {url} (attempt {attempt + 1})")
                await asyncio.sleep(self.retry_handler.get_delay(attempt))
            except Exception as e:
                self.stats.record_error(type(e).__name__)
                logger.error(f"Error on {url}: {e}")
                return None

        return None

    async def parse(self, html: str, url: str) -> list[dict]:
        """
        Override this method to extract data from HTML.

        Example:
            soup = self.get_soup(html)
            return [{"title": soup.title.text, "url": url}]
        """
        soup = self.get_soup(html)
        title = soup.title.text.strip() if soup.title else "No title"
        return [{"url": url, "title": title}]

    async def scrape_url(self, session: aiohttp.ClientSession, url: str):
        """Scrape a single URL."""
        html = await self.fetch(session, url)
        if html:
            items = await self.parse(html, url)
            self.results.extend(items)
            logger.info(f"Scraped {url} -> {len(items)} items")

    async def run_async(self):
        """Run the scraper asynchronously."""
        connector = aiohttp.TCPConnector(limit=self.config["max_concurrent"])
        async with aiohttp.ClientSession(connector=connector) as session:
            semaphore = asyncio.Semaphore(self.config["max_concurrent"])

            async def bounded_scrape(url):
                async with semaphore:
                    await self.scrape_url(session, url)

            tasks = [bounded_scrape(url) for url in self.urls]
            await asyncio.gather(*tasks)

        # Export results
        self._export()
        logger.info(f"Done! {self.stats.summary()}")

    def _export(self):
        """Export results to file or database."""
        if self.exporter:
            self.exporter.export(self.results)
            return

        import json

        if self.output.endswith(".csv"):
            import csv
            if self.results:
                with open(self.output, "w", newline="") as f:
                    writer = csv.DictWriter(f, fieldnames=self.results[0].keys())
                    writer.writeheader()
                    writer.writerows(self.results)
        else:
            with open(self.output, "w") as f:
                json.dump(self.results, f, indent=2, ensure_ascii=False)

        logger.info(f"Exported {len(self.results)} items to {self.output}")

    def run(self):
        """Run the scraper (sync entry point)."""
        asyncio.run(self.run_async())


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Web Scraper Template")
    parser.add_argument("--url", required=True, help="URL to scrape")
    parser.add_argument("--output", default="results.json", help="Output file")
    parser.add_argument("--rate-limit", type=float, default=2, help="Requests/sec")
    args = parser.parse_args()

    scraper = Scraper(urls=[args.url], output=args.output, rate_limit=args.rate_limit)
    scraper.run()
