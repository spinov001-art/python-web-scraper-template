"""Scraper configuration. Override via environment variables or direct edit."""

SCRAPER_CONFIG = {
    "rate_limit": 2,            # Requests per second
    "timeout": 30,              # Request timeout (seconds)
    "retry_count": 3,           # Max retries per URL
    "retry_delay": 5,           # Base delay between retries (seconds)
    "user_agent_rotate": True,  # Rotate User-Agent headers
    "respect_robots_txt": True, # Follow robots.txt rules
    "max_concurrent": 10,       # Max concurrent requests
}
