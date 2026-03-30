from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional
import asyncio
import json
from datetime import datetime

from app.database import get_db
from app.models.user import User
from app.models.search import SearchResult
from app.routers.auth import get_current_user, get_current_user_optional
from app.schemas.search import (
    SearchRequest, SearchResultsResponse, DashboardSummary, ProviderResult
)
from app.services.agent import run_provider_search, run_provider_search_stream
from app.services.postcode import validate_postcode

router = APIRouter()


@router.post("")
async def start_search(
    search_data: SearchRequest,
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    """Start a provider search for the given postcode"""
    # Validate postcode
    is_valid, formatted = validate_postcode(search_data.postcode)
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid UK postcode"
        )
    
    # Run the search
    results = await run_provider_search(formatted)
    
    # Save results if user is authenticated
    if current_user:
        search_result = SearchResult(
            user_id=current_user.id,
            postcode=formatted,
            results_json=results
        )
        db.add(search_result)
        await db.commit()
    
    return {
        "postcode": formatted,
        "timestamp": datetime.utcnow().isoformat(),
        "categories": results
    }


@router.get("/stream")
async def search_stream(
    postcode: str = Query(..., min_length=5, max_length=10),
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    """Stream search progress via Server-Sent Events (SSE)"""
    # Validate postcode
    is_valid, formatted = validate_postcode(postcode)
    if not is_valid:
        async def error_generator():
            error_event = {
                "type": "error",
                "payload": {"message": "Invalid UK postcode"}
            }
            yield f"data: {json.dumps(error_event)}\n\n"
        
        return StreamingResponse(
            error_generator(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",
            }
        )
    
    async def event_generator():
        queue = asyncio.Queue()
        
        # Start the search task
        search_task = asyncio.create_task(
            run_provider_search_stream(formatted, queue)
        )
        
        try:
            while True:
                try:
                    # Wait for events with timeout
                    event = await asyncio.wait_for(queue.get(), timeout=120.0)
                    
                    if event is None:
                        # Search complete
                        break
                    
                    yield f"data: {json.dumps(event)}\n\n"
                    
                    if event.get("type") == "complete":
                        # Save results if user is authenticated
                        if current_user and "payload" in event:
                            search_result = SearchResult(
                                user_id=current_user.id,
                                postcode=formatted,
                                results_json=event["payload"]
                            )
                            db.add(search_result)
                            await db.commit()
                        break
                    
                except asyncio.TimeoutError:
                    # Send keepalive
                    yield f": keepalive\n\n"
                    
        except Exception as e:
            error_event = {"type": "error", "payload": {"message": str(e)}}
            yield f"data: {json.dumps(error_event)}\n\n"
        finally:
            if not search_task.done():
                search_task.cancel()
    
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        }
    )


@router.get("/results", response_model=SearchResultsResponse)
async def get_cached_results(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get the last cached search results for the authenticated user"""
    result = await db.execute(
        select(SearchResult)
        .where(SearchResult.user_id == current_user.id)
        .order_by(SearchResult.searched_at.desc())
        .limit(1)
    )
    search_result = result.scalar_one_or_none()
    
    if not search_result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No search results found. Please perform a search first."
        )
    
    return SearchResultsResponse(
        postcode=search_result.postcode,
        searched_at=search_result.searched_at,
        categories=search_result.results_json
    )


@router.get("/providers/{category}")
async def get_providers_by_category(
    category: str,
    postcode: str = Query(..., min_length=5, max_length=10),
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    """Get providers for a specific category and postcode"""
    # Validate postcode
    is_valid, formatted = validate_postcode(postcode)
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid UK postcode"
        )
    
    # Try to get from cache first
    if current_user:
        result = await db.execute(
            select(SearchResult)
            .where(SearchResult.user_id == current_user.id)
            .where(SearchResult.postcode == formatted)
            .order_by(SearchResult.searched_at.desc())
            .limit(1)
        )
        cached = result.scalar_one_or_none()
        
        if cached and category in cached.results_json:
            return cached.results_json[category]
    
    # Run fresh search for this category
    results = await run_provider_search(formatted, categories=[category])
    
    return results.get(category, [])


@router.get("/dashboard/summary", response_model=DashboardSummary)
async def get_dashboard_summary(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get dashboard summary statistics"""
    from app.models.contract import Contract, ContractStatus
    from decimal import Decimal
    
    # Get all contracts for user
    result = await db.execute(
        select(Contract).where(Contract.user_id == current_user.id)
    )
    contracts = result.scalars().all()
    
    total_spend = Decimal("0")
    potential_savings = Decimal("0")
    active_count = 0
    expiring_count = 0
    by_category = {}
    
    for contract in contracts:
        contract.update_status()
        total_spend += contract.monthly_cost_gbp or Decimal("0")
        
        if contract.status == ContractStatus.ACTIVE.value:
            active_count += 1
        elif contract.status == ContractStatus.EXPIRING_SOON.value:
            expiring_count += 1
        
        # Group by category
        cat = contract.service
        if cat not in by_category:
            by_category[cat] = {"category": cat, "count": 0, "total_spend": Decimal("0")}
        by_category[cat]["count"] += 1
        by_category[cat]["total_spend"] += contract.monthly_cost_gbp or Decimal("0")
    
    # Estimate potential savings (simplified - in reality would compare to best deals)
    potential_savings = total_spend * Decimal("0.15")  # Assume 15% average savings potential
    
    await db.commit()
    
    return DashboardSummary(
        total_monthly_spend=total_spend,
        potential_savings=potential_savings,
        active_contracts=active_count,
        expiring_contracts=expiring_count,
        contracts_by_category=list(by_category.values())
    )
