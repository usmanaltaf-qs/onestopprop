"""
Home insurance provider search service.
Fetches live insurance quote links from major UK insurers.
"""
import logging
from typing import List, Dict, Any

from app.services.scrapers.live_deals import get_live_insurance_quotes

logger = logging.getLogger(__name__)


async def search_providers(postcode: str) -> List[Dict[str, Any]]:
    """
    Search for home insurance providers with live quote links.
    
    Returns links to:
    - Direct insurer quote pages
    - Comparison site quote engines
    - Live quote generation for your postcode
    
    Each link opens a real quote form with your postcode pre-filled.
    """
    try:
        results = await get_live_insurance_quotes(postcode)
        if results:
            logger.info(f"Found {len(results)} live insurance quote links for {postcode}")
            return results
        return []
    except Exception as e:
        logger.error(f"Insurance provider search failed: {e}")
        return []
