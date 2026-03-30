import asyncio
from typing import Dict, List, Optional, Any
from datetime import datetime
import uuid

from app.schemas.search import ProviderResult, ServiceCategory

# Import provider modules
from app.services.providers import (
    gas, electricity, broadband, mortgage, insurance,
    water, council_tax, boiler_cover, removals
)

# Map categories to their provider functions
PROVIDER_FUNCTIONS = {
    ServiceCategory.GAS: gas.search_providers,
    ServiceCategory.ELECTRICITY: electricity.search_providers,
    ServiceCategory.BROADBAND: broadband.search_providers,
    ServiceCategory.MORTGAGE: mortgage.search_providers,
    ServiceCategory.HOME_INSURANCE: insurance.search_providers,
    ServiceCategory.WATER: water.search_providers,
    ServiceCategory.COUNCIL_TAX: council_tax.search_providers,
    ServiceCategory.BOILER_COVER: boiler_cover.search_providers,
    ServiceCategory.REMOVALS: removals.search_providers,
}


async def search_category(
    category: ServiceCategory,
    postcode: str,
    queue: Optional[asyncio.Queue] = None
) -> Dict[str, Any]:
    """
    Search providers for a single category.
    Optionally pushes progress events to a queue.
    """
    # Emit searching event
    if queue:
        await queue.put({
            "type": "progress",
            "payload": {
                "category": category.value,
                "status": "searching",
                "message": f"Searching for {category.value} deals..."
            }
        })
    
    try:
        # Call the provider function
        provider_func = PROVIDER_FUNCTIONS.get(category)
        if provider_func:
            providers = await provider_func(postcode)
        else:
            providers = []
        
        # Mark best deal
        if providers:
            # Sort by monthly cost and mark cheapest as best deal
            sorted_providers = sorted(
                providers,
                key=lambda p: (p.get("monthly_cost_gbp") or float('inf'))
            )
            if sorted_providers:
                sorted_providers[0]["best_deal"] = True
            providers = sorted_providers
        
        # Emit complete event
        if queue:
            await queue.put({
                "type": "progress",
                "payload": {
                    "category": category.value,
                    "status": "complete",
                    "message": f"{category.value.replace('_', ' ').title()} deals found",
                    "results_count": len(providers)
                }
            })
        
        return {
            "category": category.value,
            "providers": providers,
            "status": "complete"
        }
        
    except Exception as e:
        # Emit error event
        if queue:
            await queue.put({
                "type": "progress",
                "payload": {
                    "category": category.value,
                    "status": "error",
                    "message": str(e)
                }
            })
        
        return {
            "category": category.value,
            "providers": [],
            "status": "error",
            "error": str(e)
        }


async def run_provider_search(
    postcode: str,
    categories: Optional[List[str]] = None
) -> Dict[str, List[Dict]]:
    """
    Run provider search across all (or specified) categories.
    Returns aggregated results.
    """
    # Determine which categories to search
    if categories:
        cats_to_search = [
            ServiceCategory(c) for c in categories 
            if c in [sc.value for sc in ServiceCategory]
        ]
    else:
        cats_to_search = list(ServiceCategory)
    
    # Run all searches concurrently
    tasks = [
        search_category(cat, postcode)
        for cat in cats_to_search
    ]
    
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    # Aggregate results
    aggregated = {}
    for result in results:
        if isinstance(result, dict):
            cat = result.get("category")
            providers = result.get("providers", [])
            aggregated[cat] = providers
    
    return aggregated


async def run_provider_search_stream(
    postcode: str,
    queue: asyncio.Queue,
    categories: Optional[List[str]] = None
) -> None:
    """
    Run provider search with SSE streaming progress updates.
    Pushes events to the queue as each category completes.
    """
    # Determine which categories to search
    if categories:
        cats_to_search = [
            ServiceCategory(c) for c in categories 
            if c in [sc.value for sc in ServiceCategory]
        ]
    else:
        cats_to_search = list(ServiceCategory)
    
    # Emit initial pending events for all categories
    for cat in cats_to_search:
        await queue.put({
            "type": "progress",
            "payload": {
                "category": cat.value,
                "status": "pending",
                "message": "Waiting..."
            }
        })
    
    # Run all searches concurrently
    tasks = [
        search_category(cat, postcode, queue)
        for cat in cats_to_search
    ]
    
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    # Aggregate results
    aggregated = {}
    for result in results:
        if isinstance(result, dict):
            cat = result.get("category")
            providers = result.get("providers", [])
            aggregated[cat] = providers
    
    # Emit complete event with all results
    await queue.put({
        "type": "complete",
        "payload": aggregated
    })
    
    # Signal end of stream
    await queue.put(None)
