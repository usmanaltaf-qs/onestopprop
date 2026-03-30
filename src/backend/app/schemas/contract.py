from pydantic import BaseModel, Field
from typing import Optional
from decimal import Decimal
from datetime import date, datetime
from uuid import UUID


class ContractCreate(BaseModel):
    provider_id: str
    category: str
    provider_name: Optional[str] = None
    provider_logo: Optional[str] = None
    monthly_cost_gbp: Optional[Decimal] = None
    annual_cost_gbp: Optional[Decimal] = None
    contract_length_months: Optional[int] = 12
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    postcode: Optional[str] = None


class ContractUpdate(BaseModel):
    reminder_enabled: Optional[bool] = None
    reminder_days_before: Optional[int] = Field(None, ge=1, le=365)


class ContractResponse(BaseModel):
    id: UUID
    user_id: UUID
    service: str
    provider_name: str
    provider_logo: Optional[str]
    monthly_cost_gbp: Decimal
    annual_cost_gbp: Optional[Decimal]
    start_date: date
    contract_length_months: Optional[int]
    end_date: date
    postcode: Optional[str]
    status: str
    reminder_enabled: bool
    reminder_days_before: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ContractListResponse(BaseModel):
    contracts: list[ContractResponse]
    total: int
