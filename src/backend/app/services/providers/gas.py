"""
Gas provider search service.
Fetches live gas deals with real redirect links to provider quotes.
"""
import logging
from typing import List, Dict, Any

from app.services.scrapers.live_deals import get_live_energy_deals

logger = logging.getLogger(__name__)


async def search_providers(postcode: str) -> List[Dict[str, Any]]:
    """
    Search for gas providers with live pricing links.
    
    Returns links to:
    - Live Octopus Energy API tariffs
    - Direct provider quote pages
    - Comparison site results for your postcode
    
    Each link opens the provider's real quote page with your postcode.
    """
    try:
        results = await get_live_energy_deals(postcode, energy_type="gas")
        if results:
            logger.info(f"Found {len(results)} live gas deals for {postcode}")
            return results
        return []
    except Exception as e:
        logger.error(f"Gas provider search failed: {e}")
        return []
