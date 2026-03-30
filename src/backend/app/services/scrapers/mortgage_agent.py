"""
Real Mortgage Scraper - Visits comparison websites to get live mortgage rates.
Targets: MoneySuperMarket, Compare the Market, MoneySavingExpert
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


class MoneySuperMarketMortgageAgent(WebScrapingAgent):
    """
    Scrapes mortgage rates from MoneySuperMarket.com
    """
    
    BASE_URL = "https://www.moneysupermarket.com"
    MORTGAGE_URL = "https://www.moneysupermarket.com/mortgages/"
    
    def __init__(self, cache_ttl: int = 3600):
        super().__init__(cache_ttl)
    
    async def scrape(self, postcode: str) -> List[ScrapedDeal]:
        """Scrape mortgage rates from MoneySuperMarket."""
        deals = []
        context = None
        
        try:
            context = await self._create_context()
            page = await context.new_page()
            
            logger.info("Scraping MoneySuperMarket mortgages")
            
            # Go to mortgage comparison page
            await page.goto(self.MORTGAGE_URL, wait_until="domcontentloaded", timeout=30000)
            await self._random_delay(1000, 2000)
            
            # Handle cookies
            try:
                cookie_btn = await page.query_selector('[id*="accept"], button:has-text("Accept")')
                if cookie_btn:
                    await cookie_btn.click()
                    await self._random_delay(500, 800)
            except Exception:
                pass
            
            # Scrape the page
            deals = await self._scrape_page(page)
            
            # Try best deals page
            if not deals or len(deals) < 3:
                await page.goto(
                    f"{self.BASE_URL}/mortgages/best-mortgage-rates/",
                    wait_until="domcontentloaded",
                    timeout=20000
                )
                await self._random_delay(1000, 1500)
                more_deals = await self._scrape_page(page)
                deals.extend(more_deals)
            
        except Exception as e:
            logger.error(f"MoneySuperMarket mortgage scraping failed: {e}")
        finally:
            if context:
                await context.close()
        
        return deals
    
    async def _scrape_page(self, page: Page) -> List[ScrapedDeal]:
        """Parse mortgage data from page."""
        deals = []
        html = await page.content()
        soup = BeautifulSoup(html, 'lxml')
        
        # Find tables with mortgage data
        for table in soup.select('table'):
            rows = table.select('tr')
            for row in rows[1:]:  # Skip header
                cells = row.select('td')
                if len(cells) >= 2:
                    try:
                        lender = cells[0].get_text(strip=True)
                        
                        # Look for rate and other info
                        rate = ""
                        monthly = 0.0
                        
                        for cell in cells:
                            text = cell.get_text(strip=True)
                            # Look for percentage (interest rate)
                            if '%' in text and not rate:
                                rate_match = re.search(r'(\d+\.?\d*)\s*%', text)
                                if rate_match:
                                    rate = f"{rate_match.group(1)}%"
                            # Look for monthly payment
                            if '£' in text and monthly == 0:
                                price_match = re.search(r'£([\d,]+\.?\d*)', text.replace(',', ''))
                                if price_match:
                                    monthly = float(price_match.group(1))
                        
                        if lender and (rate or monthly > 0):
                            # Use rate as the monthly cost indicator if no actual monthly
                            if monthly == 0 and rate:
                                # Calculate example monthly on £200k mortgage
                                try:
                                    rate_num = float(rate.replace('%', ''))
                                    # Rough monthly interest on £200k
                                    monthly = (200000 * (rate_num / 100)) / 12
                                except:
                                    monthly = 500  # Default
                            
                            deals.append(ScrapedDeal(
                                provider_name=lender,
                                product_name=f"Mortgage @ {rate}" if rate else "Mortgage",
                                monthly_cost_gbp=monthly,
                                annual_cost_gbp=monthly * 12,
                                features=[f"Interest Rate: {rate}"] if rate else [],
                                url=self.MORTGAGE_URL,
                                source_site="MoneySuperMarket",
                                extra={"rate": rate} if rate else {},
                            ))
                    except Exception as e:
                        logger.debug(f"Failed to parse mortgage row: {e}")
                        continue
        
        # Also look for card-style listings
        for card in soup.select('[class*="mortgage"], [class*="lender"], [class*="rate-card"]'):
            try:
                lender_elem = card.select_one('[class*="lender"], [class*="provider"], h3, strong')
                rate_elem = card.select_one('[class*="rate"], [class*="percent"]')
                
                if lender_elem and rate_elem:
                    lender = lender_elem.get_text(strip=True)
                    rate_text = rate_elem.get_text(strip=True)
                    
                    rate_match = re.search(r'(\d+\.?\d*)\s*%', rate_text)
                    if rate_match and lender:
                        rate = f"{rate_match.group(1)}%"
                        rate_num = float(rate_match.group(1))
                        monthly = (200000 * (rate_num / 100)) / 12
                        
                        deals.append(ScrapedDeal(
                            provider_name=lender,
                            product_name=f"Mortgage @ {rate}",
                            monthly_cost_gbp=monthly,
                            annual_cost_gbp=monthly * 12,
                            features=[f"Interest Rate: {rate}"],
                            url=self.MORTGAGE_URL,
                            source_site="MoneySuperMarket",
                            extra={"rate": rate},
                        ))
            except Exception:
                continue
        
        return deals


class MoneySavingExpertMortgageAgent(WebScrapingAgent):
    """
    Scrapes from MoneySavingExpert's mortgage best-buys.
    """
    
    BASE_URL = "https://www.moneysavingexpert.com"
    MORTGAGE_URL = "https://www.moneysavingexpert.com/mortgages/best-buys/"
    
    def __init__(self, cache_ttl: int = 3600):
        super().__init__(cache_ttl)
    
    async def scrape(self, postcode: str) -> List[ScrapedDeal]:
        """Scrape from MoneySavingExpert."""
        deals = []
        context = None
        
        try:
            context = await self._create_context()
            page = await context.new_page()
            
            logger.info("Scraping MoneySavingExpert mortgages")
            await page.goto(self.MORTGAGE_URL, wait_until="domcontentloaded", timeout=30000)
            await self._random_delay(1500, 2500)
            
            # Handle cookies
            try:
                cookie_btn = await page.query_selector('[id*="accept"], button:has-text("Accept")')
                if cookie_btn:
                    await cookie_btn.click()
                    await self._random_delay(500, 800)
            except Exception:
                pass
            
            deals = await self._scrape_page(page)
            
        except Exception as e:
            logger.error(f"MSE mortgage scraping failed: {e}")
        finally:
            if context:
                await context.close()
        
        return deals
    
    async def _scrape_page(self, page: Page) -> List[ScrapedDeal]:
        """Parse mortgage data from MSE."""
        deals = []
        html = await page.content()
        soup = BeautifulSoup(html, 'lxml')
        
        # MSE has structured mortgage tables
        for table in soup.select('table'):
            rows = table.select('tr')
            for row in rows[1:]:
                cells = row.select('td')
                if len(cells) >= 2:
                    try:
                        lender = cells[0].get_text(strip=True)
                        
                        rate = ""
                        for cell in cells:
                            text = cell.get_text(strip=True)
                            rate_match = re.search(r'(\d+\.?\d*)\s*%', text)
                            if rate_match:
                                rate = f"{rate_match.group(1)}%"
                                break
                        
                        if lender and rate and len(lender) < 50:
                            rate_num = float(rate.replace('%', ''))
                            monthly = (200000 * (rate_num / 100)) / 12
                            
                            deals.append(ScrapedDeal(
                                provider_name=lender,
                                product_name=f"Mortgage @ {rate}",
                                monthly_cost_gbp=monthly,
                                annual_cost_gbp=monthly * 12,
                                features=[f"Interest Rate: {rate}", "From MSE Best Buys"],
                                url=self.MORTGAGE_URL,
                                source_site="MoneySavingExpert",
                                extra={"rate": rate},
                            ))
                    except Exception:
                        continue
        
        # Also look for deal cards
        for card in soup.select('[class*="deal"], [class*="mortgage"], [class*="best-buy"]'):
            try:
                lender_elem = card.select_one('[class*="lender"], [class*="provider"], strong, h3, h4')
                rate_elem = card.select_one('[class*="rate"]')
                
                if lender_elem:
                    lender = lender_elem.get_text(strip=True)
                    
                    # Find rate anywhere in card
                    card_text = card.get_text()
                    rate_match = re.search(r'(\d+\.?\d*)\s*%', card_text)
                    
                    if rate_match and len(lender) < 50:
                        rate = f"{rate_match.group(1)}%"
                        rate_num = float(rate_match.group(1))
                        monthly = (200000 * (rate_num / 100)) / 12
                        
                        deals.append(ScrapedDeal(
                            provider_name=lender,
                            product_name=f"Mortgage @ {rate}",
                            monthly_cost_gbp=monthly,
                            annual_cost_gbp=monthly * 12,
                            features=[f"Interest Rate: {rate}"],
                            url=self.MORTGAGE_URL,
                            source_site="MoneySavingExpert",
                            extra={"rate": rate},
                        ))
            except Exception:
                continue
        
        return deals


class CompareTheMarketMortgageAgent(WebScrapingAgent):
    """
    Scrapes from Compare the Market.
    """
    
    BASE_URL = "https://www.comparethemarket.com"
    MORTGAGE_URL = "https://www.comparethemarket.com/mortgages/"
    
    def __init__(self, cache_ttl: int = 3600):
        super().__init__(cache_ttl)
    
    async def scrape(self, postcode: str) -> List[ScrapedDeal]:
        """Scrape from Compare the Market."""
        deals = []
        context = None
        
        try:
            context = await self._create_context()
            page = await context.new_page()
            
            logger.info("Scraping Compare the Market mortgages")
            await page.goto(self.MORTGAGE_URL, wait_until="domcontentloaded", timeout=30000)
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
            
        except Exception as e:
            logger.error(f"Compare the Market mortgage failed: {e}")
        finally:
            if context:
                await context.close()
        
        return deals
    
    async def _scrape_page(self, page: Page) -> List[ScrapedDeal]:
        """Parse page for mortgage data."""
        deals = []
        html = await page.content()
        soup = BeautifulSoup(html, 'lxml')
        
        # Look for tables
        for table in soup.select('table'):
            for row in table.select('tr')[1:]:
                cells = row.select('td')
                if len(cells) >= 2:
                    lender = cells[0].get_text(strip=True)
                    
                    rate = ""
                    for cell in cells:
                        text = cell.get_text(strip=True)
                        match = re.search(r'(\d+\.?\d*)\s*%', text)
                        if match:
                            rate = f"{match.group(1)}%"
                            break
                    
                    if lender and rate:
                        rate_num = float(rate.replace('%', ''))
                        monthly = (200000 * (rate_num / 100)) / 12
                        
                        deals.append(ScrapedDeal(
                            provider_name=lender,
                            product_name=f"Mortgage @ {rate}",
                            monthly_cost_gbp=monthly,
                            annual_cost_gbp=monthly * 12,
                            features=[f"Interest Rate: {rate}"],
                            url=self.MORTGAGE_URL,
                            source_site="CompareTheMarket",
                            extra={"rate": rate},
                        ))
        
        return deals


async def search_mortgage_providers(postcode: str) -> List[Dict[str, Any]]:
    """
    Search all mortgage comparison sites.
    """
    from app.services.scrapers.web_agent import MultiSourceAgent
    
    agents = [
        MoneySuperMarketMortgageAgent(),
        MoneySavingExpertMortgageAgent(),
        CompareTheMarketMortgageAgent(),
    ]
    
    multi_agent = MultiSourceAgent(agents)
    results = await multi_agent.search(postcode)
    
    return results
