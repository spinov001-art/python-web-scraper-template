"""Middleware: rate limiting, retry logic, proxy rotation, user-agent rotation."""

import asyncio
import random
import time


class RateLimiter:
    """Token bucket rate limiter."""

    def __init__(self, rate: float):
        self.rate = rate  # requests per second
        self.interval = 1.0 / rate if rate > 0 else 0
        self.last_request = 0.0

    async def wait(self):
        now = time.monotonic()
        elapsed = now - self.last_request
        if elapsed < self.interval:
            await asyncio.sleep(self.interval - elapsed)
        self.last_request = time.monotonic()


class RetryHandler:
    """Exponential backoff retry handler."""

    def __init__(self, max_retries: int = 3, base_delay: float = 5.0):
        self.max_retries = max_retries
        self.base_delay = base_delay

    def get_delay(self, attempt: int) -> float:
        delay = self.base_delay * (2 ** attempt)
        jitter = random.uniform(0, delay * 0.1)
        return delay + jitter


class ProxyRotator:
    """Round-robin proxy rotation."""

    def __init__(self, proxies: list[str]):
        self.proxies = proxies
        self.index = 0

    def get(self) -> str | None:
        if not self.proxies:
            return None
        proxy = self.proxies[self.index % len(self.proxies)]
        self.index += 1
        return proxy


class UserAgentRotator:
    """Rotate through common User-Agent strings."""

    USER_AGENTS = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:133.0) Gecko/20100101 Firefox/133.0",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:133.0) Gecko/20100101 Firefox/133.0",
    ]

    def __init__(self):
        self.index = 0

    def get(self) -> str:
        ua = self.USER_AGENTS[self.index % len(self.USER_AGENTS)]
        self.index += 1
        return ua
