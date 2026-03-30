"""
Celery task for checking contract expiry reminders.
Runs daily to send email reminders for expiring contracts.
"""
import asyncio
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Optional

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.tasks.celery_app import celery_app
from app.database import async_session_maker
from app.models import User, Contract, ReminderLog
from app.services.email import send_reminder_email
from app.services import agent
from app.config import settings


async def get_contracts_needing_reminders(
    session: AsyncSession,
    days_before: list[int] = [7, 14, 30]
) -> list[tuple[User, Contract]]:
    """
    Find contracts that need reminder emails.
    
    Args:
        days_before: List of days before expiry to send reminders (e.g., 7, 14, 30)
    
    Returns:
        List of (user, contract) tuples needing reminders
    """
    results = []
    today = datetime.utcnow().date()
    
    for days in days_before:
        target_date = today + timedelta(days=days)
        
        # Find contracts expiring on target_date with reminders enabled
        stmt = (
            select(User, Contract)
            .join(Contract, User.id == Contract.user_id)
            .where(
                and_(
                    Contract.end_date == target_date,
                    Contract.reminder_enabled == True,
                    Contract.snoozed_until.is_(None) | (Contract.snoozed_until <= today)
                )
            )
        )
        
        result = await session.execute(stmt)
        contracts = result.all()
        results.extend(contracts)
    
    return results


async def should_send_reminder(
    session: AsyncSession,
    contract_id: int,
    reminder_days: int
) -> bool:
    """
    Check if we should send a reminder (avoid duplicates).
    """
    today = datetime.utcnow().date()
    
    stmt = (
        select(ReminderLog)
        .where(
            and_(
                ReminderLog.contract_id == contract_id,
                ReminderLog.sent_at >= datetime.combine(today, datetime.min.time())
            )
        )
    )
    
    result = await session.execute(stmt)
    existing = result.scalar_one_or_none()
    
    return existing is None


async def log_reminder_sent(
    session: AsyncSession,
    contract_id: int,
    days_before_expiry: int,
    email_status: str
) -> None:
    """Log that a reminder was sent."""
    log = ReminderLog(
        contract_id=contract_id,
        days_before_expiry=days_before_expiry,
        email_status=email_status
    )
    session.add(log)
    await session.commit()


async def get_best_deal_for_service(
    postcode: str,
    service: str
) -> Optional[dict]:
    """
    Search for the best deal for a service.
    Returns the cheapest provider found.
    """
    try:
        results = await agent.run_provider_search(postcode, categories=[service])
        providers = results.get(service, [])
        
        if providers:
            # Find cheapest
            cheapest = min(
                providers,
                key=lambda p: p.get("monthly_cost_gbp") or float('inf')
            )
            return cheapest
    except Exception as e:
        print(f"Error searching for best deal: {e}")
    
    return None


async def process_contract_reminder(
    session: AsyncSession,
    user: User,
    contract: Contract
) -> bool:
    """
    Process a single contract reminder.
    Returns True if email was sent successfully.
    """
    today = datetime.utcnow().date()
    days_until_expiry = (contract.end_date - today).days
    
    # Check if we already sent a reminder today
    if not await should_send_reminder(session, contract.id, days_until_expiry):
        return False
    
    # Try to find a better deal
    best_deal = await get_best_deal_for_service(user.postcode, contract.service)
    
    # Prepare email data
    best_provider = "Unknown"
    best_cost = contract.monthly_cost or Decimal("0")
    annual_saving = Decimal("0")
    
    if best_deal:
        best_provider = best_deal.get("provider_name", "Unknown")
        best_cost = Decimal(str(best_deal.get("monthly_cost_gbp", 0)))
        if contract.monthly_cost and best_cost < contract.monthly_cost:
            annual_saving = (contract.monthly_cost - best_cost) * 12
    
    # Build URLs
    service_url = f"{settings.frontend_url}/services/{contract.service}"
    snooze_url = f"{settings.frontend_url}/api/reminders/{contract.id}/snooze?days=7"
    
    # Send email
    email_sent = await send_reminder_email(
        to_email=user.email,
        user_name=user.name,
        service=contract.service,
        current_provider=contract.provider_name,
        current_cost=contract.monthly_cost or Decimal("0"),
        best_provider=best_provider,
        best_cost=best_cost,
        annual_saving=annual_saving,
        days_until_expiry=days_until_expiry,
        service_url=service_url,
        snooze_url=snooze_url
    )
    
    # Log the reminder
    await log_reminder_sent(
        session,
        contract.id,
        days_until_expiry,
        "sent" if email_sent else "failed"
    )
    
    return email_sent


async def check_reminders_async() -> dict:
    """
    Main async function to check all reminders.
    """
    stats = {
        "contracts_checked": 0,
        "emails_sent": 0,
        "emails_failed": 0,
    }
    
    async with async_session_maker() as session:
        # Get contracts needing reminders (7, 14, 30 days before expiry)
        contracts = await get_contracts_needing_reminders(
            session,
            days_before=[7, 14, 30]
        )
        
        stats["contracts_checked"] = len(contracts)
        
        for user, contract in contracts:
            try:
                success = await process_contract_reminder(session, user, contract)
                if success:
                    stats["emails_sent"] += 1
                else:
                    stats["emails_failed"] += 1
            except Exception as e:
                print(f"Error processing reminder for contract {contract.id}: {e}")
                stats["emails_failed"] += 1
    
    return stats


@celery_app.task(name="app.tasks.reminder_checker.check_all_reminders")
def check_all_reminders() -> dict:
    """
    Celery task to check all contract reminders.
    Runs daily via celery beat.
    """
    # Run the async function in an event loop
    loop = asyncio.get_event_loop()
    if loop.is_running():
        # If already in an async context, create a new loop
        import concurrent.futures
        with concurrent.futures.ThreadPoolExecutor() as executor:
            future = executor.submit(asyncio.run, check_reminders_async())
            return future.result()
    else:
        return loop.run_until_complete(check_reminders_async())


@celery_app.task(name="app.tasks.reminder_checker.send_test_reminder")
def send_test_reminder(user_id: int, contract_id: int) -> dict:
    """
    Send a test reminder for a specific contract.
    Useful for testing and manual triggers.
    """
    async def _send_test():
        async with async_session_maker() as session:
            user = await session.get(User, user_id)
            contract = await session.get(Contract, contract_id)
            
            if not user or not contract:
                return {"error": "User or contract not found"}
            
            success = await process_contract_reminder(session, user, contract)
            return {"success": success}
    
    return asyncio.run(_send_test())
