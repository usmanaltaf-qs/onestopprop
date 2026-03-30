from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from decimal import Decimal
from datetime import datetime
from enum import Enum


class ServiceCategory(str, Enum):
    GAS = "gas"
    ELECTRICITY = "electricity"
    BROADBAND = "broadband"
    MORTGAGE = "mortgage"
    HOME_INSURANCE = "home_insurance"
    WATER = "water"
    COUNCIL_TAX = "council_tax"
    BOILER_COVER = "boiler_cover"
    REMOVALS = "removals"


class SearchRequest(BaseModel):
    postcode: str = Field(..., min_length=5, max_length=10)


class ProviderResult(BaseModel):
    id: str
    provider_name: str
    logo_url: Optional[str] = None
    monthly_cost_gbp: Optional[Decimal] = None
    annual_cost_gbp: Optional[Decimal] = None
    contract_length_months: Optional[int] = None
    exit_fee_gbp: Optional[Decimal] = None
    rating: Optional[float] = Field(None, ge=0.0, le=5.0)
    review_count: int = 0
    best_deal: bool = False
    green: bool = False
    notes: Optional[str] = None
    apply_url: Optional[str] = None
    specs: Dict[str, Any] = Field(default_factory=dict)
    features: List[str] = Field(default_factory=list)
    data_freshness: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        from_attributes = True


class CategoryResults(BaseModel):
    category: ServiceCategory
    providers: List[ProviderResult]
    status: str = "complete"
    error: Optional[str] = None


class SearchProgress(BaseModel):
    category: ServiceCategory
    status: str  # pending, searching, complete, error
    message: Optional[str] = None
    results_count: Optional[int] = None


class SearchProgressEvent(BaseModel):
    type: str  # progress, complete, error
    payload: Dict[str, Any]


class SearchResultsResponse(BaseModel):
    postcode: str
    searched_at: datetime
    categories: Dict[str, List[ProviderResult]]


class DashboardSummary(BaseModel):
    total_monthly_spend: Decimal
    potential_savings: Decimal
    active_contracts: int
    expiring_contracts: int
    contracts_by_category: List[Dict[str, Any]]
