"""
Mortgage provider search service.
In production, this would integrate with mortgage comparison APIs.
For demo purposes, returns mock data.
"""
import asyncio
import random
from typing import List, Dict, Any


# Mock mortgage providers
PROVIDERS = [
    {
        "name": "Nationwide",
        "logo_url": "https://logo.clearbit.com/nationwide.co.uk",
        "products": [
            {"name": "2 Year Fixed", "rate": (4.5, 5.2), "type": "Fixed"},
            {"name": "5 Year Fixed", "rate": (4.2, 4.9), "type": "Fixed"},
            {"name": "Tracker", "rate": (4.8, 5.5), "type": "Tracker"},
        ],
        "features": ["No arrangement fee option", "Overpayment allowed", "Building society"],
    },
    {
        "name": "HSBC UK",
        "logo_url": "https://logo.clearbit.com/hsbc.co.uk",
        "products": [
            {"name": "Premier 2 Year Fixed", "rate": (4.3, 5.0), "type": "Fixed"},
            {"name": "5 Year Fixed", "rate": (4.1, 4.7), "type": "Fixed"},
        ],
        "features": ["Premier rates available", "Switch and save", "Cashback options"],
    },
    {
        "name": "Halifax",
        "logo_url": "https://logo.clearbit.com/halifax.co.uk",
        "products": [
            {"name": "Homeowner Variable", "rate": (5.5, 6.2), "type": "Variable"},
            {"name": "2 Year Fixed", "rate": (4.4, 5.1), "type": "Fixed"},
            {"name": "5 Year Fixed", "rate": (4.2, 4.8), "type": "Fixed"},
        ],
        "features": ["First-time buyer friendly", "Cashback deals", "Rate switch option"],
    },
    {
        "name": "Barclays",
        "logo_url": "https://logo.clearbit.com/barclays.co.uk",
        "products": [
            {"name": "Great Escape 2 Year", "rate": (4.3, 5.0), "type": "Fixed"},
            {"name": "Green Home", "rate": (4.0, 4.6), "type": "Fixed"},
        ],
        "features": ["No early repayment charges option", "Green mortgage discounts", "Existing customer rates"],
    },
    {
        "name": "NatWest",
        "logo_url": "https://logo.clearbit.com/natwest.com",
        "products": [
            {"name": "2 Year Fixed", "rate": (4.4, 5.1), "type": "Fixed"},
            {"name": "10 Year Fixed", "rate": (4.5, 5.0), "type": "Fixed"},
        ],
        "features": ["Long-term fixes available", "Rate drop promise", "Digital tools"],
    },
    {
        "name": "Santander",
        "logo_url": "https://logo.clearbit.com/santander.co.uk",
        "products": [
            {"name": "2 Year Fixed Fee Saver", "rate": (4.6, 5.3), "type": "Fixed"},
            {"name": "5 Year Fixed", "rate": (4.3, 4.9), "type": "Fixed"},
        ],
        "features": ["Fee saver options", "Loyalty rates", "Flexible overpayments"],
    },
]


async def search_providers(postcode: str) -> List[Dict[str, Any]]:
    """
    Search for mortgage providers and rates.
    """
    # Simulate API latency
    await asyncio.sleep(random.uniform(1.0, 2.5))
    
    results = []
    
    # Assume average property price and LTV for demo
    property_value = random.randint(250000, 450000)
    loan_amount = int(property_value * random.uniform(0.7, 0.9))
    ltv = round((loan_amount / property_value) * 100)
    
    selected_providers = random.sample(PROVIDERS, random.randint(4, len(PROVIDERS)))
    
    for provider in selected_providers:
        product = random.choice(provider["products"])
        rate = round(random.uniform(*product["rate"]), 2)
        
        # Calculate monthly payment (rough estimate)
        monthly_rate = rate / 100 / 12
        term_months = 25 * 12  # 25 year term
        monthly_payment = round(
            loan_amount * (monthly_rate * (1 + monthly_rate)**term_months) / 
            ((1 + monthly_rate)**term_months - 1),
            2
        )
        
        result = {
            "provider_name": provider["name"],
            "logo_url": provider["logo_url"],
            "product_name": product["name"],
            "monthly_cost_gbp": monthly_payment,
            "annual_cost_gbp": round(monthly_payment * 12, 2),
            "features": provider["features"],
            "url": f"https://www.{provider['name'].lower().replace(' ', '')}.co.uk/mortgages",
            "best_deal": False,
            "extra": {
                "interest_rate": f"{rate}%",
                "mortgage_type": product["type"],
                "ltv": f"{ltv}%",
                "loan_amount": f"£{loan_amount:,}",
                "property_value": f"£{property_value:,}",
                "term": "25 years",
                "arrangement_fee": f"£{random.choice([0, 499, 999, 1499])}",
            }
        }
        results.append(result)
    
    return results
