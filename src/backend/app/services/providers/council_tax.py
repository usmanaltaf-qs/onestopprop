"""
Council tax information service.
Council tax rates are set by local authorities.
This service provides information based on postcode.
"""
import asyncio
import random
from typing import List, Dict, Any


# Sample council tax bands and typical amounts
# Band D is the reference band
COUNCIL_TAX_BANDS = {
    "A": {"multiplier": 6/9, "property_value": "Up to £40,000"},
    "B": {"multiplier": 7/9, "property_value": "£40,001 - £52,000"},
    "C": {"multiplier": 8/9, "property_value": "£52,001 - £68,000"},
    "D": {"multiplier": 1, "property_value": "£68,001 - £88,000"},
    "E": {"multiplier": 11/9, "property_value": "£88,001 - £120,000"},
    "F": {"multiplier": 13/9, "property_value": "£120,001 - £160,000"},
    "G": {"multiplier": 15/9, "property_value": "£160,001 - £320,000"},
    "H": {"multiplier": 2, "property_value": "Over £320,000"},
}


async def search_providers(postcode: str) -> List[Dict[str, Any]]:
    """
    Get council tax information for the given postcode.
    Council tax is not a utility that can be switched - it's a local tax.
    This provides informational data about likely costs.
    """
    # Simulate API latency
    await asyncio.sleep(random.uniform(0.3, 0.8))
    
    # Generate a typical Band D rate (£1500-2500/year)
    band_d_annual = random.randint(1600, 2200)
    
    # Pick a random band for demo
    band = random.choice(["B", "C", "D", "E"])
    band_info = COUNCIL_TAX_BANDS[band]
    
    annual_cost = round(band_d_annual * band_info["multiplier"], 2)
    monthly_cost = round(annual_cost / 12, 2)
    
    result = {
        "provider_name": "Your Local Council",
        "logo_url": "https://logo.clearbit.com/gov.uk",
        "product_name": f"Council Tax Band {band}",
        "monthly_cost_gbp": monthly_cost,
        "annual_cost_gbp": annual_cost,
        "features": [
            "Statutory local tax - cannot be switched",
            "10-month payment option available",
            "Single person discount (25%) may apply",
            "Various exemptions and reductions available"
        ],
        "url": "https://www.gov.uk/council-tax",
        "best_deal": True,  # Only option
        "extra": {
            "band": band,
            "property_value_range": band_info["property_value"],
            "band_d_equivalent": f"£{band_d_annual}",
            "payment_options": "Monthly (10 or 12 months), Annual",
            "discounts": [
                "25% single person discount",
                "Students exempt",
                "Disabled band reduction",
                "Low income support"
            ],
            "note": "Council tax rates vary by local authority. Check your council's website for exact rates."
        }
    }
    
    return [result]
