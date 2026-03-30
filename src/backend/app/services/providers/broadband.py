"""
Broadband provider search service.
Uses web scraping to fetch real broadband deals from UK providers.
"""
import asyncio
import logging
from typing import List, Dict, Any

from app.services.scrapers.broadband_scraper import BroadbandScraper

logger = logging.getLogger(__name__)


async def search_providers(postcode: str) -> List[Dict[str, Any]]:
    """
    Search for broadband providers available at the given postcode.
    
    Uses the BroadbandScraper to:
    1. Check availability with major UK providers
    2. Get current package pricing and speeds
    3. Find best value deals across different speed tiers
    
    Returns real, up-to-date broadband deals sorted by price.
    """
    try:
        scraper = BroadbandScraper()
        results = await scraper.search(postcode)
        
        if results:
            logger.info(f"Found {len(results)} broadband deals for postcode {postcode}")
            return results
        
        # If scraping fails, log warning
        logger.warning(f"No broadband results from scraper for {postcode}")
        return []
        
    except Exception as e:
        logger.error(f"Broadband provider search failed: {e}")
        return []
