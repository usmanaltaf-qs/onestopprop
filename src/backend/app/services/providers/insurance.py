"""
Home insurance provider search service.
In production, this would integrate with insurance comparison APIs.
For demo purposes, returns mock data.
"""
import asyncio
import random
from typing import List, Dict, Any


# Mock home insurance providers
PROVIDERS = [
    {
        "name": "Aviva",
        "logo_url": "https://logo.clearbit.com/aviva.co.uk",
        "features": ["Buildings & contents", "24/7 claims", "Home emergency cover option"],
    },
    {
        "name": "Direct Line",
        "logo_url": "https://logo.clearbit.com/directline.com",
        "features": ["Guaranteed repairs", "No claims discount", "New for old cover"],
    },
    {
        "name": "Churchill",
        "logo_url": "https://logo.clearbit.com/churchill.com",
        "features": ["Multi-policy discount", "Online management", "Flexible cover levels"],
    },
    {
        "name": "Admiral",
        "logo_url": "https://logo.clearbit.com/admiral.com",
        "features": ["Multi-car discount links", "Home Emergency", "Legal cover included"],
    },
    {
        "name": "LV=",
        "logo_url": "https://logo.clearbit.com/lv.com",
        "features": ["Unlimited contents cover option", "Accidental damage", "5-star Defaqto"],
    },
    {
        "name": "More Than",
        "logo_url": "https://logo.clearbit.com/morethan.com",
        "features": ["Flexible excess", "Family cover", "Buildings only option"],
    },
    {
        "name": "Hiscox",
        "logo_url": "https://logo.clearbit.com/hiscox.co.uk",
        "features": ["High-value items", "Art and collectibles", "Premium service"],
    },
    {
        "name": "Legal & General",
        "logo_url": "https://logo.clearbit.com/legalandgeneral.com",
        "features": ["Home emergency", "Family legal protection", "No claims protection"],
    },
]


async def search_providers(postcode: str) -> List[Dict[str, Any]]:
    """
    Search for home insurance providers.
    """
    # Simulate API latency
    await asyncio.sleep(random.uniform(0.8, 1.8))
    
    results = []
    
    selected_providers = random.sample(PROVIDERS, random.randint(5, len(PROVIDERS)))
    
    for provider in selected_providers:
        # Generate realistic home insurance pricing
        # Combined buildings and contents: £15-45/month
        monthly_cost = round(random.uniform(15, 45), 2)
        annual_cost = round(monthly_cost * 12, 2)
        
        cover_type = random.choice(["Buildings & Contents", "Buildings Only", "Contents Only"])
        
        result = {
            "provider_name": provider["name"],
            "logo_url": provider["logo_url"],
            "product_name": cover_type,
            "monthly_cost_gbp": monthly_cost,
            "annual_cost_gbp": annual_cost,
            "features": provider["features"],
            "url": f"https://www.{provider['name'].lower().replace(' ', '').replace('&', '')}.co.uk/home-insurance",
            "best_deal": False,
            "extra": {
                "cover_type": cover_type,
                "buildings_cover": f"£{random.randint(300, 600)}k rebuild cost",
                "contents_cover": f"£{random.randint(30, 100)}k",
                "excess": f"£{random.choice([100, 150, 200, 250, 500])}",
                "accidental_damage": random.choice(["Included", "Optional extra", "Not included"]),
            }
        }
        results.append(result)
    
    return results
