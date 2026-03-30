from pydantic import BaseModel, Field
from typing import Optional, List
from decimal import Decimal
from datetime import datetime
from uuid import UUID


class ReminderLogResponse(BaseModel):
    id: UUID
    contract_id: UUID
    sent_at: datetime
    best_alternative_provider: Optional[str]
    potential_saving_gbp: Optional[Decimal]
    snoozed_until: Optional[datetime]
    action_taken: Optional[str]
    
    # Additional fields from contract join
    service_name: Optional[str] = None
    provider_mentioned: Optional[str] = None

    class Config:
        from_attributes = True


class ReminderSettingResponse(BaseModel):
    id: UUID
    contract_id: UUID
    category: str
    provider_name: str
    enabled: bool
    lead_days: int
    last_sent_at: Optional[datetime]
    next_send_at: Optional[datetime]

    class Config:
        from_attributes = True


class ReminderSettingsUpdate(BaseModel):
    enabled: Optional[bool] = None
    lead_days: Optional[int] = Field(None, ge=1, le=365)


class ReminderSnoozeRequest(BaseModel):
    days: int = Field(default=30, ge=1, le=365)


class SentRemindersListResponse(BaseModel):
    reminders: List[ReminderLogResponse]
    total: int
