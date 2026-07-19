"""
Asset Schemas

Pydantic models for asset data validation.
"""

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime
from uuid import UUID, uuid4
from enum import Enum


class AssetStatus(str, Enum):
    """Asset status enumeration."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    MAINTENANCE = "maintenance"
    FAULT = "fault"
    OFFLINE = "offline"


class AssetType(str, Enum):
    """Asset type enumeration."""
    MACHINE = "machine"
    SENSOR = "sensor"
    ACTUATOR = "actuator"
    PLC = "plc"
    ROBOT = "robot"
    CONVEYOR = "conveyor"
    PUMP = "pump"
    MOTOR = "motor"
    VALVE = "valve"
    OTHER = "other"


class AssetHealthStatus(str, Enum):
    """Asset health status enumeration."""
    EXCELLENT = "excellent"
    GOOD = "good"
    FAIR = "fair"
    POOR = "poor"
    CRITICAL = "critical"


# Base schema
class AssetBase(BaseModel):
    """Base asset schema."""
    name: str = Field(..., min_length=1, max_length=255, description="Asset name")
    type: AssetType = Field(..., description="Asset type")
    location: str = Field(..., min_length=1, max_length=500, description="Asset location")
    description: Optional[str] = Field(None, max_length=2000, description="Asset description")
    manufacturer: Optional[str] = Field(None, max_length=255, description="Manufacturer")
    model: Optional[str] = Field(None, max_length=255, description="Model number")
    serial_number: Optional[str] = Field(None, max_length=255, description="Serial number")
    tags: Optional[List[str]] = Field(default_factory=list, description="Asset tags")


# Create schema
class AssetCreate(AssetBase):
    """Schema for creating a new asset."""
    pass


# Update schema
class AssetUpdate(BaseModel):
    """Schema for updating an asset."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    type: Optional[AssetType] = None
    location: Optional[str] = Field(None, min_length=1, max_length=500)
    description: Optional[str] = Field(None, max_length=2000)
    manufacturer: Optional[str] = Field(None, max_length=255)
    model: Optional[str] = Field(None, max_length=255)
    serial_number: Optional[str] = Field(None, max_length=255)
    status: Optional[AssetStatus] = None
    tags: Optional[List[str]] = None


# Response schema
class AssetResponse(AssetBase):
    """Schema for asset response."""
    id: UUID = Field(..., description="Asset UUID")
    status: AssetStatus = Field(..., description="Current asset status")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    last_seen: Optional[datetime] = Field(None, description="Last seen timestamp")
    
    model_config = ConfigDict(from_attributes=True)


# List response schema
class AssetListResponse(BaseModel):
    """Schema for paginated asset list response."""
    items: List[AssetResponse] = Field(..., description="List of assets")
    total: int = Field(..., description="Total number of assets")
    page: int = Field(..., description="Current page number")
    limit: int = Field(..., description="Items per page")
    pages: int = Field(..., description="Total number of pages")


# Health response schema
class AssetHealthResponse(BaseModel):
    """Schema for asset health response."""
    asset_id: UUID = Field(..., description="Asset UUID")
    status: AssetHealthStatus = Field(..., description="Health status")
    score: float = Field(..., ge=0, le=100, description="Health score (0-100)")
    last_check: datetime = Field(..., description="Last health check timestamp")
    metrics: dict = Field(default_factory=dict, description="Health metrics")
    alerts: List[dict] = Field(default_factory=list, description="Active alerts")
    recommendations: List[str] = Field(default_factory=list, description="Recommendations")


# Metric data schema
class AssetMetric(BaseModel):
    """Schema for asset metric data."""
    timestamp: datetime = Field(..., description="Metric timestamp")
    asset_id: UUID = Field(..., description="Asset UUID")
    metric_name: str = Field(..., description="Metric name")
    value: float = Field(..., description="Metric value")
    unit: Optional[str] = Field(None, description="Unit of measurement")
    metadata: Optional[dict] = Field(None, description="Additional metadata")
