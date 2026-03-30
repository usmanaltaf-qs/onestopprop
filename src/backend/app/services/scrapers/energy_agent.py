"""
Real Energy Scraper - Visits comparison websites to get live gas/electricity prices.
Targets: Uswitch, MoneySuperMarket, EnergyHelpline
"""
import asyncio
import logging
import re
from datetime import datetime
from typing import List, Dict, Any, Optional
from urllib.parse import urljoin, quote

from playwright.async_api import Page, TimeoutError as PlaywrightTimeout
from bs4 import BeautifulSoup

from app.services.scrapers.web_agent import WebScrapingAgent, ScrapedDeal

logger = logging.getLogger(__name__)


class UswitchEnergyAgent(WebScrapingAgent):
    """
    Scrapes real energy deals from Uswitch.com
    One of the UK's largest energy comparison sites.
    """
    
    BASE_URL = "https://www.uswitch.com"
    SEARCH_URL = "https://www.uswitch.com/gas-electricity/results/"
    
    def __init__(self, energy_type: str = "dual", cache_ttl: int = 1800):
        super().__init__(cache_ttl)
        self.energy_type = energy_type  # "gas", "electricity", or "dual"
    
    async def scrape(self, postcode: str) -> List[ScrapedDeal]:
        """
        Scrape energy deals from Uswitch.
        Uses their quick comparison tool.
        """
        deals = []
        context = None
        
        try:
            context = await self._create_context()
            page = await context.new_page()
            
            # Go to Uswitch energy comparison page
            logger.info(f"Navigating to Uswitch for postcode {postcode}")
            await page.goto(
                f"{self.BASE_URL}/gas-electricity/",
                wait_until="domcontentloaded",
                timeout=30000
            )
            await self._random_delay(1000, 2000)
            
            # Accept cookies if banner appears
            try:
                cookie_btn = await page.query_selector('[data-testid="accept-all-cookies"]')
                if not cookie_btn:
                    cookie_btn = await page.query_selector('button:has-text("Accept all")')
                if cookie_btn:
                    await cookie_btn.click()
                    await self._random_delay(500, 1000)
            except Exception:
                pass
            
            # Enter postcode
            postcode_input = await page.query_selector('input[name="postcode"], input[placeholder*="postcode" i], #postcode')
            if postcode_input:
                await postcode_input.fill(postcode)
                await self._random_delay(300, 600)
                
                # Click compare/search button
                compare_btn = await page.query_selector('button[type="submit"], button:has-text("Compare")')
                if compare_btn:
                    await compare_btn.click()
                    
                    # Wait for results
                    try:
                        await page.wait_for_selector('[class*="result"], [class*="tariff"], [class*="deal"]', timeout=15000)
                        await self._random_delay(1000, 2000)
                        
                        # Parse results
                        deals = await self._parse_results(page)
                    except PlaywrightTimeout:
                        logger.warning("Timeout waiting for Uswitch results")
            
            # Alternative: scrape from their energy-deals page
            if not deals:
                deals = await self._scrape_deals_page(page)
            
        except Exception as e:
            logger.error(f"Uswitch scraping failed: {e}")
        finally:
            if context:
                await context.close()
        
        return deals
    
    async def _parse_results(self, page: Page) -> List[ScrapedDeal]:
        """Parse energy tariff results from the page."""
        deals = []
        
        html = await page.content()
        soup = BeautifulSoup(html, 'lxml')
        
        # Look for tariff cards/results
        tariff_cards = soup.select('[class*="tariff"], [class*="result-card"], [class*="deal-card"]')
        
        for card in tariff_cards[:20]:  # Limit to top 20
            try:
                # Extract provider name
                provider_elem = card.select_one('[class*="provider"], [class*="supplier"], h3, h4')
                provider_name = provider_elem.get_text(strip=True) if provider_elem else None
                
                # Extract tariff name
                tariff_elem = card.select_one('[class*="tariff-name"], [class*="product-name"]')
                tariff_name = tariff_elem.get_text(strip=True) if tariff_elem else "Standard Tariff"
                
                # Extract price - look for monthly or annual cost
                price_text = ""
                for price_elem in card.select('[class*="price"], [class*="cost"], [class*="amount"]'):
                    text = price_elem.get_text(strip=True)
                    if '£' in text:
                        price_text = text
                        break
                
                if not provider_name or not price_text:
                    continue
                
                # Parse price
                monthly_cost, annual_cost = self._parse_price(price_text)
                if monthly_cost <= 0:
                    continue
                
                # Extract features
                features = []
                for feat in card.select('[class*="feature"], li'):
                    feat_text = feat.get_text(strip=True)
                    if feat_text and len(feat_text) < 100:
                        features.append(feat_text)
                
                # Extract URL
                link = card.select_one('a[href*="tariff"], a[href*="deal"]')
                url = link.get('href', '') if link else ''
                if url and not url.startswith('http'):
                    url = urljoin(self.BASE_URL, url)
                
                deal = ScrapedDeal(
                    provider_name=provider_name,
                    product_name=tariff_name,
                    monthly_cost_gbp=monthly_cost,
                    annual_cost_gbp=annual_cost,
                    features=features[:5],
                    url=url or f"{self.BASE_URL}/gas-electricity/",
                    source_site="Uswitch",
                    extra={
                        "energy_type": self.energy_type,
                    }
                )
                deals.append(deal)
                
            except Exception as e:
                logger.debug(f"Failed to parse tariff card: {e}")
                continue
        
        return deals
    
    async def _scrape_deals_page(self, page: Page) -> List[ScrapedDeal]:
        """Fallback: Scrape the deals/cheapest tariffs page."""
        deals = []
        
        try:
            await page.goto(
                f"{self.BASE_URL}/gas-electricity/guides/cheapest-energy-deals/",
                wait_until="domcontentloaded",
                timeout=20000
            )
            await self._random_delay(1000, 2000)
            
            html = await page.content()
            soup = BeautifulSoup(html, 'lxml')
            
            # Find tariff tables or lists
            tables = soup.select('table')
            for table in tables:
                rows = table.select('tr')
                for row in rows[1:]:  # Skip header
                    cells = row.select('td')
                    if len(cells) >= 2:
                        provider = cells[0].get_text(strip=True)
                        price_text = cells[1].get_text(strip=True) if len(cells) > 1 else ""
                        
                        if provider and '£' in price_text:
                            monthly, annual = self._parse_price(price_text)
                            if monthly > 0:
                                deals.append(ScrapedDeal(
                                    provider_name=provider,
                                    product_name="Variable Tariff",
                                    monthly_cost_gbp=monthly,
                                    annual_cost_gbp=annual,
                                    features=["From comparison table"],
                                    url=f"{self.BASE_URL}/gas-electricity/",
                                    source_site="Uswitch",
                                ))
        except Exception as e:
            logger.debug(f"Deals page scraping failed: {e}")
        
        return deals
    
    def _parse_price(self, text: str) -> tuple[float, float]:
        """Extract monthly and annual cost from price text."""
        # Remove currency symbols and extract numbers
        numbers = re.findall(r'[\d,]+\.?\d*', text.replace(',', ''))
        
        if not numbers:
            return 0.0, 0.0
        
        # Try to determine if it's monthly or annual
        text_lower = text.lower()
        amount = float(numbers[0])
        
        if 'month' in text_lower or '/mo' in text_lower:
            return amount, amount * 12
        elif 'year' in text_lower or 'annual' in text_lower or amount > 500:
            return amount / 12, amount
        else:
            # Assume monthly if amount is reasonable
            if amount < 300:
                return amount, amount * 12
            else:
                return amount / 12, amount


class MoneySuperMarketEnergyAgent(WebScrapingAgent):
    """
    Scrapes real energy deals from MoneySuperMarket.com
    """
    
    BASE_URL = "https://www.moneysupermarket.com"
    ENERGY_URL = "https://www.moneysupermarket.com/gas-and-electricity/"
    
    def __init__(self, energy_type: str = "dual", cache_ttl: int = 1800):
        super().__init__(cache_ttl)
        self.energy_type = energy_type
    
    async def scrape(self, postcode: str) -> List[ScrapedDeal]:
        """Scrape energy deals from MoneySuperMarket."""
        deals = []
        context = None
        
        try:
            context = await self._create_context()
            page = await context.new_page()
            
            logger.info(f"Navigating to MoneySuperMarket for postcode {postcode}")
            await page.goto(self.ENERGY_URL, wait_until="domcontentloaded", timeout=30000)
            await self._random_delay(1000, 2000)
            
            # Accept cookies
            try:
                cookie_btn = await page.query_selector('[id*="accept"], button:has-text("Accept")')
                if cookie_btn:
                    await cookie_btn.click()
                    await self._random_delay(500, 1000)
            except Exception:
                pass
            
            # Try to find and fill postcode
            postcode_input = await page.query_selector('input[name*="postcode"], input[placeholder*="postcode" i]')
            if postcode_input:
                await postcode_input.fill(postcode)
                await self._random_delay(300, 600)
                
                # Submit
                submit_btn = await page.query_selector('button[type="submit"]')
                if submit_btn:
                    await submit_btn.click()
                    
                    try:
                        await page.wait_for_selector('[class*="result"], [class*="tariff"]', timeout=15000)
                        deals = await self._parse_results(page)
                    except PlaywrightTimeout:
                        pass
            
            # Fallback: scrape from guides/articles
            if not deals:
                deals = await self._scrape_guide_page(page)
                
        except Exception as e:
            logger.error(f"MoneySuperMarket scraping failed: {e}")
        finally:
            if context:
                await context.close()
        
        return deals
    
    async def _parse_results(self, page: Page) -> List[ScrapedDeal]:
        """Parse results from MoneySuperMarket."""
        deals = []
        html = await page.content()
        soup = BeautifulSoup(html, 'lxml')
        
        # Find result cards
        cards = soup.select('[class*="ResultCard"], [class*="tariff-card"], [class*="deal"]')
        
        for card in cards[:15]:
            try:
                provider = card.select_one('[class*="provider"], [class*="brand"]')
                if not provider:
                    continue
                    
                price = card.select_one('[class*="price"], [class*="cost"]')
                price_text = price.get_text(strip=True) if price else ""
                
                if '£' not in price_text:
                    continue
                
                monthly, annual = self._parse_price(price_text)
                if monthly <= 0:
                    continue
                
                deals.append(ScrapedDeal(
                    provider_name=provider.get_text(strip=True),
                    product_name="Energy Tariff",
                    monthly_cost_gbp=monthly,
                    annual_cost_gbp=annual,
                    features=[],
                    url=self.ENERGY_URL,
                    source_site="MoneySuperMarket",
                ))
            except Exception:
                continue
        
        return deals
    
    async def _scrape_guide_page(self, page: Page) -> List[ScrapedDeal]:
        """Scrape from cheapest deals guide."""
        deals = []
        
        try:
            await page.goto(
                f"{self.BASE_URL}/gas-and-electricity/cheapest-energy-suppliers/",
                wait_until="domcontentloaded",
                timeout=20000
            )
            await self._random_delay(1000, 1500)
            
            html = await page.content()
            soup = BeautifulSoup(html, 'lxml')
            
            # Parse any tables with provider data
            for table in soup.select('table'):
                for row in table.select('tr')[1:]:
                    cells = row.select('td, th')
                    if len(cells) >= 2:
                        provider = cells[0].get_text(strip=True)
                        price_text = ""
                        for cell in cells[1:]:
                            text = cell.get_text(strip=True)
                            if '£' in text:
                                price_text = text
                                break
                        
                        if provider and price_text:
                            monthly, annual = self._parse_price(price_text)
                            if monthly > 0:
                                deals.append(ScrapedDeal(
                                    provider_name=provider,
                                    product_name="Standard Variable",
                                    monthly_cost_gbp=monthly,
                                    annual_cost_gbp=annual,
                                    features=[],
                                    url=self.ENERGY_URL,
                                    source_site="MoneySuperMarket",
                                ))
        except Exception as e:
            logger.debug(f"Guide page failed: {e}")
        
        return deals
    
    def _parse_price(self, text: str) -> tuple[float, float]:
        """Parse price text to get monthly/annual costs."""
        numbers = re.findall(r'[\d,]+\.?\d*', text.replace(',', ''))
        if not numbers:
            return 0.0, 0.0
        
        amount = float(numbers[0])
        text_lower = text.lower()
        
        if 'month' in text_lower:
            return amount, amount * 12
        elif 'year' in text_lower or amount > 500:
            return amount / 12, amount
        elif amount < 300:
            return amount, amount * 12
        else:
            return amount / 12, amount


class EnergyHelplineAgent(WebScrapingAgent):
    """
    Scrapes from Energy Helpline - another UK comparison site.
    """
    
    BASE_URL = "https://www.energyhelpline.com"
    
    def __init__(self, energy_type: str = "dual", cache_ttl: int = 1800):
        super().__init__(cache_ttl)
        self.energy_type = energy_type
    
    async def scrape(self, postcode: str) -> List[ScrapedDeal]:
        """Scrape energy deals from Energy Helpline."""
        deals = []
        context = None
        
        try:
            context = await self._create_context()
            page = await context.new_page()
            
            await page.goto(
                f"{self.BASE_URL}/",
                wait_until="domcontentloaded",
                timeout=30000
            )
            await self._random_delay(1000, 2000)
            
            # Handle cookie consent
            try:
                cookie_btn = await page.query_selector('[class*="accept"], button:has-text("Accept")')
                if cookie_btn:
                    await cookie_btn.click()
                    await self._random_delay(500, 800)
            except Exception:
                pass
            
            # Try postcode entry
            postcode_input = await page.query_selector('input[name*="postcode"], input[id*="postcode"]')
            if postcode_input:
                await postcode_input.fill(postcode)
                await self._random_delay(300, 500)
                
                submit = await page.query_selector('button[type="submit"], input[type="submit"]')
                if submit:
                    await submit.click()
                    
                    try:
                        await page.wait_for_selector('[class*="result"], [class*="tariff"]', timeout=15000)
                        deals = await self._parse_page(page)
                    except PlaywrightTimeout:
                        pass
            
            # Fallback to cheapest deals page
            if not deals:
                await page.goto(
                    f"{self.BASE_URL}/energy/cheapest-tariffs/",
                    wait_until="domcontentloaded",
                    timeout=20000
                )
                deals = await self._parse_page(page)
                
        except Exception as e:
            logger.error(f"Energy Helpline scraping failed: {e}")
        finally:
            if context:
                await context.close()
        
        return deals
    
    async def _parse_page(self, page: Page) -> List[ScrapedDeal]:
        """Parse deals from the page."""
        deals = []
        html = await page.content()
        soup = BeautifulSoup(html, 'lxml')
        
        # Find tariff/deal elements
        for elem in soup.select('[class*="tariff"], [class*="deal"], [class*="result"]')[:15]:
            try:
                provider = elem.select_one('[class*="provider"], [class*="supplier"], strong, h3')
                if not provider:
                    continue
                
                price_elem = elem.select_one('[class*="price"], [class*="cost"]')
                if not price_elem or '£' not in price_elem.get_text():
                    continue
                
                price_text = price_elem.get_text(strip=True)
                numbers = re.findall(r'[\d,]+\.?\d*', price_text.replace(',', ''))
                if not numbers:
                    continue
                
                amount = float(numbers[0])
                if amount > 500:
                    monthly, annual = amount / 12, amount
                else:
                    monthly, annual = amount, amount * 12
                
                deals.append(ScrapedDeal(
                    provider_name=provider.get_text(strip=True),
                    product_name="Energy Tariff",
                    monthly_cost_gbp=monthly,
                    annual_cost_gbp=annual,
                    features=[],
                    url=self.BASE_URL,
                    source_site="EnergyHelpline",
                ))
            except Exception:
                continue
        
        return deals


async def search_energy_providers(postcode: str, energy_type: str = "dual") -> List[Dict[str, Any]]:
    """
    Main function to search all energy comparison sites.
    Aggregates and deduplicates results.
    """
    from app.services.scrapers.web_agent import MultiSourceAgent
    
    agents = [
        UswitchEnergyAgent(energy_type=energy_type),
        MoneySuperMarketEnergyAgent(energy_type=energy_type),
        EnergyHelplineAgent(energy_type=energy_type),
    ]
    
    multi_agent = MultiSourceAgent(agents)
    results = await multi_agent.search(postcode)
    
    return results
