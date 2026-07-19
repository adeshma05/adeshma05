"""
Asset Models

SQLAlchemy models for asset data.
"""

from sqlalchemy import Column, String, Text, DateTime, Enum, JSON, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import expression
import uuid

from app.schemas.asset import AssetStatus, AssetType

Base = declarative_base()


class Asset(Base):
    """
    Asset model representing an industrial asset.
    
    Attributes:
        id: Unique identifier (UUID)
        name: Asset name
        type: Asset type (machine, sensor, etc.)
        location: Physical location
        description: Detailed description
        manufacturer: Manufacturer name
        model: Model number
        serial_number: Serial number
        status: Current status
        tags: List of tags for categorization
        created_at: Creation timestamp
        updated_at: Last update timestamp
        last_seen: Last seen timestamp
    """
    __tablename__ = "assets"
    
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        unique=True,
        nullable=False
    )
    
    name = Column(String(255), nullable=False, index=True)
    type = Column(Enum(AssetType), nullable=False, index=True)
    location = Column(String(500), nullable=False, index=True)
    description = Column(Text, nullable=True)
    manufacturer = Column(String(255), nullable=True, index=True)
    model = Column(String(255), nullable=True)
    serial_number = Column(String(255), nullable=True, unique=True)
    status = Column(
        Enum(AssetStatus),
        nullable=False,
        default=AssetStatus.ACTIVE,
        index=True
    )
    tags = Column(JSON, nullable=True, default=[])
    
    # Timestamps
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
    last_seen = Column(DateTime(timezone=True), nullable=True)
    
    # Indexes for better query performance
    __table_args__ = (
        # Composite index for common queries
        {
            'ix_assets_type_location': 'BTREE',
            'columns': ['type', 'location']
        },
        {
            'ix_assets_status': 'BTREE',
            'columns': ['status']
        },
    )
    
    def __repr__(self) -> str:
        return f"<Asset(id={self.id}, name={self.name}, type={self.type}, status={self.status})>"
    
    def to_dict(self) -> dict:
        """Convert asset to dictionary."""
        return {
            "id": str(self.id),
            "name": self.name,
            "type": self.type.value,
            "location": self.location,
            "description": self.description,
            "manufacturer": self.manufacturer,
            "model": self.model,
            "serial_number": self.serial_number,
            "status": self.status.value,
            "tags": self.tags or [],
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "last_seen": self.last_seen.isoformat() if self.last_seen else None,
        }


class AssetHealth(Base):
    """
    Asset health model for storing health status and metrics.
    
    Attributes:
        id: Unique identifier
        asset_id: Reference to the asset
        status: Health status
        score: Health score (0-100)
        metrics: Health metrics dictionary
        alerts: Active alerts
        recommendations: Recommendations for improvement
        timestamp: Health check timestamp
    """
    __tablename__ = "asset_health"
    
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        unique=True,
        nullable=False
    )
    asset_id = Column(
        UUID(as_uuid=True),
        nullable=False,
        index=True
    )
    status = Column(String(50), nullable=False, index=True)
    score = Column(Float, nullable=False, index=True)
    metrics = Column(JSON, nullable=True)
    alerts = Column(JSON, nullable=True, default=[])
    recommendations = Column(JSON, nullable=True, default=[])
    timestamp = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        index=True
    )
    
    def __repr__(self) -> str:
        return f"<AssetHealth(asset_id={self.asset_id}, status={self.status}, score={self.score})>"


class AssetMetric(Base):
    """
    Asset metric model for storing time-series data.
    
    Attributes:
        id: Unique identifier
        asset_id: Reference to the asset
        metric_name: Name of the metric
        value: Metric value
        unit: Unit of measurement
        metadata: Additional metadata
        timestamp: Metric timestamp
    """
    __tablename__ = "asset_metrics"
    
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        unique=True,
        nullable=False
    )
    asset_id = Column(
        UUID(as_uuid=True),
        nullable=False,
        index=True
    )
    metric_name = Column(String(255), nullable=False, index=True)
    value = Column(Float, nullable=False)
    unit = Column(String(50), nullable=True)
    metadata = Column(JSON, nullable=True)
    timestamp = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        index=True
    )
    
    # Create hypertable for time-series data (TimescaleDB specific)
    __table_args__ = (
        # This will be converted to a hypertable in the migration
    )
    
    def __repr__(self) -> str:
        return f"<AssetMetric(asset_id={self.asset_id}, metric={self.metric_name}, value={self.value}, timestamp={self.timestamp})>"
