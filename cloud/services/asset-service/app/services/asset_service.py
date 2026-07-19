"""
Asset Service

Business logic for asset management.
"""

from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID

from sqlalchemy import select, and_, or_, func, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models.asset import Asset, AssetHealth, AssetMetric
from app.schemas.asset import (
    AssetCreate,
    AssetUpdate,
    AssetResponse,
    AssetListResponse,
    AssetHealthResponse,
    AssetStatus,
    AssetType,
    AssetHealthStatus,
)


class AssetService:
    """
    Service class for asset operations.
    
    Provides methods for:
    - Creating, reading, updating, deleting assets
    - Managing asset health
    - Querying asset metrics
    """
    
    def __init__(self, db: AsyncSession):
        """
        Initialize the service.
        
        Args:
            db: Async database session
        """
        self.db = db
    
    async def create_asset(self, asset_data: AssetCreate) -> AssetResponse:
        """
        Create a new asset.
        
        Args:
            asset_data: Asset creation data
            
        Returns:
            AssetResponse: Created asset
        """
        # Create asset model
        asset = Asset(
            name=asset_data.name,
            type=asset_data.type,
            location=asset_data.location,
            description=asset_data.description,
            manufacturer=asset_data.manufacturer,
            model=asset_data.model,
            serial_number=asset_data.serial_number,
            status=AssetStatus.ACTIVE,
            tags=asset_data.tags or [],
        )
        
        # Add to database
        self.db.add(asset)
        await self.db.flush()
        await self.db.refresh(asset)
        
        # Return response
        return AssetResponse(**asset.to_dict())
    
    async def get_asset(self, asset_id: UUID) -> Optional[AssetResponse]:
        """
        Get an asset by ID.
        
        Args:
            asset_id: Asset UUID
            
        Returns:
            AssetResponse or None: Asset if found
        """
        result = await self.db.execute(
            select(Asset).where(Asset.id == asset_id)
        )
        asset = result.scalar_one_or_none()
        
        if asset:
            return AssetResponse(**asset.to_dict())
        return None
    
    async def list_assets(
        self,
        page: int = 1,
        limit: int = 100,
        asset_type: Optional[AssetType] = None,
        status: Optional[AssetStatus] = None,
        location: Optional[str] = None,
    ) -> AssetListResponse:
        """
        List assets with filtering and pagination.
        
        Args:
            page: Page number
            limit: Items per page
            asset_type: Filter by type
            status: Filter by status
            location: Filter by location
            
        Returns:
            AssetListResponse: Paginated list of assets
        """
        # Build query
        query = select(Asset)
        
        # Apply filters
        filters = []
        if asset_type:
            filters.append(Asset.type == asset_type)
        if status:
            filters.append(Asset.status == status)
        if location:
            filters.append(Asset.location.ilike(f"%{location}%"))
        
        if filters:
            query = query.where(and_(*filters))
        
        # Count total
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.db.execute(count_query)
        total = total_result.scalar()
        
        # Apply pagination
        offset = (page - 1) * limit
        query = query.order_by(Asset.created_at.desc()).offset(offset).limit(limit)
        
        # Execute query
        result = await self.db.execute(query)
        assets = result.scalars().all()
        
        # Calculate pages
        pages = (total + limit - 1) // limit if total > 0 else 0
        
        # Return response
        return AssetListResponse(
            items=[AssetResponse(**asset.to_dict()) for asset in assets],
            total=total,
            page=page,
            limit=limit,
            pages=pages
        )
    
    async def update_asset(
        self,
        asset_id: UUID,
        asset_data: AssetUpdate
    ) -> Optional[AssetResponse]:
        """
        Update an existing asset.
        
        Args:
            asset_id: Asset UUID
            asset_data: Asset update data
            
        Returns:
            AssetResponse or None: Updated asset if found
        """
        result = await self.db.execute(
            select(Asset).where(Asset.id == asset_id)
        )
        asset = result.scalar_one_or_none()
        
        if not asset:
            return None
        
        # Update fields
        if asset_data.name is not None:
            asset.name = asset_data.name
        if asset_data.type is not None:
            asset.type = asset_data.type
        if asset_data.location is not None:
            asset.location = asset_data.location
        if asset_data.description is not None:
            asset.description = asset_data.description
        if asset_data.manufacturer is not None:
            asset.manufacturer = asset_data.manufacturer
        if asset_data.model is not None:
            asset.model = asset_data.model
        if asset_data.serial_number is not None:
            asset.serial_number = asset_data.serial_number
        if asset_data.status is not None:
            asset.status = asset_data.status
        if asset_data.tags is not None:
            asset.tags = asset_data.tags
        
        asset.updated_at = datetime.utcnow()
        
        await self.db.flush()
        await self.db.refresh(asset)
        
        return AssetResponse(**asset.to_dict())
    
    async def delete_asset(self, asset_id: UUID) -> bool:
        """
        Delete an asset.
        
        Args:
            asset_id: Asset UUID
            
        Returns:
            bool: True if deleted, False if not found
        """
        result = await self.db.execute(
            select(Asset).where(Asset.id == asset_id)
        )
        asset = result.scalar_one_or_none()
        
        if not asset:
            return False
        
        await self.db.delete(asset)
        await self.db.flush()
        
        return True
    
    async def get_asset_health(self, asset_id: UUID) -> Optional[AssetHealthResponse]:
        """
        Get health status of an asset.
        
        Args:
            asset_id: Asset UUID
            
        Returns:
            AssetHealthResponse or None: Health status if found
        """
        # Get latest health record
        result = await self.db.execute(
            select(AssetHealth)
            .where(AssetHealth.asset_id == asset_id)
            .order_by(desc(AssetHealth.timestamp))
            .limit(1)
        )
        health = result.scalar_one_or_none()
        
        if not health:
            # If no health record, create a default one
            asset_result = await self.db.execute(
                select(Asset).where(Asset.id == asset_id)
            )
            asset = asset_result.scalar_one_or_none()
            
            if not asset:
                return None
            
            # Create default health response
            return AssetHealthResponse(
                asset_id=asset_id,
                status=AssetHealthStatus.GOOD,
                score=100.0,
                last_check=datetime.utcnow(),
                metrics={},
                alerts=[],
                recommendations=[]
            )
        
        # Convert to response
        return AssetHealthResponse(
            asset_id=health.asset_id,
            status=health.status,
            score=health.score,
            last_check=health.timestamp,
            metrics=health.metrics or {},
            alerts=health.alerts or [],
            recommendations=health.recommendations or []
        )
    
    async def get_asset_metrics(
        self,
        asset_id: UUID,
        start_time: datetime,
        end_time: datetime,
        metric: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Get time-series metrics for an asset.
        
        Args:
            asset_id: Asset UUID
            start_time: Start time
            end_time: End time
            metric: Specific metric name (optional)
            
        Returns:
            List[Dict]: List of metric data points
        """
        # Build query
        query = select(AssetMetric).where(
            and_(
                AssetMetric.asset_id == asset_id,
                AssetMetric.timestamp >= start_time,
                AssetMetric.timestamp <= end_time
            )
        )
        
        if metric:
            query = query.where(AssetMetric.metric_name == metric)
        
        query = query.order_by(AssetMetric.timestamp.asc())
        
        # Execute query
        result = await self.db.execute(query)
        metrics = result.scalars().all()
        
        # Convert to list of dicts
        return [
            {
                "timestamp": m.timestamp.isoformat(),
                "asset_id": str(m.asset_id),
                "metric_name": m.metric_name,
                "value": m.value,
                "unit": m.unit,
                "metadata": m.metadata or {}
            }
            for m in metrics
        ]
    
    async def update_asset_health(
        self,
        asset_id: UUID,
        status: str,
        score: float,
        metrics: Optional[Dict] = None,
        alerts: Optional[List[Dict]] = None,
        recommendations: Optional[List[str]] = None,
    ) -> AssetHealth:
        """
        Update health status of an asset.
        
        Args:
            asset_id: Asset UUID
            status: Health status
            score: Health score (0-100)
            metrics: Health metrics
            alerts: Active alerts
            recommendations: Recommendations
            
        Returns:
            AssetHealth: Created health record
        """
        health = AssetHealth(
            asset_id=asset_id,
            status=status,
            score=score,
            metrics=metrics or {},
            alerts=alerts or [],
            recommendations=recommendations or [],
            timestamp=datetime.utcnow()
        )
        
        self.db.add(health)
        await self.db.flush()
        await self.db.refresh(health)
        
        # Update asset last_seen
        result = await self.db.execute(
            select(Asset).where(Asset.id == asset_id)
        )
        asset = result.scalar_one_or_none()
        if asset:
            asset.last_seen = datetime.utcnow()
            await self.db.flush()
        
        return health
    
    async def add_asset_metric(
        self,
        asset_id: UUID,
        metric_name: str,
        value: float,
        unit: Optional[str] = None,
        metadata: Optional[Dict] = None,
    ) -> AssetMetric:
        """
        Add a metric for an asset.
        
        Args:
            asset_id: Asset UUID
            metric_name: Metric name
            value: Metric value
            unit: Unit of measurement
            metadata: Additional metadata
            
        Returns:
            AssetMetric: Created metric record
        """
        metric = AssetMetric(
            asset_id=asset_id,
            metric_name=metric_name,
            value=value,
            unit=unit,
            metadata=metadata or {},
            timestamp=datetime.utcnow()
        )
        
        self.db.add(metric)
        await self.db.flush()
        await self.db.refresh(metric)
        
        return metric
