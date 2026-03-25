"""Data models for scraped data. Customize for your use case."""

from pydantic import BaseModel, HttpUrl
from typing import Optional


class ScrapedItem(BaseModel):
    """Base model for any scraped item."""
    url: str
    title: str


class Product(BaseModel):
    """Example: product listing scraper."""
    name: str
    price: float
    currency: str = "USD"
    url: str
    image_url: Optional[str] = None
    description: Optional[str] = None
    rating: Optional[float] = None
    reviews_count: Optional[int] = None


class JobPosting(BaseModel):
    """Example: job board scraper."""
    title: str
    company: str
    location: str
    url: str
    salary: Optional[str] = None
    posted_date: Optional[str] = None
    description: Optional[str] = None


class Article(BaseModel):
    """Example: news/blog scraper."""
    title: str
    author: Optional[str] = None
    published_date: Optional[str] = None
    content: str
    url: str
    tags: list[str] = []
