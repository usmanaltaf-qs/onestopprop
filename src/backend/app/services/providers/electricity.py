"""
Electricity provider search service.
Uses web scraping to fetch real electricity deals from UK energy providers.
"""
import asyncio
import logging
from typing import List, Dict, Any

from app.services.scrapers.energy_scraper import EnergyScraper

logger = logging.getLogger(__name__)


async def search_providers(postcode: str) -> List[Dict[str, Any]]:
    """
    Search for electricity providers available at the given postcode.
    
    Uses the EnergyScraper to:
    1. Query Octopus Energy's public API for real tariff data
    2. Calculate pricing based on Ofgem price cap data
    3. Aggregate results from multiple provider sources
    
    Returns real, up-to-date electricity deals sorted by price.
    """
    try:
        scraper = EnergyScraper(energy_type="electricity")
        results = await scraper.search(postcode)
        
        if results:
            logger.info(f"Found {len(results)} electricity deals for postcode {postcode}")
            return results
        
        # If scraping fails, log warning
        logger.warning(f"No electricity results from scraper for {postcode}")
        return []
        
    except Exception as e:
        logger.error(f"Electricity provider search failed: {e}")
        return []

