"""
Removals / moving services provider search.
In production, this would integrate with removal comparison APIs.
For demo purposes, returns mock data.
"""
import asyncio
import random
from typing import List, Dict, Any


# Mock removal companies
PROVIDERS = [
    {
        "name": "AnyVan",
        "logo_url": "https://logo.clearbit.com/anyvan.com",
        "features": ["Price comparison platform", "Rated movers", "Full protection available"],
    },
    {
        "name": "Pickfords",
        "logo_url": "https://logo.clearbit.com/pickfords.co.uk",
        "features": ["Established 1646", "International moves", "Full packing service"],
    },
    {
        "name": "Britannia Movers",
        "logo_url": "https://logo.clearbit.com/britannia-movers.co.uk",
        "features": ["Network of local movers", "Storage available", "Piano specialists"],
    },
    {
        "name": "Bishops Move",
        "logo_url": "https://logo.clearbit.com/bishopsmove.com",
        "features": ["Family run since 1854", "Specialist moves", "Secure storage"],
    },
    {
        "name": "Movera",
        "logo_url": "https://logo.clearbit.com/movera.co.uk",
        "features": ["Online booking", "Transparent pricing", "Insurance included"],
    },
    {
        "name": "Compare My Move",
        "logo_url": "https://logo.clearbit.com/comparemymove.com",
        "features": ["Up to 6 quotes", "Verified companies", "Free service"],
    },
    {
        "name": "Fantastic Removals",
        "logo_url": "https://logo.clearbit.com/fantasticservices.com",
        "features": ["Same day available", "Man and van option", "Flexible booking"],
    },
    {
        "name": "Anthony Ward Thomas",
        "logo_url": "https://logo.clearbit.com/awt.co.uk",
        "features": ["Premium service", "Fine art specialists", "White glove delivery"],
    },
]


async def search_providers(postcode: str) -> List[Dict[str, Any]]:
    """
    Search for removal companies.
    """
    # Simulate API latency
    await asyncio.sleep(random.uniform(0.8, 1.8))
    
    results = []
    
    selected_providers = random.sample(PROVIDERS, random.randint(5, len(PROVIDERS)))
    
    for provider in selected_providers:
        # Removal costs vary hugely based on property size and distance
        # Using typical 2-3 bed house, local move estimates
        
        service_type = random.choice([
            "Man & Van",
            "2 Men & Van",
            "Full Removal Service",
            "Premium Packing & Removal"
        ])
        
        # Price varies by service type
        if service_type == "Man & Van":
            quote = random.randint(200, 400)
        elif service_type == "2 Men & Van":
            quote = random.randint(350, 600)
        elif service_type == "Full Removal Service":
            quote = random.randint(500, 1200)
        else:  # Premium
            quote = random.randint(1000, 2500)
        
        result = {
            "provider_name": provider["name"],
            "logo_url": provider["logo_url"],
            "product_name": service_type,
            "monthly_cost_gbp": None,  # One-off service
            "annual_cost_gbp": None,
            "quote_gbp": quote,
            "features": provider["features"],
            "url": f"https://www.{provider['name'].lower().replace(' ', '').replace('&', '')}.co.uk",
            "best_deal": False,
            "extra": {
                "service_type": service_type,
                "estimated_duration": f"{random.randint(2, 8)} hours",
                "packing_included": random.choice([True, False]),
                "insurance_included": random.choice([True, True, False]),
                "storage_available": random.choice([True, False]),
                "weekend_surcharge": f"+{random.randint(10, 25)}%",
                "note": "Quote based on local move for 2-3 bed property. Get a detailed survey for accurate pricing.",
            }
        }
        results.append(result)
    
    return results
