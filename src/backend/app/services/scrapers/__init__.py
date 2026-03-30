"""
Web scraping services for fetching real provider deals.
"""

from app.services.scrapers.base import BaseScraper, ScraperResult
from app.services.scrapers.energy_scraper import EnergyScraper
from app.services.scrapers.broadband_scraper import BroadbandScraper
from app.services.scrapers.cache import ScraperCache

__all__ = [
    "BaseScraper",
    "ScraperResult", 
    "EnergyScraper",
    "BroadbandScraper",
    "ScraperCache",
]
