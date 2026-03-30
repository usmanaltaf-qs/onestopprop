import uuid
from datetime import datetime, date
from decimal import Decimal
from enum import Enum
from sqlalchemy import String, Boolean, DateTime, Date, Integer, Numeric, ForeignKey, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class ServiceType(str, Enum):
    GAS = "gas"
    ELECTRICITY = "electricity"
    BROADBAND = "broadband"
    MORTGAGE = "mortgage"
    HOME_INSURANCE = "home_insurance"
    WATER = "water"
    COUNCIL_TAX = "council_tax"
    BOILER_COVER = "boiler_cover"
    REMOVALS = "removals"


class ContractStatus(str, Enum):
    ACTIVE = "active"
    EXPIRING_SOON = "expiring_soon"
    EXPIRED = "expired"


class Contract(Base):
    __tablename__ = "contracts"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    service: Mapped[str] = mapped_column(String(50), nullable=False)
    provider_name: Mapped[str] = mapped_column(String(255), nullable=False)
    provider_logo: Mapped[str] = mapped_column(String(500), nullable=True)
    monthly_cost_gbp: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    annual_cost_gbp: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=True)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    contract_length_months: Mapped[int] = mapped_column(Integer, nullable=True)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    postcode: Mapped[str] = mapped_column(String(10), nullable=True)
    status: Mapped[str] = mapped_column(
        String(20), default=ContractStatus.ACTIVE.value, nullable=False
    )
    reminder_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    reminder_days_before: Mapped[int] = mapped_column(Integer, default=60)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    # Relationships
    user = relationship("User", back_populates="contracts")
    reminders = relationship("ReminderLog", back_populates="contract", cascade="all, delete-orphan")

    @property
    def days_until_expiry(self) -> int:
        """Calculate days until contract expires"""
        today = date.today()
        delta = self.end_date - today
        return delta.days

    def update_status(self) -> None:
        """Update status based on days until expiry"""
        days = self.days_until_expiry
        if days <= 0:
            self.status = ContractStatus.EXPIRED.value
        elif days <= self.reminder_days_before:
            self.status = ContractStatus.EXPIRING_SOON.value
        else:
            self.status = ContractStatus.ACTIVE.value

    def __repr__(self) -> str:
        return f"<Contract {self.provider_name} ({self.service})>"
