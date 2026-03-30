from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from uuid import UUID
from datetime import date
from dateutil.relativedelta import relativedelta

from app.database import get_db
from app.models.user import User
from app.models.contract import Contract
from app.routers.auth import get_current_user
from app.schemas.contract import (
    ContractCreate, ContractUpdate, ContractResponse, ContractListResponse
)

router = APIRouter()


@router.get("", response_model=ContractListResponse)
async def get_contracts(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all contracts for the current user"""
    result = await db.execute(
        select(Contract)
        .where(Contract.user_id == current_user.id)
        .order_by(Contract.end_date.asc())
    )
    contracts = result.scalars().all()
    
    # Update statuses
    for contract in contracts:
        contract.update_status()
    
    await db.commit()
    
    return ContractListResponse(
        contracts=[ContractResponse.model_validate(c) for c in contracts],
        total=len(contracts)
    )


@router.post("", response_model=ContractResponse, status_code=status.HTTP_201_CREATED)
async def create_contract(
    contract_data: ContractCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new contract from a selected provider"""
    # Set defaults
    start = contract_data.start_date or date.today()
    length = contract_data.contract_length_months or 12
    
    if contract_data.end_date:
        end = contract_data.end_date
    else:
        end = start + relativedelta(months=length)
    
    # Determine monthly cost
    monthly = contract_data.monthly_cost_gbp
    annual = contract_data.annual_cost_gbp
    
    if monthly is None and annual:
        monthly = annual / 12
    elif monthly is None:
        monthly = 0  # Default fallback
    
    if annual is None and monthly:
        annual = monthly * 12
    
    new_contract = Contract(
        user_id=current_user.id,
        service=contract_data.category,
        provider_name=contract_data.provider_name or "Unknown Provider",
        provider_logo=contract_data.provider_logo,
        monthly_cost_gbp=monthly,
        annual_cost_gbp=annual,
        start_date=start,
        contract_length_months=length,
        end_date=end,
        postcode=contract_data.postcode,
        reminder_enabled=True,
        reminder_days_before=60,
    )
    
    new_contract.update_status()
    
    db.add(new_contract)
    await db.commit()
    await db.refresh(new_contract)
    
    return ContractResponse.model_validate(new_contract)


@router.get("/{contract_id}", response_model=ContractResponse)
async def get_contract(
    contract_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific contract"""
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
    
    contract.update_status()
    await db.commit()
    
    return ContractResponse.model_validate(contract)


@router.patch("/{contract_id}", response_model=ContractResponse)
async def update_contract(
    contract_id: UUID,
    contract_data: ContractUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update contract reminder settings"""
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
    
    if contract_data.reminder_enabled is not None:
        contract.reminder_enabled = contract_data.reminder_enabled
    if contract_data.reminder_days_before is not None:
        contract.reminder_days_before = contract_data.reminder_days_before
    
    contract.update_status()
    
    await db.commit()
    await db.refresh(contract)
    
    return ContractResponse.model_validate(contract)


@router.delete("/{contract_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_contract(
    contract_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a contract"""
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
    
    await db.delete(contract)
    await db.commit()
    
    return None
