"""
Boiler cover / home emergency cover provider search service.
In production, this would integrate with insurance comparison APIs.
For demo purposes, returns mock data.
"""
import asyncio
import random
from typing import List, Dict, Any


# Mock boiler cover providers
PROVIDERS = [
    {
        "name": "British Gas HomeCare",
        "logo_url": "https://logo.clearbit.com/britishgas.co.uk",
        "products": [
            {"name": "HomeCare One", "includes": ["Boiler"], "price_range": (12, 18)},
            {"name": "HomeCare Two", "includes": ["Boiler", "Controls"], "price_range": (16, 22)},
            {"name": "HomeCare Three", "includes": ["Boiler", "Heating", "Plumbing"], "price_range": (22, 30)},
            {"name": "HomeCare Four", "includes": ["Boiler", "Heating", "Plumbing", "Electrics"], "price_range": (28, 38)},
        ],
        "features": ["No excess option", "Annual service included", "7-day repairs"],
    },
    {
        "name": "HomeServe",
        "logo_url": "https://logo.clearbit.com/homeserve.com",
        "products": [
            {"name": "Boiler Cover", "includes": ["Boiler"], "price_range": (10, 15)},
            {"name": "Heating Cover", "includes": ["Boiler", "Central Heating"], "price_range": (14, 20)},
            {"name": "Complete Cover", "includes": ["Boiler", "Heating", "Plumbing", "Drains"], "price_range": (24, 34)},
        ],
        "features": ["24/7 emergency line", "Nationwide engineers", "No call-out fee"],
    },
    {
        "name": "Hometree",
        "logo_url": "https://logo.clearbit.com/hometree.co.uk",
        "products": [
            {"name": "Basic Boiler", "includes": ["Boiler repairs"], "price_range": (8, 14)},
            {"name": "Boiler & Service", "includes": ["Boiler", "Annual service"], "price_range": (14, 20)},
            {"name": "Complete Home", "includes": ["Boiler", "Heating", "Plumbing", "Electrics"], "price_range": (22, 32)},
        ],
        "features": ["Best price guarantee", "5-star Trustpilot", "Flexible plans"],
    },
    {
        "name": "247 Home Rescue",
        "logo_url": "https://logo.clearbit.com/247homerescue.co.uk",
        "products": [
            {"name": "Boiler Only", "includes": ["Boiler"], "price_range": (9, 14)},
            {"name": "Boiler & Heating", "includes": ["Boiler", "Central Heating"], "price_range": (13, 19)},
            {"name": "Complete", "includes": ["Boiler", "Heating", "Plumbing", "Electrics"], "price_range": (20, 30)},
        ],
        "features": ["Fixed prices", "No age limits on boilers", "24/7 claims"],
    },
    {
        "name": "CORGI HomePlan",
        "logo_url": "https://logo.clearbit.com/corgihomeplan.co.uk",
        "products": [
            {"name": "Essentials", "includes": ["Boiler"], "price_range": (10, 16)},
            {"name": "Essentials+", "includes": ["Boiler", "Controls"], "price_range": (14, 20)},
            {"name": "Premium", "includes": ["Boiler", "Heating", "Plumbing"], "price_range": (20, 28)},
        ],
        "features": ["Gas Safe registered", "Annual service", "Parts and labour"],
    },
    {
        "name": "YourRepair",
        "logo_url": "https://logo.clearbit.com/yourrepair.co.uk",
        "products": [
            {"name": "Boiler Only", "includes": ["Boiler repairs"], "price_range": (7, 12)},
            {"name": "Boiler Plus", "includes": ["Boiler", "Service"], "price_range": (11, 17)},
            {"name": "Gold Cover", "includes": ["Boiler", "Heating", "Plumbing", "Electrics"], "price_range": (18, 26)},
        ],
        "features": ["Low cost options", "No upper age limit", "Unlimited repairs"],
    },
]


async def search_providers(postcode: str) -> List[Dict[str, Any]]:
    """
    Search for boiler cover providers.
    """
    # Simulate API latency
    await asyncio.sleep(random.uniform(0.6, 1.4))
    
    results = []
    
    selected_providers = random.sample(PROVIDERS, random.randint(4, len(PROVIDERS)))
    
    for provider in selected_providers:
        product = random.choice(provider["products"])
        
        monthly_cost = round(random.uniform(*product["price_range"]), 2)
        annual_cost = round(monthly_cost * 12, 2)
        
        result = {
            "provider_name": provider["name"],
            "logo_url": provider["logo_url"],
            "product_name": product["name"],
            "monthly_cost_gbp": monthly_cost,
            "annual_cost_gbp": annual_cost,
            "features": provider["features"],
            "url": f"https://www.{provider['name'].lower().replace(' ', '')}.co.uk/boiler-cover",
            "best_deal": False,
            "extra": {
                "includes": product["includes"],
                "excess": f"£{random.choice([0, 50, 60, 75, 95])}",
                "annual_service": random.choice(["Included", "Optional extra", "Not included"]),
                "call_out_limit": random.choice(["Unlimited", "6 per year", "4 per year"]),
                "boiler_age_limit": random.choice(["None", "Up to 15 years", "Up to 10 years"]),
            }
        }
        results.append(result)
    
    return results
