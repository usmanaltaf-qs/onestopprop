"""
Water provider search service.
UK water is a regional monopoly - there's only one supplier per area.
This service identifies the regional supplier.
"""
import asyncio
import random
from typing import List, Dict, Any


# UK water companies by postcode prefix
WATER_COMPANIES = {
    # England
    "B": {"name": "Severn Trent Water", "region": "West Midlands"},
    "BA": {"name": "Wessex Water", "region": "Somerset"},
    "BB": {"name": "United Utilities", "region": "North West"},
    "BD": {"name": "Yorkshire Water", "region": "Yorkshire"},
    "BH": {"name": "Wessex Water", "region": "Dorset"},
    "BL": {"name": "United Utilities", "region": "North West"},
    "BN": {"name": "Southern Water", "region": "Sussex"},
    "BR": {"name": "Thames Water", "region": "London"},
    "BS": {"name": "Bristol Water / Wessex Water", "region": "Bristol"},
    "CA": {"name": "United Utilities", "region": "Cumbria"},
    "CB": {"name": "Cambridge Water / Anglian Water", "region": "Cambridgeshire"},
    "CF": {"name": "Dŵr Cymru Welsh Water", "region": "Wales"},
    "CH": {"name": "United Utilities / Dee Valley Water", "region": "Cheshire"},
    "CM": {"name": "Affinity Water / Anglian Water", "region": "Essex"},
    "CO": {"name": "Anglian Water", "region": "Essex"},
    "CR": {"name": "Thames Water / Sutton & East Surrey Water", "region": "Surrey"},
    "CT": {"name": "Southern Water / South East Water", "region": "Kent"},
    "CV": {"name": "Severn Trent Water", "region": "Coventry"},
    "DA": {"name": "Thames Water", "region": "Kent"},
    "DE": {"name": "Severn Trent Water", "region": "Derbyshire"},
    "DH": {"name": "Northumbrian Water", "region": "Durham"},
    "DL": {"name": "Northumbrian Water", "region": "Darlington"},
    "DN": {"name": "Anglian Water / Yorkshire Water", "region": "Doncaster"},
    "DT": {"name": "Wessex Water", "region": "Dorset"},
    "E": {"name": "Thames Water", "region": "East London"},
    "EC": {"name": "Thames Water", "region": "Central London"},
    "EN": {"name": "Thames Water / Affinity Water", "region": "Enfield"},
    "EX": {"name": "South West Water", "region": "Devon"},
    "GL": {"name": "Severn Trent Water", "region": "Gloucestershire"},
    "GU": {"name": "Thames Water / South East Water", "region": "Surrey"},
    "HA": {"name": "Thames Water / Affinity Water", "region": "Harrow"},
    "HD": {"name": "Yorkshire Water", "region": "Huddersfield"},
    "HG": {"name": "Yorkshire Water", "region": "Harrogate"},
    "HP": {"name": "Affinity Water / Thames Water", "region": "Buckinghamshire"},
    "HU": {"name": "Yorkshire Water", "region": "Hull"},
    "IG": {"name": "Thames Water", "region": "Ilford"},
    "IP": {"name": "Anglian Water", "region": "Ipswich"},
    "KT": {"name": "Thames Water / Sutton & East Surrey", "region": "Kingston"},
    "L": {"name": "United Utilities", "region": "Liverpool"},
    "LA": {"name": "United Utilities", "region": "Lancashire"},
    "LE": {"name": "Severn Trent Water", "region": "Leicester"},
    "LL": {"name": "Dŵr Cymru Welsh Water / Hafren Dyfrdwy", "region": "Wales"},
    "LN": {"name": "Anglian Water", "region": "Lincoln"},
    "LS": {"name": "Yorkshire Water", "region": "Leeds"},
    "LU": {"name": "Affinity Water / Anglian Water", "region": "Luton"},
    "M": {"name": "United Utilities", "region": "Manchester"},
    "ME": {"name": "Southern Water / South East Water", "region": "Medway"},
    "MK": {"name": "Anglian Water", "region": "Milton Keynes"},
    "N": {"name": "Thames Water", "region": "North London"},
    "NE": {"name": "Northumbrian Water", "region": "Newcastle"},
    "NG": {"name": "Severn Trent Water", "region": "Nottingham"},
    "NN": {"name": "Anglian Water", "region": "Northampton"},
    "NP": {"name": "Dŵr Cymru Welsh Water", "region": "Wales"},
    "NR": {"name": "Anglian Water", "region": "Norwich"},
    "NW": {"name": "Thames Water", "region": "North West London"},
    "OL": {"name": "United Utilities", "region": "Oldham"},
    "OX": {"name": "Thames Water", "region": "Oxford"},
    "PE": {"name": "Anglian Water", "region": "Peterborough"},
    "PL": {"name": "South West Water", "region": "Plymouth"},
    "PO": {"name": "Portsmouth Water / Southern Water", "region": "Portsmouth"},
    "PR": {"name": "United Utilities", "region": "Preston"},
    "RG": {"name": "Thames Water / South East Water", "region": "Reading"},
    "RH": {"name": "Sutton & East Surrey Water / Southern Water", "region": "Redhill"},
    "RM": {"name": "Thames Water", "region": "Romford"},
    "S": {"name": "Yorkshire Water", "region": "Sheffield"},
    "SA": {"name": "Dŵr Cymru Welsh Water", "region": "Swansea"},
    "SE": {"name": "Thames Water", "region": "South East London"},
    "SG": {"name": "Affinity Water / Anglian Water", "region": "Stevenage"},
    "SK": {"name": "United Utilities", "region": "Stockport"},
    "SL": {"name": "Thames Water / Affinity Water", "region": "Slough"},
    "SM": {"name": "Thames Water / Sutton & East Surrey", "region": "Sutton"},
    "SN": {"name": "Thames Water / Wessex Water", "region": "Swindon"},
    "SO": {"name": "Southern Water / Portsmouth Water", "region": "Southampton"},
    "SP": {"name": "Wessex Water / Bournemouth Water", "region": "Salisbury"},
    "SR": {"name": "Northumbrian Water", "region": "Sunderland"},
    "SS": {"name": "Essex & Suffolk Water / Anglian Water", "region": "Southend"},
    "ST": {"name": "Severn Trent Water", "region": "Stoke"},
    "SW": {"name": "Thames Water", "region": "South West London"},
    "TA": {"name": "Wessex Water / Bristol Water", "region": "Taunton"},
    "TF": {"name": "Severn Trent Water", "region": "Telford"},
    "TN": {"name": "South East Water / Southern Water", "region": "Tunbridge Wells"},
    "TQ": {"name": "South West Water", "region": "Torquay"},
    "TR": {"name": "South West Water", "region": "Truro"},
    "TS": {"name": "Northumbrian Water", "region": "Teesside"},
    "TW": {"name": "Thames Water", "region": "Twickenham"},
    "UB": {"name": "Thames Water / Affinity Water", "region": "Uxbridge"},
    "W": {"name": "Thames Water", "region": "West London"},
    "WA": {"name": "United Utilities", "region": "Warrington"},
    "WC": {"name": "Thames Water", "region": "Central London"},
    "WD": {"name": "Affinity Water", "region": "Watford"},
    "WF": {"name": "Yorkshire Water", "region": "Wakefield"},
    "WN": {"name": "United Utilities", "region": "Wigan"},
    "WR": {"name": "Severn Trent Water", "region": "Worcester"},
    "WS": {"name": "South Staffs Water / Severn Trent", "region": "Walsall"},
    "WV": {"name": "South Staffs Water / Severn Trent", "region": "Wolverhampton"},
    "YO": {"name": "Yorkshire Water", "region": "York"},
}

# Default water company info
DEFAULT_WATER_COMPANY = {"name": "Your Local Water Company", "region": "Your Region"}


def get_water_company(postcode: str) -> Dict[str, str]:
    """Get the water company for a given postcode"""
    area = postcode.strip().split()[0].upper() if postcode else ""
    
    # Try full area first, then prefix
    if area in WATER_COMPANIES:
        return WATER_COMPANIES[area]
    
    # Try first two letters
    prefix2 = area[:2] if len(area) >= 2 else area
    if prefix2 in WATER_COMPANIES:
        return WATER_COMPANIES[prefix2]
    
    # Try first letter
    prefix1 = area[0] if area else ""
    if prefix1 in WATER_COMPANIES:
        return WATER_COMPANIES[prefix1]
    
    return DEFAULT_WATER_COMPANY


async def search_providers(postcode: str) -> List[Dict[str, Any]]:
    """
    Get water provider for the given postcode.
    Unlike other utilities, water is not competitive in the UK -
    you must use your regional provider.
    """
    # Simulate API latency
    await asyncio.sleep(random.uniform(0.3, 0.8))
    
    company = get_water_company(postcode)
    
    # Typical UK water bill is £30-50/month
    monthly_cost = round(random.uniform(32, 48), 2)
    annual_cost = round(monthly_cost * 12, 2)
    
    result = {
        "provider_name": company["name"],
        "logo_url": f"https://logo.clearbit.com/{company['name'].lower().replace(' ', '').replace('&', '').replace('ŵ', 'w')}.co.uk",
        "product_name": "Standard Metered Charges",
        "monthly_cost_gbp": monthly_cost,
        "annual_cost_gbp": annual_cost,
        "features": [
            "Regional monopoly - no switching available",
            "Metered or unmetered options",
            "Payment plans available",
            "WaterSure tariff if eligible"
        ],
        "url": f"https://www.{company['name'].lower().replace(' ', '').replace('&', '').replace('ŵ', 'w')}.co.uk",
        "best_deal": True,  # Only option
        "extra": {
            "region": company["region"],
            "billing_type": random.choice(["Metered", "Unmetered (Rateable Value)"]),
            "note": "Water supply is a regional monopoly in the UK. You cannot switch water suppliers, but you can request a water meter to potentially save money.",
        }
    }
    
    return [result]
