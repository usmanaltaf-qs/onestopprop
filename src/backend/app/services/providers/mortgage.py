"""
Mortgage provider search service.
Fetches live mortgage rate links from major UK lenders.
"""
import logging
from typing import List, Dict, Any

from app.services.scrapers.live_deals import get_live_mortgage_rates

logger = logging.getLogger(__name__)


async def search_providers(postcode: str) -> List[Dict[str, Any]]:
    """
    Search for mortgage providers with live rate links.
    
    Returns links to:
    - Direct lender mortgage rate pages
    - Comparison site best buy tables
    - Live mortgage calculators
    
    Each link opens the lender's current rates page.
    """
    try:
        # Default values - in production these would come from user input
        property_value = 250000
        deposit = 25000
        
        results = await get_live_mortgage_rates(property_value, deposit)
        if results:
            logger.info(f"Found {len(results)} live mortgage rate links")
            return results
        return []
    except Exception as e:
        logger.error(f"Mortgage provider search failed: {e}")
        return []
