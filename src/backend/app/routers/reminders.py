from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from uuid import UUID
from datetime import datetime, timedelta

from app.database import get_db
from app.models.user import User
from app.models.contract import Contract
from app.models.reminder import ReminderLog
from app.routers.auth import get_current_user
from app.schemas.reminder import (
    ReminderLogResponse, ReminderSettingResponse, ReminderSettingsUpdate,
    ReminderSnoozeRequest, SentRemindersListResponse
)

router = APIRouter()


@router.get("", response_model=List[ReminderSettingResponse])
async def get_reminders(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get reminder settings for all user contracts"""
    result = await db.execute(
        select(Contract)
        .where(Contract.user_id == current_user.id)
        .order_by(Contract.end_date.asc())
    )
    contracts = result.scalars().all()
    
    reminders = []
    for contract in contracts:
        # Get the most recent reminder for this contract
        reminder_result = await db.execute(
            select(ReminderLog)
            .where(ReminderLog.contract_id == contract.id)
            .order_by(ReminderLog.sent_at.desc())
            .limit(1)
        )
        last_reminder = reminder_result.scalar_one_or_none()
        
        # Calculate next send date
        next_send = None
        if contract.reminder_enabled:
            days_before = contract.reminder_days_before
            next_send = contract.end_date - timedelta(days=days_before)
            if last_reminder and last_reminder.snoozed_until:
                next_send = max(next_send, last_reminder.snoozed_until.date())
        
        reminders.append(ReminderSettingResponse(
            id=contract.id,
            contract_id=contract.id,
            category=contract.service,
            provider_name=contract.provider_name,
            enabled=contract.reminder_enabled,
            lead_days=contract.reminder_days_before,
            last_sent_at=last_reminder.sent_at if last_reminder else None,
            next_send_at=datetime.combine(next_send, datetime.min.time()) if next_send else None,
        ))
    
    return reminders


@router.patch("/{contract_id}", response_model=ReminderSettingResponse)
async def update_reminder(
    contract_id: UUID,
    settings: ReminderSettingsUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update reminder settings for a contract"""
    result = await db.execute(
        select(Contract)
        .where(Contract.id == contract_id)
        .where(Contract.user_id == current_user.id)
    )
    contract = result.scalar_one_or_none()
    
    if not contract:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contract not found"
        )
    
    if settings.enabled is not None:
        contract.reminder_enabled = settings.enabled
    if settings.lead_days is not None:
        contract.reminder_days_before = settings.lead_days
    
    await db.commit()
    await db.refresh(contract)
    
    # Calculate next send date
    next_send = None
    if contract.reminder_enabled:
        next_send = contract.end_date - timedelta(days=contract.reminder_days_before)
    
    return ReminderSettingResponse(
        id=contract.id,
        contract_id=contract.id,
        category=contract.service,
        provider_name=contract.provider_name,
        enabled=contract.reminder_enabled,
        lead_days=contract.reminder_days_before,
        last_sent_at=None,
        next_send_at=datetime.combine(next_send, datetime.min.time()) if next_send else None,
    )


@router.get("/sent", response_model=SentRemindersListResponse)
async def get_sent_reminders(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all sent reminders for the user"""
    # Get all contracts for user
    contracts_result = await db.execute(
        select(Contract).where(Contract.user_id == current_user.id)
    )
    contracts = contracts_result.scalars().all()
    contract_ids = [c.id for c in contracts]
    contract_map = {c.id: c for c in contracts}
    
    if not contract_ids:
        return SentRemindersListResponse(reminders=[], total=0)
    
    # Get reminders for these contracts
    result = await db.execute(
        select(ReminderLog)
        .where(ReminderLog.contract_id.in_(contract_ids))
        .order_by(ReminderLog.sent_at.desc())
        .limit(50)
    )
    reminders = result.scalars().all()
    
    response_list = []
    for r in reminders:
        contract = contract_map.get(r.contract_id)
        response_list.append(ReminderLogResponse(
            id=r.id,
            contract_id=r.contract_id,
            sent_at=r.sent_at,
            best_alternative_provider=r.best_alternative_provider,
            potential_saving_gbp=r.potential_saving_gbp,
            snoozed_until=r.snoozed_until,
            action_taken=r.action_taken,
            service_name=contract.service if contract else None,
            provider_mentioned=r.best_alternative_provider,
        ))
    
    return SentRemindersListResponse(reminders=response_list, total=len(response_list))


@router.post("/{reminder_id}/snooze")
async def snooze_reminder(
    reminder_id: UUID,
    snooze_data: ReminderSnoozeRequest = ReminderSnoozeRequest(),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Snooze a reminder for a specified number of days"""
    # Find the reminder
    result = await db.execute(
        select(ReminderLog).where(ReminderLog.id == reminder_id)
    )
    reminder = result.scalar_one_or_none()
    
    if not reminder:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reminder not found"
        )
    
    # Verify the reminder belongs to the user
    contract_result = await db.execute(
        select(Contract)
        .where(Contract.id == reminder.contract_id)
        .where(Contract.user_id == current_user.id)
    )
    contract = contract_result.scalar_one_or_none()
    
    if not contract:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to modify this reminder"
        )
    
    # Snooze the reminder
    reminder.snoozed_until = datetime.utcnow() + timedelta(days=snooze_data.days)
    reminder.action_taken = "snoozed"
    
    await db.commit()
    
    return {
        "message": f"Reminder snoozed for {snooze_data.days} days",
        "snoozed_until": reminder.snoozed_until.isoformat()
    }


@router.patch("/settings")
async def update_bulk_reminder_settings(
    settings: dict,  # category -> ReminderSettingsUpdate
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Bulk update reminder settings by service category"""
    result = await db.execute(
        select(Contract).where(Contract.user_id == current_user.id)
    )
    contracts = result.scalars().all()
    
    updated = 0
    for contract in contracts:
        if contract.service in settings:
            setting = settings[contract.service]
            if "enabled" in setting:
                contract.reminder_enabled = setting["enabled"]
            if "lead_days" in setting:
                contract.reminder_days_before = setting["lead_days"]
            updated += 1
    
    await db.commit()
    
    return {"message": f"Updated {updated} contract reminder settings"}
