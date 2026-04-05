# Python Web Scraper Template 🕷️

> Production-ready Python web scraper with error handling, rate limiting, data validation, and export to CSV/JSON/database. Clone and customize in 5 minutes.

## Features

- ✅ **Async scraping** with `aiohttp` + `asyncio` for 10x speed
- ✅ **Retry logic** with exponential backoff
- ✅ **Rate limiting** — configurable requests per second
- ✅ **Proxy rotation** — built-in support for proxy lists
- ✅ **Data validation** with Pydantic models
- ✅ **Multiple exports** — CSV, JSON, SQLite, PostgreSQL
- ✅ **Structured logging** — see exactly what's happening
- ✅ **Error monitoring** — track success rates and failures
- ✅ **Docker support** — run anywhere
- ✅ **Type hints** — fully typed with mypy

## Quick Start

```bash
# Clone
git clone https://github.com/spinov001-art/python-web-scraper-template.git
cd python-web-scraper-template

# Install
pip install -r requirements.txt

# Run
python scraper.py --url "https://example.com" --output results.csv
```

## Project Structure

```
python-web-scraper-template/
├── scraper.py           # Main scraper (customize this)
├── config.py            # Configuration (URLs, selectors, limits)
├── models.py            # Pydantic data models
├── exporters.py         # CSV, JSON, SQLite, PostgreSQL exporters
├── middleware.py        # Rate limiter, retry, proxy rotation
├── requirements.txt     # Dependencies
├── Dockerfile           # Container support
├── .env.example         # Environment variables template
└── tests/
    └── test_scraper.py  # Basic tests
```

## Usage Examples

### 1. Scrape a Product Listing

```python
from scraper import Scraper
from models import Product

class ProductScraper(Scraper):
    async def parse(self, html: str) -> list[Product]:
        soup = self.get_soup(html)
        products = []
        for item in soup.select('.product-card'):
            products.append(Product(
                name=item.select_one('.title').text.strip(),
                price=float(item.select_one('.price').text.replace('$', '')),
                url=item.select_one('a')['href'],
            ))
        return products

# Run
scraper = ProductScraper(
    urls=["https://example.com/products?page=1"],
    rate_limit=2,  # 2 requests/second
    output="products.csv"
)
scraper.run()
```

### 2. Scrape with Proxy Rotation

```python
scraper = Scraper(
    urls=urls,
    proxies=["http://proxy1:8080", "http://proxy2:8080"],
    rotate_proxies=True,
    retry_count=3,
)
```

### 3. Export to Database

```python
from exporters import PostgresExporter

exporter = PostgresExporter(
    connection_string="postgresql://user:pass@localhost/mydb",
    table_name="scraped_data"
)
scraper = Scraper(urls=urls, exporter=exporter)
```

## Configuration

Edit `config.py` or use environment variables:

```python
# config.py
SCRAPER_CONFIG = {
    "rate_limit": 2,          # Requests per second
    "timeout": 30,            # Request timeout (seconds)
    "retry_count": 3,         # Max retries per URL
    "retry_delay": 5,         # Base delay between retries
    "user_agent_rotate": True, # Rotate User-Agent headers
    "respect_robots_txt": True,# Follow robots.txt rules
    "max_concurrent": 10,     # Max concurrent requests
}
```

## Error Handling

The template includes built-in error tracking:

```python
# After scraping
print(scraper.stats)
# {
#   "total_urls": 100,
#   "successful": 95,
#   "failed": 5,
#   "success_rate": 0.95,
#   "avg_response_time": 0.8,
#   "errors": {"timeout": 3, "403": 2}
# }
```

## Docker

```bash
docker build -t my-scraper .
docker run -v $(pwd)/output:/app/output my-scraper --url "https://example.com"
```

## Customization Guide

1. **Define your data model** in `models.py` (what fields to extract)
2. **Write selectors** in `scraper.py` (CSS selectors or XPath)
3. **Configure limits** in `config.py` (rate, retries, proxies)
4. **Choose exporter** in `exporters.py` (CSV, JSON, DB)
5. **Run** and iterate

## Related Projects

- 🕷️ [Awesome Web Scraping 2026](https://github.com/spinov001-art/awesome-web-scraping-2026) — 250+ scraping tools
- 🌐 [Awesome Free APIs 2026](https://github.com/spinov001-art/awesome-free-apis-2026) — 150+ free APIs
- 🔧 [Awesome Data Engineering 2026](https://github.com/spinov001-art/awesome-data-engineering-2026) — 150+ data engineering tools
- 🤖 [Awesome MCP Tools 2026](https://github.com/spinov001-art/awesome-mcp-tools-2026) — 130+ MCP servers

## Author

**Aleksej Spinov** — I build data extraction tools for any website.

- 🔗 [GitHub](https://github.com/spinov001-art) (285+ repos)
- 📝 [Dev.to](https://dev.to/spinov001) (480+ articles)
- 💼 **Need a custom scraper?** → [spinov001-art.github.io](https://github.com/spinov001-art) | Spinov001@gmail.com


---

## Need Custom Data Solution?

I build custom scrapers, data pipelines, and automation tools — delivered in **48 hours for $250 flat rate.**

**Reply by Friday for a priority slot** — email [spinov001@gmail.com](mailto:spinov001@gmail.com) or browse [88+ ready-made scrapers](https://apify.com/knotless_cadence)

## License

MIT


---

## Need a Custom Tool Built?

I build **production-ready scrapers, APIs, and data tools** — 78+ deployed on Apify, 270+ open-source repos.

📧 **[spinov001@gmail.com](mailto:spinov001@gmail.com)** — **$250 flat rate, 48h delivery.** Describe your project, get a free estimate in 2 hours.

🔧 **[Browse 78+ ready-made tools on Apify →](https://apify.com/knotless_cadence)**

