"""
Web Scraping Agent using Playwright for real data extraction.
This agent visits actual comparison websites to get live prices.
"""
import asyncio
import logging
import random
import json
import hashlib
from abc import ABC, abstractmethod
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass, field

from playwright.async_api import async_playwright, Browser, Page, BrowserContext
from fake_useragent import UserAgent
from bs4 import BeautifulSoup

from app.services.scrapers.cache import scraper_cache

logger = logging.getLogger(__name__)


@dataclass
class ScrapedDeal:
    """Represents a scraped deal from a comparison website."""
    provider_name: str
    product_name: str
    monthly_cost_gbp: float
    annual_cost_gbp: float
    features: List[str] = field(default_factory=list)
    url: str = ""
    logo_url: str = ""
    extra: Dict[str, Any] = field(default_factory=dict)
    scraped_at: datetime = field(default_factory=datetime.utcnow)
    source_site: str = ""
    best_deal: bool = False


class WebScrapingAgent(ABC):
    """
    Base class for web scraping agents that visit real websites.
    Uses Playwright for JavaScript-rendered pages with anti-detection.
    """
    
    # Clearbit logo URL pattern
    LOGO_BASE = "https://logo.clearbit.com/{domain}"
    
    # Known provider domains for logos
    PROVIDER_DOMAINS = {
        # Energy
        "british gas": "britishgas.co.uk",
        "octopus energy": "octopus.energy",
        "ovo energy": "ovoenergy.com",
        "edf energy": "edfenergy.com",
        "e.on": "eonenergy.com",
        "e.on next": "eonnext.com",
        "scottish power": "scottishpower.co.uk",
        "shell energy": "shellenergy.co.uk",
        "bulb": "bulb.co.uk",
        "utilita": "utilita.co.uk",
        "outfox the market": "outfoxthemarket.co.uk",
        "so energy": "so.energy",
        # Broadband
        "bt": "bt.com",
        "virgin media": "virginmedia.com",
        "sky": "sky.com",
        "talktalk": "talktalk.co.uk",
        "plusnet": "plusnet.com",
        "vodafone": "vodafone.co.uk",
        "ee": "ee.co.uk",
        "now broadband": "nowtv.com",
        "hyperoptic": "hyperoptic.com",
        "community fibre": "communityfibre.co.uk",
        "zen internet": "zen.co.uk",
        "shell broadband": "shell.co.uk",
        # Insurance
        "aviva": "aviva.co.uk",
        "direct line": "directline.com",
        "churchill": "churchill.com",
        "admiral": "admiral.com",
        "lv=": "lv.com",
        "more than": "morethan.com",
        "axa": "axa.co.uk",
        "legal & general": "legalandgeneral.com",
        "zurich": "zurich.co.uk",
        # Mortgage
        "nationwide": "nationwide.co.uk",
        "barclays": "barclays.co.uk",
        "hsbc": "hsbc.co.uk",
        "santander": "santander.co.uk",
        "natwest": "natwest.com",
        "halifax": "halifax.co.uk",
        "lloyds": "lloydsbank.com",
        "tsb": "tsb.co.uk",
    }
    
    def __init__(self, cache_ttl: int = 3600):
        """
        Initialize the web scraping agent.
        
        Args:
            cache_ttl: Cache time-to-live in seconds (default 1 hour)
        """
        self.cache_ttl = cache_ttl
        self.ua = UserAgent()
        self._browser: Optional[Browser] = None
        self._playwright = None
        
    def get_logo_url(self, provider_name: str) -> str:
        """Get logo URL for a provider using Clearbit."""
        name_lower = provider_name.lower().strip()
        domain = self.PROVIDER_DOMAINS.get(name_lower)
        if domain:
            return self.LOGO_BASE.format(domain=domain)
        # Try to construct from provider name
        clean_name = name_lower.replace(" ", "").replace("'", "")
        return self.LOGO_BASE.format(domain=f"{clean_name}.co.uk")
    
    def _get_cache_key(self, postcode: str, category: str) -> str:
        """Generate a cache key for the search."""
        key_data = f"{category}:{postcode.upper().replace(' ', '')}"
        return f"scrape:{hashlib.md5(key_data.encode()).hexdigest()}"
    
    async def _get_browser(self) -> Browser:
        """Get or create a Playwright browser instance."""
        if not self._browser:
            self._playwright = await async_playwright().start()
            self._browser = await self._playwright.chromium.launch(
                headless=True,
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--disable-dev-shm-usage',
                    '--no-sandbox',
                    '--disable-setuid-sandbox',
                    '--disable-accelerated-2d-canvas',
                    '--disable-gpu',
                ]
            )
        return self._browser
    
    async def _create_context(self) -> BrowserContext:
        """Create a new browser context with anti-detection measures."""
        browser = await self._get_browser()
        
        # Random viewport size
        viewports = [
            {"width": 1920, "height": 1080},
            {"width": 1366, "height": 768},
            {"width": 1536, "height": 864},
            {"width": 1440, "height": 900},
        ]
        viewport = random.choice(viewports)
        
        context = await browser.new_context(
            viewport=viewport,
            user_agent=self.ua.random,
            locale='en-GB',
            timezone_id='Europe/London',
            geolocation={'latitude': 51.5074, 'longitude': -0.1278},
            permissions=['geolocation'],
        )
        
        # Add anti-detection scripts
        await context.add_init_script("""
            // Override navigator.webdriver
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
            
            // Override navigator.plugins
            Object.defineProperty(navigator, 'plugins', {
                get: () => [1, 2, 3, 4, 5]
            });
            
            // Override navigator.languages
            Object.defineProperty(navigator, 'languages', {
                get: () => ['en-GB', 'en-US', 'en']
            });
            
            // Override chrome runtime
            window.chrome = {
                runtime: {}
            };
        """)
        
        return context
    
    async def _random_delay(self, min_ms: int = 500, max_ms: int = 2000):
        """Add a random delay to mimic human behavior."""
        delay = random.randint(min_ms, max_ms) / 1000
        await asyncio.sleep(delay)
    
    async def _safe_get_text(self, page: Page, selector: str, default: str = "") -> str:
        """Safely get text from an element."""
        try:
            element = await page.query_selector(selector)
            if element:
                return (await element.inner_text()).strip()
        except Exception:
            pass
        return default
    
    async def _safe_get_attribute(self, page: Page, selector: str, attr: str, default: str = "") -> str:
        """Safely get an attribute from an element."""
        try:
            element = await page.query_selector(selector)
            if element:
                value = await element.get_attribute(attr)
                return value.strip() if value else default
        except Exception:
            pass
        return default
    
    async def close(self):
        """Close the browser and cleanup resources."""
        if self._browser:
            await self._browser.close()
            self._browser = None
        if self._playwright:
            await self._playwright.stop()
            self._playwright = None
    
    @abstractmethod
    async def scrape(self, postcode: str) -> List[ScrapedDeal]:
        """
        Scrape deals from the target website(s).
        Must be implemented by subclasses.
        """
        pass
    
    async def search(self, postcode: str) -> List[Dict[str, Any]]:
        """
        Search for deals, using cache if available.
        Returns deals sorted by price with best deal marked.
        """
        namespace = self.__class__.__name__
        cache_key = self._get_cache_key(postcode, namespace)
        
        # Check cache
        try:
            cached = await scraper_cache.get(namespace, cache_key)
            if cached:
                logger.info(f"Cache hit for {cache_key}")
                return cached
        except Exception as e:
            logger.debug(f"Cache check failed: {e}")
        
        # Scrape fresh data
        try:
            deals = await self.scrape(postcode)
            
            # Convert to dict format
            results = []
            for deal in deals:
                results.append({
                    "provider_name": deal.provider_name,
                    "logo_url": deal.logo_url or self.get_logo_url(deal.provider_name),
                    "product_name": deal.product_name,
                    "monthly_cost_gbp": deal.monthly_cost_gbp,
                    "annual_cost_gbp": deal.annual_cost_gbp,
                    "features": deal.features,
                    "url": deal.url,
                    "best_deal": deal.best_deal,
                    "extra": deal.extra,
                    "source": deal.source_site,
                    "scraped_at": deal.scraped_at.isoformat(),
                })
            
            # Sort by price and mark best deal
            if results:
                results.sort(key=lambda x: x["monthly_cost_gbp"])
                results[0]["best_deal"] = True
            
            # Cache results
            try:
                await scraper_cache.set(namespace, cache_key, results, ttl=self.cache_ttl)
            except Exception as e:
                logger.debug(f"Cache set failed: {e}")
            
            return results
            
        except Exception as e:
            logger.error(f"Scraping failed: {e}")
            return []
        finally:
            await self.close()


class MultiSourceAgent(WebScrapingAgent):
    """
    Agent that scrapes multiple comparison sites and aggregates results.
    Deduplicates and finds the best deals across all sources.
    """
    
    def __init__(self, scrapers: List[WebScrapingAgent], cache_ttl: int = 3600):
        super().__init__(cache_ttl)
        self.scrapers = scrapers
    
    async def scrape(self, postcode: str) -> List[ScrapedDeal]:
        """Scrape from all sources concurrently."""
        tasks = [scraper.scrape(postcode) for scraper in self.scrapers]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Aggregate and deduplicate
        all_deals: List[ScrapedDeal] = []
        seen = set()
        
        for result in results:
            if isinstance(result, Exception):
                logger.warning(f"Scraper failed: {result}")
                continue
            for deal in result:
                # Dedupe by provider + product
                key = f"{deal.provider_name}:{deal.product_name}".lower()
                if key not in seen:
                    seen.add(key)
                    all_deals.append(deal)
        
        return all_deals
    
    async def close(self):
        """Close all scrapers."""
        for scraper in self.scrapers:
            await scraper.close()
        await super().close()
