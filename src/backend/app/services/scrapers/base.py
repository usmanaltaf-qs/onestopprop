"""
Base scraper class with common functionality for all scrapers.
Implements caching, rate limiting, error handling, and retry logic.
"""
import asyncio
import hashlib
import json
import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from urllib.parse import urljoin

import httpx
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
from tenacity import retry, stop_after_attempt, wait_exponential

logger = logging.getLogger(__name__)


@dataclass
class ScraperResult:
    """Standardized result from a scraper."""
    provider_name: str
    logo_url: Optional[str]
    product_name: str
    monthly_cost_gbp: float
    annual_cost_gbp: float
    features: List[str]
    url: str
    best_deal: bool = False
    extra: Dict[str, Any] = field(default_factory=dict)
    scraped_at: datetime = field(default_factory=datetime.utcnow)
    source: str = "unknown"


class BaseScraper(ABC):
    """
    Base class for all web scrapers.
    
    Features:
    - Rate limiting to avoid being blocked
    - Automatic retries with exponential backoff
    - User agent rotation
    - Response caching
    - Error handling and logging
    """
    
    # Class-level rate limiter
    _last_request_time: Dict[str, datetime] = {}
    _min_request_interval = 2.0  # Minimum seconds between requests to same domain
    
    def __init__(
        self,
        cache_ttl: int = 3600,  # Cache results for 1 hour
        timeout: float = 30.0,
        max_retries: int = 3,
    ):
        self.cache_ttl = cache_ttl
        self.timeout = timeout
        self.max_retries = max_retries
        self._ua = UserAgent()
        self._cache: Dict[str, tuple] = {}  # In-memory cache (key -> (data, expiry))
        
    def _get_headers(self) -> Dict[str, str]:
        """Generate headers with rotating user agent."""
        return {
            "User-Agent": self._ua.random,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "en-GB,en;q=0.9",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
            "Cache-Control": "max-age=0",
        }
    
    def _get_cache_key(self, url: str, params: Optional[Dict] = None) -> str:
        """Generate cache key from URL and parameters."""
        key_data = f"{url}:{json.dumps(params or {}, sort_keys=True)}"
        return hashlib.md5(key_data.encode()).hexdigest()
    
    def _get_cached(self, cache_key: str) -> Optional[Any]:
        """Get cached data if not expired."""
        if cache_key in self._cache:
            data, expiry = self._cache[cache_key]
            if datetime.utcnow() < expiry:
                logger.debug(f"Cache hit for key: {cache_key[:8]}...")
                return data
            else:
                del self._cache[cache_key]
        return None
    
    def _set_cached(self, cache_key: str, data: Any) -> None:
        """Store data in cache with TTL."""
        expiry = datetime.utcnow() + timedelta(seconds=self.cache_ttl)
        self._cache[cache_key] = (data, expiry)
    
    async def _rate_limit(self, domain: str) -> None:
        """Enforce rate limiting per domain."""
        now = datetime.utcnow()
        last_request = self._last_request_time.get(domain)
        
        if last_request:
            elapsed = (now - last_request).total_seconds()
            if elapsed < self._min_request_interval:
                wait_time = self._min_request_interval - elapsed
                logger.debug(f"Rate limiting: waiting {wait_time:.2f}s for {domain}")
                await asyncio.sleep(wait_time)
        
        self._last_request_time[domain] = datetime.utcnow()
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
    )
    async def _fetch(
        self,
        url: str,
        params: Optional[Dict] = None,
        method: str = "GET",
        data: Optional[Dict] = None,
    ) -> str:
        """
        Fetch a URL with rate limiting and retries.
        Returns the response text.
        """
        from urllib.parse import urlparse
        domain = urlparse(url).netloc
        
        await self._rate_limit(domain)
        
        async with httpx.AsyncClient(
            timeout=self.timeout,
            follow_redirects=True,
        ) as client:
            try:
                if method.upper() == "GET":
                    response = await client.get(
                        url,
                        params=params,
                        headers=self._get_headers(),
                    )
                else:
                    response = await client.post(
                        url,
                        params=params,
                        data=data,
                        headers=self._get_headers(),
                    )
                
                response.raise_for_status()
                return response.text
                
            except httpx.HTTPStatusError as e:
                logger.error(f"HTTP error {e.response.status_code} for {url}")
                raise
            except httpx.TimeoutException:
                logger.error(f"Timeout fetching {url}")
                raise
            except Exception as e:
                logger.error(f"Error fetching {url}: {e}")
                raise
    
    async def _fetch_json(
        self,
        url: str,
        params: Optional[Dict] = None,
    ) -> Dict:
        """Fetch and parse JSON response."""
        from urllib.parse import urlparse
        domain = urlparse(url).netloc
        
        await self._rate_limit(domain)
        
        async with httpx.AsyncClient(
            timeout=self.timeout,
            follow_redirects=True,
        ) as client:
            headers = self._get_headers()
            headers["Accept"] = "application/json"
            
            response = await client.get(url, params=params, headers=headers)
            response.raise_for_status()
            return response.json()
    
    def _parse_html(self, html: str) -> BeautifulSoup:
        """Parse HTML content."""
        return BeautifulSoup(html, "lxml")
    
    def _clean_price(self, price_str: str) -> Optional[float]:
        """Extract numeric price from string like '£45.99/month'."""
        import re
        if not price_str:
            return None
        # Remove currency symbols and extract number
        match = re.search(r'[\d,]+\.?\d*', price_str.replace(',', ''))
        if match:
            try:
                return float(match.group())
            except ValueError:
                return None
        return None
    
    def _clean_speed(self, speed_str: str) -> Optional[int]:
        """Extract numeric speed from string like '100 Mbps'."""
        import re
        if not speed_str:
            return None
        match = re.search(r'(\d+)', speed_str)
        if match:
            return int(match.group(1))
        return None
    
    @abstractmethod
    async def scrape(self, postcode: str, **kwargs) -> List[ScraperResult]:
        """
        Scrape deals for the given postcode.
        Must be implemented by subclasses.
        """
        pass
    
    async def search(self, postcode: str, **kwargs) -> List[Dict[str, Any]]:
        """
        Search for deals with caching.
        Returns results as dictionaries.
        """
        cache_key = self._get_cache_key(f"{self.__class__.__name__}:{postcode}", kwargs)
        
        # Check cache first
        cached = self._get_cached(cache_key)
        if cached:
            return cached
        
        try:
            # Scrape fresh data
            results = await self.scrape(postcode, **kwargs)
            
            # Convert to dictionaries
            data = [
                {
                    "provider_name": r.provider_name,
                    "logo_url": r.logo_url,
                    "product_name": r.product_name,
                    "monthly_cost_gbp": r.monthly_cost_gbp,
                    "annual_cost_gbp": r.annual_cost_gbp,
                    "features": r.features,
                    "url": r.url,
                    "best_deal": r.best_deal,
                    "extra": r.extra,
                }
                for r in results
            ]
            
            # Cache and return
            self._set_cached(cache_key, data)
            return data
            
        except Exception as e:
            logger.error(f"Scraper error: {e}")
            return []
