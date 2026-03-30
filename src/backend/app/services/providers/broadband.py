"""
Broadband provider search service.
Fetches live broadband deals with real redirect links to provider availability checkers.
"""
import logging
from typing import List, Dict, Any

from app.services.scrapers.live_deals import get_live_broadband_deals

logger = logging.getLogger(__name__)


async def search_providers(postcode: str) -> List[Dict[str, Any]]:
    """
    Search for broadband providers with live availability links.
    
    Returns links to:
    - Direct provider availability checkers
    - Real package availability for your address
    - Live pricing and current offers
    
    Each link checks actual availability at your postcode.
    """
    try:
        results = await get_live_broadband_deals(postcode)
        if results:
            logger.info(f"Found {len(results)} live broadband deals for {postcode}")
            return results
        return []
    except Exception as e:
        logger.error(f"Broadband provider search failed: {e}")
        return []
