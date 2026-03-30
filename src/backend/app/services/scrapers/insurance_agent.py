"""
Real Home Insurance Scraper - Visits comparison websites to get live insurance quotes.
Targets: GoCompare, Confused.com, MoneySuperMarket
"""
import asyncio
import logging
import re
from datetime import datetime
from typing import List, Dict, Any
from urllib.parse import urljoin

from playwright.async_api import Page, TimeoutError as PlaywrightTimeout
from bs4 import BeautifulSoup

from app.services.scrapers.web_agent import WebScrapingAgent, ScrapedDeal

logger = logging.getLogger(__name__)


class GoCompareInsuranceAgent(WebScrapingAgent):
    """
    Scrapes home insurance information from GoCompare.com
    Note: Full quotes require personal details, so we scrape guide/comparison data.
    """
    
    BASE_URL = "https://www.gocompare.com"
    INSURANCE_URL = "https://www.gocompare.com/home-insurance/"
    
    def __init__(self, cache_ttl: int = 3600):
        super().__init__(cache_ttl)
    
    async def scrape(self, postcode: str) -> List[ScrapedDeal]:
        """Scrape home insurance info from GoCompare."""
        deals = []
        context = None
        
        try:
            context = await self._create_context()
            page = await context.new_page()
            
            logger.info(f"Scraping GoCompare insurance for {postcode}")
            
            # Go to home insurance page
            await page.goto(self.INSURANCE_URL, wait_until="domcontentloaded", timeout=30000)
            await self._random_delay(1000, 2000)
            
            # Accept cookies
            try:
                cookie_btn = await page.query_selector('[id*="accept"], button:has-text("Accept")')
                if cookie_btn:
                    await cookie_btn.click()
                    await self._random_delay(500, 800)
            except Exception:
                pass
            
            # Scrape provider info and average prices
            deals = await self._scrape_providers(page)
            
            # Also try the cheapest/best page
            if not deals or len(deals) < 5:
                more_deals = await self._scrape_guides(page)
                deals.extend(more_deals)
            
        except Exception as e:
            logger.error(f"GoCompare insurance scraping failed: {e}")
        finally:
            if context:
                await context.close()
        
        return deals
    
    async def _scrape_providers(self, page: Page) -> List[ScrapedDeal]:
        """Scrape provider comparison data."""
        deals = []
        html = await page.content()
        soup = BeautifulSoup(html, 'lxml')
        
        # Look for provider mentions and price references
        # GoCompare shows average prices and provider ratings
        
        # Find any tables with provider data
        for table in soup.select('table'):
            rows = table.select('tr')
            for row in rows:
                cells = row.select('td, th')
                if len(cells) >= 2:
                    provider = cells[0].get_text(strip=True)
                    # Look for price in other cells
                    price_text = ""
                    for cell in cells[1:]:
                        text = cell.get_text(strip=True)
                        if '£' in text:
                            price_text = text
                            break
                    
                    if provider and price_text and len(provider) < 50:
                        monthly, annual = self._parse_price(price_text)
                        if monthly > 0:
                            deals.append(ScrapedDeal(
                                provider_name=provider,
                                product_name="Home Insurance",
                                monthly_cost_gbp=monthly,
                                annual_cost_gbp=annual,
                                features=["Buildings & Contents available"],
                                url=self.INSURANCE_URL,
                                source_site="GoCompare",
                            ))
        
        # Also check for cards/list items
        for elem in soup.select('[class*="provider"], [class*="insurer"], [class*="brand"]'):
            try:
                name = elem.get_text(strip=True)
                if name and len(name) < 40:
                    # Try to find nearby price
                    parent = elem.find_parent(['div', 'section', 'article'])
                    if parent:
                        price_elem = parent.select_one('[class*="price"]')
                        if price_elem and '£' in price_elem.get_text():
                            monthly, annual = self._parse_price(price_elem.get_text())
                            if monthly > 0:
                                deals.append(ScrapedDeal(
                                    provider_name=name,
                                    product_name="Home Insurance",
                                    monthly_cost_gbp=monthly,
                                    annual_cost_gbp=annual,
                                    features=[],
                                    url=self.INSURANCE_URL,
                                    source_site="GoCompare",
                                ))
            except Exception:
                continue
        
        return deals
    
    async def _scrape_guides(self, page: Page) -> List[ScrapedDeal]:
        """Scrape from guide pages with average prices."""
        deals = []
        
        try:
            await page.goto(
                f"{self.BASE_URL}/home-insurance/guide/cheapest-home-insurance/",
                wait_until="domcontentloaded",
                timeout=20000
            )
            await self._random_delay(1000, 1500)
            
            html = await page.content()
            soup = BeautifulSoup(html, 'lxml')
            
            # Find any price mentions with provider names
            for table in soup.select('table'):
                for row in table.select('tr')[1:]:
                    cells = row.select('td')
                    if len(cells) >= 2:
                        provider = cells[0].get_text(strip=True)
                        for cell in cells:
                            text = cell.get_text(strip=True)
                            if '£' in text:
                                monthly, annual = self._parse_price(text)
                                if monthly > 0 and monthly < 100:
                                    deals.append(ScrapedDeal(
                                        provider_name=provider,
                                        product_name="Home Insurance",
                                        monthly_cost_gbp=monthly,
                                        annual_cost_gbp=annual,
                                        features=["Average price"],
                                        url=self.INSURANCE_URL,
                                        source_site="GoCompare",
                                    ))
                                break
        except Exception as e:
            logger.debug(f"GoCompare guide scraping failed: {e}")
        
        return deals
    
    def _parse_price(self, text: str) -> tuple[float, float]:
        """Parse price from text."""
        numbers = re.findall(r'[\d,]+\.?\d*', text.replace(',', ''))
        if not numbers:
            return 0.0, 0.0
        
        amount = float(numbers[0])
        text_lower = text.lower()
        
        if 'month' in text_lower:
            return amount, amount * 12
        elif 'year' in text_lower or 'annual' in text_lower or amount > 100:
            return amount / 12, amount
        elif amount < 80:
            return amount, amount * 12
        else:
            return amount / 12, amount


class ConfusedInsuranceAgent(WebScrapingAgent):
    """
    Scrapes home insurance data from Confused.com
    """
    
    BASE_URL = "https://www.confused.com"
    INSURANCE_URL = "https://www.confused.com/home-insurance"
    
    def __init__(self, cache_ttl: int = 3600):
        super().__init__(cache_ttl)
    
    async def scrape(self, postcode: str) -> List[ScrapedDeal]:
        """Scrape insurance info from Confused.com."""
        deals = []
        context = None
        
        try:
            context = await self._create_context()
            page = await context.new_page()
            
            logger.info(f"Scraping Confused.com insurance")
            await page.goto(self.INSURANCE_URL, wait_until="domcontentloaded", timeout=30000)
            await self._random_delay(1000, 2000)
            
            # Accept cookies
            try:
                cookie_btn = await page.query_selector('#onetrust-accept-btn-handler, button:has-text("Accept")')
                if cookie_btn:
                    await cookie_btn.click()
                    await self._random_delay(500, 800)
            except Exception:
                pass
            
            deals = await self._scrape_page(page)
            
            # Try guides page
            if not deals:
                await page.goto(
                    f"{self.BASE_URL}/home-insurance/guides/cheapest/",
                    wait_until="domcontentloaded",
                    timeout=20000
                )
                deals = await self._scrape_page(page)
                
        except Exception as e:
            logger.error(f"Confused.com scraping failed: {e}")
        finally:
            if context:
                await context.close()
        
        return deals
    
    async def _scrape_page(self, page: Page) -> List[ScrapedDeal]:
        """Parse insurance info from page."""
        deals = []
        html = await page.content()
        soup = BeautifulSoup(html, 'lxml')
        
        # Find provider/price data
        for table in soup.select('table'):
            for row in table.select('tr')[1:]:
                cells = row.select('td')
                if len(cells) >= 2:
                    provider = cells[0].get_text(strip=True)
                    price_text = ""
                    for cell in cells:
                        text = cell.get_text(strip=True)
                        if '£' in text:
                            price_text = text
                            break
                    
                    if provider and price_text:
                        monthly, annual = self._parse_price(price_text)
                        if 5 < monthly < 100:
                            deals.append(ScrapedDeal(
                                provider_name=provider,
                                product_name="Home Insurance",
                                monthly_cost_gbp=monthly,
                                annual_cost_gbp=annual,
                                features=[],
                                url=self.INSURANCE_URL,
                                source_site="Confused.com",
                            ))
        
        # Look for card-style listings
        for card in soup.select('[class*="provider"], [class*="insurer"], [class*="card"]'):
            try:
                name_elem = card.select_one('[class*="name"], h3, h4, strong')
                price_elem = card.select_one('[class*="price"]')
                
                if name_elem and price_elem:
                    name = name_elem.get_text(strip=True)
                    price_text = price_elem.get_text(strip=True)
                    
                    if '£' in price_text and len(name) < 40:
                        monthly, annual = self._parse_price(price_text)
                        if 5 < monthly < 100:
                            deals.append(ScrapedDeal(
                                provider_name=name,
                                product_name="Home Insurance",
                                monthly_cost_gbp=monthly,
                                annual_cost_gbp=annual,
                                features=[],
                                url=self.INSURANCE_URL,
                                source_site="Confused.com",
                            ))
            except Exception:
                continue
        
        return deals
    
    def _parse_price(self, text: str) -> tuple[float, float]:
        """Parse price from text."""
        numbers = re.findall(r'[\d,]+\.?\d*', text.replace(',', ''))
        if not numbers:
            return 0.0, 0.0
        
        amount = float(numbers[0])
        if 'month' in text.lower() or amount < 80:
            return amount, amount * 12
        else:
            return amount / 12, amount


class MoneySuperMarketInsuranceAgent(WebScrapingAgent):
    """
    Scrapes from MoneySuperMarket home insurance section.
    """
    
    BASE_URL = "https://www.moneysupermarket.com"
    INSURANCE_URL = "https://www.moneysupermarket.com/home-insurance/"
    
    def __init__(self, cache_ttl: int = 3600):
        super().__init__(cache_ttl)
    
    async def scrape(self, postcode: str) -> List[ScrapedDeal]:
        """Scrape insurance info from MoneySuperMarket."""
        deals = []
        context = None
        
        try:
            context = await self._create_context()
            page = await context.new_page()
            
            logger.info("Scraping MoneySuperMarket insurance")
            await page.goto(self.INSURANCE_URL, wait_until="domcontentloaded", timeout=30000)
            await self._random_delay(1000, 2000)
            
            # Handle cookies
            try:
                cookie_btn = await page.query_selector('[id*="accept"], button:has-text("Accept")')
                if cookie_btn:
                    await cookie_btn.click()
                    await self._random_delay(500, 800)
            except Exception:
                pass
            
            deals = await self._scrape_page(page)
            
            # Try cheapest providers page
            if not deals or len(deals) < 3:
                await page.goto(
                    f"{self.BASE_URL}/home-insurance/cheapest-home-insurance/",
                    wait_until="domcontentloaded",
                    timeout=20000
                )
                more_deals = await self._scrape_page(page)
                deals.extend(more_deals)
                
        except Exception as e:
            logger.error(f"MoneySuperMarket insurance failed: {e}")
        finally:
            if context:
                await context.close()
        
        return deals
    
    async def _scrape_page(self, page: Page) -> List[ScrapedDeal]:
        """Parse page for insurance data."""
        deals = []
        html = await page.content()
        soup = BeautifulSoup(html, 'lxml')
        
        # Find tables with provider/price data
        for table in soup.select('table'):
            for row in table.select('tr')[1:]:
                cells = row.select('td')
                if len(cells) >= 2:
                    provider = cells[0].get_text(strip=True)
                    for cell in cells:
                        text = cell.get_text(strip=True)
                        if '£' in text:
                            monthly, annual = self._parse_price(text)
                            if 5 < monthly < 100:
                                deals.append(ScrapedDeal(
                                    provider_name=provider,
                                    product_name="Home Insurance",
                                    monthly_cost_gbp=monthly,
                                    annual_cost_gbp=annual,
                                    features=[],
                                    url=self.INSURANCE_URL,
                                    source_site="MoneySuperMarket",
                                ))
                            break
        
        return deals
    
    def _parse_price(self, text: str) -> tuple[float, float]:
        """Parse price text."""
        numbers = re.findall(r'[\d,]+\.?\d*', text.replace(',', ''))
        if not numbers:
            return 0.0, 0.0
        
        amount = float(numbers[0])
        if 'month' in text.lower() or amount < 80:
            return amount, amount * 12
        else:
            return amount / 12, amount


async def search_insurance_providers(postcode: str) -> List[Dict[str, Any]]:
    """
    Search all insurance comparison sites.
    """
    from app.services.scrapers.web_agent import MultiSourceAgent
    
    agents = [
        GoCompareInsuranceAgent(),
        ConfusedInsuranceAgent(),
        MoneySuperMarketInsuranceAgent(),
    ]
    
    multi_agent = MultiSourceAgent(agents)
    results = await multi_agent.search(postcode)
    
    return results
