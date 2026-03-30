import uuid
from datetime import datetime
from decimal import Decimal
from enum import Enum
from sqlalchemy import String, DateTime, Numeric, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class ReminderAction(str, Enum):
    SWITCHED = "switched"
    SNOOZED = "snoozed"
    IGNORED = "ignored"


class ReminderLog(Base):
    __tablename__ = "reminders_log"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    contract_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("contracts.id", ondelete="CASCADE"), nullable=False
    )
    sent_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    best_alternative_provider: Mapped[str] = mapped_column(String(255), nullable=True)
    potential_saving_gbp: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=True)
    snoozed_until: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    action_taken: Mapped[str] = mapped_column(String(20), nullable=True)

    # Relationships
    contract = relationship("Contract", back_populates="reminders")

    def __repr__(self) -> str:
        return f"<ReminderLog {self.id} for contract {self.contract_id}>"
