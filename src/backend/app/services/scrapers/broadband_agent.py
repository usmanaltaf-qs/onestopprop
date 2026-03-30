"""
Real Broadband Scraper - Visits comparison websites to get live broadband deals.
Targets: Uswitch, MoneySuperMarket, BroadbandChoices, Cable.co.uk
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


class UswitchBroadbandAgent(WebScrapingAgent):
    """
    Scrapes real broadband deals from Uswitch.com
    """
    
    BASE_URL = "https://www.uswitch.com"
    BROADBAND_URL = "https://www.uswitch.com/broadband/"
    
    def __init__(self, cache_ttl: int = 1800):
        super().__init__(cache_ttl)
    
    async def scrape(self, postcode: str) -> List[ScrapedDeal]:
        """Scrape broadband deals from Uswitch."""
        deals = []
        context = None
        
        try:
            context = await self._create_context()
            page = await context.new_page()
            
            logger.info(f"Scraping Uswitch broadband for {postcode}")
            await page.goto(self.BROADBAND_URL, wait_until="domcontentloaded", timeout=30000)
            await self._random_delay(1000, 2000)
            
            # Accept cookies
            try:
                cookie_btn = await page.query_selector('[data-testid="accept-all-cookies"], button:has-text("Accept all")')
                if cookie_btn:
                    await cookie_btn.click()
                    await self._random_delay(500, 1000)
            except Exception:
                pass
            
            # Enter postcode
            postcode_input = await page.query_selector('input[name="postcode"], input[placeholder*="postcode" i]')
            if postcode_input:
                await postcode_input.fill(postcode)
                await self._random_delay(300, 600)
                
                # Click compare button
                compare_btn = await page.query_selector('button[type="submit"], button:has-text("Compare")')
                if compare_btn:
                    await compare_btn.click()
                    
                    try:
                        await page.wait_for_selector('[class*="result"], [class*="deal"], [class*="package"]', timeout=20000)
                        await self._random_delay(1500, 2500)
                        deals = await self._parse_results(page)
                    except PlaywrightTimeout:
                        logger.warning("Uswitch broadband results timeout")
            
            # Fallback to deals page
            if not deals:
                deals = await self._scrape_deals_page(page)
                
        except Exception as e:
            logger.error(f"Uswitch broadband scraping failed: {e}")
        finally:
            if context:
                await context.close()
        
        return deals
    
    async def _parse_results(self, page: Page) -> List[ScrapedDeal]:
        """Parse broadband results."""
        deals = []
        html = await page.content()
        soup = BeautifulSoup(html, 'lxml')
        
        # Find deal cards
        cards = soup.select('[class*="deal"], [class*="result-card"], [class*="package"], [data-testid*="deal"]')
        
        for card in cards[:25]:
            try:
                # Provider name
                provider_elem = card.select_one('[class*="provider"], [class*="brand"], [class*="logo"] img')
                if provider_elem:
                    if provider_elem.name == 'img':
                        provider_name = provider_elem.get('alt', '') or provider_elem.get('title', '')
                    else:
                        provider_name = provider_elem.get_text(strip=True)
                else:
                    continue
                
                # Package/product name
                product_elem = card.select_one('[class*="package-name"], [class*="product"], [class*="tariff"], h3, h4')
                product_name = product_elem.get_text(strip=True) if product_elem else "Broadband Package"
                
                # Price
                price_elem = card.select_one('[class*="price"], [class*="cost"], [class*="monthly"]')
                if not price_elem:
                    continue
                price_text = price_elem.get_text(strip=True)
                
                monthly, annual = self._parse_price(price_text)
                if monthly <= 0:
                    continue
                
                # Speed
                speed = ""
                speed_elem = card.select_one('[class*="speed"], [class*="mbps"]')
                if speed_elem:
                    speed = speed_elem.get_text(strip=True)
                
                # Features
                features = []
                for feat in card.select('[class*="feature"], li'):
                    feat_text = feat.get_text(strip=True)
                    if feat_text and len(feat_text) < 80 and '£' not in feat_text:
                        features.append(feat_text)
                
                if speed and speed not in features:
                    features.insert(0, speed)
                
                # URL
                link = card.select_one('a[href]')
                url = urljoin(self.BASE_URL, link.get('href', '')) if link else self.BROADBAND_URL
                
                deal = ScrapedDeal(
                    provider_name=provider_name,
                    product_name=product_name,
                    monthly_cost_gbp=monthly,
                    annual_cost_gbp=annual,
                    features=features[:6],
                    url=url,
                    source_site="Uswitch",
                    extra={"speed": speed} if speed else {},
                )
                deals.append(deal)
                
            except Exception as e:
                logger.debug(f"Failed to parse broadband card: {e}")
                continue
        
        return deals
    
    async def _scrape_deals_page(self, page: Page) -> List[ScrapedDeal]:
        """Fallback: scrape the deals/cheapest page."""
        deals = []
        
        try:
            await page.goto(
                f"{self.BASE_URL}/broadband/guides/cheapest-broadband/",
                wait_until="domcontentloaded",
                timeout=20000
            )
            await self._random_delay(1000, 2000)
            
            html = await page.content()
            soup = BeautifulSoup(html, 'lxml')
            
            # Find tables or lists with deals
            for table in soup.select('table'):
                rows = table.select('tr')
                for row in rows[1:]:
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
                            if monthly > 0:
                                deals.append(ScrapedDeal(
                                    provider_name=provider,
                                    product_name="Broadband Deal",
                                    monthly_cost_gbp=monthly,
                                    annual_cost_gbp=annual,
                                    features=["From Uswitch comparison"],
                                    url=self.BROADBAND_URL,
                                    source_site="Uswitch",
                                ))
        except Exception as e:
            logger.debug(f"Uswitch deals page failed: {e}")
        
        return deals
    
    def _parse_price(self, text: str) -> tuple[float, float]:
        """Parse price from text."""
        numbers = re.findall(r'[\d,]+\.?\d*', text.replace(',', ''))
        if not numbers:
            return 0.0, 0.0
        
        amount = float(numbers[0])
        text_lower = text.lower()
        
        if 'month' in text_lower or '/mo' in text_lower or amount < 100:
            return amount, amount * 12
        else:
            return amount / 12, amount


class CableCokUkAgent(WebScrapingAgent):
    """
    Scrapes real broadband deals from Cable.co.uk
    Independent UK broadband comparison site.
    """
    
    BASE_URL = "https://www.cable.co.uk"
    DEALS_URL = "https://www.cable.co.uk/broadband/deals/"
    
    def __init__(self, cache_ttl: int = 1800):
        super().__init__(cache_ttl)
    
    async def scrape(self, postcode: str) -> List[ScrapedDeal]:
        """Scrape broadband deals from Cable.co.uk."""
        deals = []
        context = None
        
        try:
            context = await self._create_context()
            page = await context.new_page()
            
            logger.info(f"Scraping Cable.co.uk for {postcode}")
            
            # Go to deals page with postcode
            await page.goto(
                f"{self.DEALS_URL}?postcode={postcode.replace(' ', '')}",
                wait_until="domcontentloaded",
                timeout=30000
            )
            await self._random_delay(1500, 2500)
            
            # Handle cookies
            try:
                cookie_btn = await page.query_selector('[class*="accept"], button:has-text("Accept")')
                if cookie_btn:
                    await cookie_btn.click()
                    await self._random_delay(500, 1000)
            except Exception:
                pass
            
            deals = await self._parse_results(page)
            
            # If no results, try without postcode
            if not deals:
                await page.goto(self.DEALS_URL, wait_until="domcontentloaded", timeout=20000)
                await self._random_delay(1000, 1500)
                deals = await self._parse_results(page)
                
        except Exception as e:
            logger.error(f"Cable.co.uk scraping failed: {e}")
        finally:
            if context:
                await context.close()
        
        return deals
    
    async def _parse_results(self, page: Page) -> List[ScrapedDeal]:
        """Parse broadband results from Cable.co.uk."""
        deals = []
        html = await page.content()
        soup = BeautifulSoup(html, 'lxml')
        
        # Find deal cards
        cards = soup.select('[class*="deal"], [class*="result"], [class*="package"], article')
        
        for card in cards[:20]:
            try:
                # Provider
                provider_elem = card.select_one('[class*="provider"], [class*="brand"], img[alt]')
                if provider_elem:
                    if provider_elem.name == 'img':
                        provider_name = provider_elem.get('alt', '')
                    else:
                        provider_name = provider_elem.get_text(strip=True)
                else:
                    continue
                
                if not provider_name or len(provider_name) > 50:
                    continue
                
                # Product name
                product_elem = card.select_one('[class*="title"], [class*="name"], h3, h4')
                product_name = product_elem.get_text(strip=True) if product_elem else "Broadband"
                
                # Price
                price_text = ""
                for elem in card.select('[class*="price"], [class*="cost"], strong'):
                    text = elem.get_text(strip=True)
                    if '£' in text:
                        price_text = text
                        break
                
                if not price_text:
                    continue
                
                monthly, annual = self._parse_price(price_text)
                if monthly <= 0 or monthly > 200:
                    continue
                
                # Speed
                speed_elem = card.select_one('[class*="speed"]')
                speed = speed_elem.get_text(strip=True) if speed_elem else ""
                
                features = [speed] if speed else []
                
                # Contract length
                contract_elem = card.select_one('[class*="contract"], [class*="term"]')
                if contract_elem:
                    features.append(contract_elem.get_text(strip=True))
                
                deal = ScrapedDeal(
                    provider_name=provider_name,
                    product_name=product_name,
                    monthly_cost_gbp=monthly,
                    annual_cost_gbp=annual,
                    features=features[:5],
                    url=self.DEALS_URL,
                    source_site="Cable.co.uk",
                    extra={"speed": speed} if speed else {},
                )
                deals.append(deal)
                
            except Exception as e:
                logger.debug(f"Failed to parse Cable.co.uk card: {e}")
                continue
        
        return deals
    
    def _parse_price(self, text: str) -> tuple[float, float]:
        """Parse price from text."""
        numbers = re.findall(r'[\d,]+\.?\d*', text.replace(',', ''))
        if not numbers:
            return 0.0, 0.0
        
        amount = float(numbers[0])
        if amount < 100:
            return amount, amount * 12
        else:
            return amount / 12, amount


class BroadbandChoicesAgent(WebScrapingAgent):
    """
    Scrapes from BroadbandChoices.co.uk
    """
    
    BASE_URL = "https://www.broadbandchoices.co.uk"
    DEALS_URL = "https://www.broadbandchoices.co.uk/broadband"
    
    def __init__(self, cache_ttl: int = 1800):
        super().__init__(cache_ttl)
    
    async def scrape(self, postcode: str) -> List[ScrapedDeal]:
        """Scrape from BroadbandChoices."""
        deals = []
        context = None
        
        try:
            context = await self._create_context()
            page = await context.new_page()
            
            logger.info(f"Scraping BroadbandChoices for {postcode}")
            await page.goto(self.DEALS_URL, wait_until="domcontentloaded", timeout=30000)
            await self._random_delay(1000, 2000)
            
            # Handle cookies
            try:
                cookie_btn = await page.query_selector('[id*="accept"], button:has-text("Accept")')
                if cookie_btn:
                    await cookie_btn.click()
                    await self._random_delay(500, 800)
            except Exception:
                pass
            
            # Try entering postcode
            postcode_input = await page.query_selector('input[name*="postcode"], input[placeholder*="postcode" i]')
            if postcode_input:
                await postcode_input.fill(postcode)
                await self._random_delay(300, 500)
                
                submit = await page.query_selector('button[type="submit"]')
                if submit:
                    await submit.click()
                    try:
                        await page.wait_for_selector('[class*="result"], [class*="deal"]', timeout=15000)
                    except PlaywrightTimeout:
                        pass
            
            deals = await self._parse_results(page)
            
        except Exception as e:
            logger.error(f"BroadbandChoices scraping failed: {e}")
        finally:
            if context:
                await context.close()
        
        return deals
    
    async def _parse_results(self, page: Page) -> List[ScrapedDeal]:
        """Parse results from BroadbandChoices."""
        deals = []
        html = await page.content()
        soup = BeautifulSoup(html, 'lxml')
        
        # Find deal elements
        cards = soup.select('[class*="deal"], [class*="result"], [class*="offer"]')
        
        for card in cards[:20]:
            try:
                # Provider
                provider_elem = card.select_one('[class*="provider"], [class*="logo"] img, img[alt]')
                if not provider_elem:
                    continue
                
                if provider_elem.name == 'img':
                    provider_name = provider_elem.get('alt', '') or provider_elem.get('title', '')
                else:
                    provider_name = provider_elem.get_text(strip=True)
                
                if not provider_name:
                    continue
                
                # Price
                price_elem = card.select_one('[class*="price"]')
                if not price_elem:
                    continue
                
                price_text = price_elem.get_text(strip=True)
                numbers = re.findall(r'[\d,]+\.?\d*', price_text.replace(',', ''))
                if not numbers:
                    continue
                
                amount = float(numbers[0])
                if amount < 100:
                    monthly, annual = amount, amount * 12
                else:
                    monthly, annual = amount / 12, amount
                
                if monthly <= 0 or monthly > 150:
                    continue
                
                # Product name
                name_elem = card.select_one('[class*="name"], [class*="title"], h3')
                product_name = name_elem.get_text(strip=True) if name_elem else "Broadband"
                
                deals.append(ScrapedDeal(
                    provider_name=provider_name,
                    product_name=product_name,
                    monthly_cost_gbp=monthly,
                    annual_cost_gbp=annual,
                    features=[],
                    url=self.DEALS_URL,
                    source_site="BroadbandChoices",
                ))
                
            except Exception:
                continue
        
        return deals


async def search_broadband_providers(postcode: str) -> List[Dict[str, Any]]:
    """
    Main function to search all broadband comparison sites.
    Aggregates and deduplicates results.
    """
    from app.services.scrapers.web_agent import MultiSourceAgent
    
    agents = [
        UswitchBroadbandAgent(),
        CableCokUkAgent(),
        BroadbandChoicesAgent(),
    ]
    
    multi_agent = MultiSourceAgent(agents)
    results = await multi_agent.search(postcode)
    
    return results
