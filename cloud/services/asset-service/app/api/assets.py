"""
Asset API Router

Provides endpoints for managing industrial assets.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional
from datetime import datetime
from uuid import UUID

from app.schemas.asset import (
    AssetCreate,
    AssetUpdate,
    AssetResponse,
    AssetListResponse,
    AssetHealthResponse,
)
from app.services.asset_service import AssetService
from app.db import get_db

router = APIRouter()


@router.post(
    "/",
    summary="Create Asset",
    response_model=AssetResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_asset(
    asset: AssetCreate,
    db=Depends(get_db)
) -> AssetResponse:
    """
    Create a new industrial asset.
    
    Args:
        asset: Asset creation data
        db: Database session
        
    Returns:
        AssetResponse: Created asset information
    """
    service = AssetService(db)
    return await service.create_asset(asset)


@router.get(
    "/",
    summary="List Assets",
    response_model=AssetListResponse
)
async def list_assets(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(100, ge=1, le=1000, description="Items per page"),
    type: Optional[str] = Query(None, description="Filter by asset type"),
    status: Optional[str] = Query(None, description="Filter by status"),
    location: Optional[str] = Query(None, description="Filter by location"),
    db=Depends(get_db)
) -> AssetListResponse:
    """
    List all industrial assets with filtering and pagination.
    
    Args:
        page: Page number (default: 1)
        limit: Items per page (default: 100, max: 1000)
        type: Filter by asset type
        status: Filter by status
        location: Filter by location
        db: Database session
        
    Returns:
        AssetListResponse: Paginated list of assets
    """
    service = AssetService(db)
    return await service.list_assets(
        page=page,
        limit=limit,
        asset_type=type,
        status=status,
        location=location
    )


@router.get(
    "/{asset_id}",
    summary="Get Asset",
    response_model=AssetResponse
)
async def get_asset(
    asset_id: UUID,
    db=Depends(get_db)
) -> AssetResponse:
    """
    Get details of a specific asset.
    
    Args:
        asset_id: Asset UUID
        db: Database session
        
    Returns:
        AssetResponse: Asset details
        
    Raises:
        HTTPException: 404 if asset not found
    """
    service = AssetService(db)
    asset = await service.get_asset(asset_id)
    if not asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Asset with ID {asset_id} not found"
        )
    return asset


@router.put(
    "/{asset_id}",
    summary="Update Asset",
    response_model=AssetResponse
)
async def update_asset(
    asset_id: UUID,
    asset: AssetUpdate,
    db=Depends(get_db)
) -> AssetResponse:
    """
    Update an existing industrial asset.
    
    Args:
        asset_id: Asset UUID
        asset: Asset update data
        db: Database session
        
    Returns:
        AssetResponse: Updated asset information
        
    Raises:
        HTTPException: 404 if asset not found
    """
    service = AssetService(db)
    updated_asset = await service.update_asset(asset_id, asset)
    if not updated_asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Asset with ID {asset_id} not found"
        )
    return updated_asset


@router.delete(
    "/{asset_id}",
    summary="Delete Asset",
    status_code=status.HTTP_204_NO_CONTENT
)
async def delete_asset(
    asset_id: UUID,
    db=Depends(get_db)
) -> None:
    """
    Delete an industrial asset.
    
    Args:
        asset_id: Asset UUID
        db: Database session
        
    Raises:
        HTTPException: 404 if asset not found
    """
    service = AssetService(db)
    deleted = await service.delete_asset(asset_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Asset with ID {asset_id} not found"
        )


@router.get(
    "/{asset_id}/health",
    summary="Get Asset Health",
    response_model=AssetHealthResponse
)
async def get_asset_health(
    asset_id: UUID,
    db=Depends(get_db)
) -> AssetHealthResponse:
    """
    Get health status of a specific asset.
    
    Args:
        asset_id: Asset UUID
        db: Database session
        
    Returns:
        AssetHealthResponse: Asset health information
        
    Raises:
        HTTPException: 404 if asset not found
    """
    service = AssetService(db)
    health = await service.get_asset_health(asset_id)
    if not health:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Asset with ID {asset_id} not found"
        )
    return health


@router.get(
    "/{asset_id}/metrics",
    summary="Get Asset Metrics",
)
async def get_asset_metrics(
    asset_id: UUID,
    start_time: datetime = Query(..., description="Start time for metrics"),
    end_time: datetime = Query(..., description="End time for metrics"),
    metric: Optional[str] = Query(None, description="Specific metric to query"),
    db=Depends(get_db)
) -> List[dict]:
    """
    Get time-series metrics for a specific asset.
    
    Args:
        asset_id: Asset UUID
        start_time: Start time for metrics query
        end_time: End time for metrics query
        metric: Specific metric to query (optional)
        db: Database session
        
    Returns:
        List[dict]: Time-series metric data
        
    Raises:
        HTTPException: 404 if asset not found
    """
    service = AssetService(db)
    metrics = await service.get_asset_metrics(
        asset_id=asset_id,
        start_time=start_time,
        end_time=end_time,
        metric=metric
    )
    if not metrics:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Asset with ID {asset_id} not found or no metrics available"
        )
    return metrics
