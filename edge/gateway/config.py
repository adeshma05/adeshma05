"""
Edge Gateway Configuration

Pydantic settings for the edge gateway.
"""

from pydantic import BaseSettings, Field, AnyHttpUrl
from typing import List, Optional
from pathlib import Path


class Settings(BaseSettings):
    """
    Edge Gateway Settings.
    
    All settings can be configured via environment variables
    or a .env file.
    """
    
    # Gateway identification
    gateway_id: str = Field(
        default="edge-gateway-001",
        description="Unique identifier for this gateway"
    )
    gateway_name: str = Field(
        default="Edge Gateway 001",
        description="Human-readable name for this gateway"
    )
    gateway_location: str = Field(
        default="Factory A",
        description="Physical location of this gateway"
    )
    
    # MQTT Configuration
    mqtt_enabled: bool = Field(
        default=True,
        description="Enable MQTT connectivity"
    )
    mqtt_broker: str = Field(
        default="mosquitto",
        description="MQTT broker hostname"
    )
    mqtt_port: int = Field(
        default=1883,
        description="MQTT broker port"
    )
    mqtt_username: Optional[str] = Field(
        default=None,
        description="MQTT username (if authentication required)"
    )
    mqtt_password: Optional[str] = Field(
        default=None,
        description="MQTT password (if authentication required)"
    )
    mqtt_client_id: Optional[str] = Field(
        default=None,
        description="MQTT client ID (defaults to gateway_id)"
    )
    mqtt_publish_topics: List[str] = Field(
        default=[
            "iiot/edge/{gateway_id}/data",
            "iiot/edge/{gateway_id}/status",
            "iiot/edge/{gateway_id}/events"
        ],
        description="Topics to publish to"
    )
    mqtt_subscribe_topics: List[str] = Field(
        default=[
            "iiot/cloud/{gateway_id}/commands",
            "iiot/broadcast/commands"
        ],
        description="Topics to subscribe to"
    )
    mqtt_qos: int = Field(
        default=1,
        description="MQTT Quality of Service level"
    )
    
    # Kafka Configuration
    kafka_enabled: bool = Field(
        default=True,
        description="Enable Kafka connectivity"
    )
    kafka_bootstrap_servers: str = Field(
        default="kafka:9092",
        description="Kafka bootstrap servers (comma-separated)"
    )
    kafka_topics: List[str] = Field(
        default=[
            "iiot.asset.data",
            "iiot.asset.status",
            "iiot.asset.events"
        ],
        description="Kafka topics to produce to"
    )
    kafka_consume_topics: List[str] = Field(
        default=[
            "iiot.commands"
        ],
        description="Kafka topics to consume from"
    )
    
    # Protocol Configuration
    modbus_enabled: bool = Field(
        default=False,
        description="Enable Modbus protocol support"
    )
    modbus_devices: List[dict] = Field(
        default=[
            {
                "name": "plc-001",
                "host": "192.168.1.10",
                "port": 502,
                "unit_id": 1,
                "poll_interval": 1.0
            }
        ],
        description="Modbus device configurations"
    )
    
    opcua_enabled: bool = Field(
        default=False,
        description="Enable OPC UA protocol support"
    )
    opcua_servers: List[dict] = Field(
        default=[
            {
                "name": "opcua-server-001",
                "url": "opc.tcp://192.168.1.20:4840",
                "poll_interval": 1.0
            }
        ],
        description="OPC UA server configurations"
    )
    
    # HTTP Configuration
    http_enabled: bool = Field(
        default=True,
        description="Enable HTTP API"
    )
    http_host: str = Field(
        default="0.0.0.0",
        description="HTTP server host"
    )
    http_port: int = Field(
        default=8000,
        description="HTTP server port"
    )
    
    # Device Management
    device_config_file: Path = Field(
        default=Path("config/devices.json"),
        description="Path to device configuration file"
    )
    device_scan_interval: float = Field(
        default=60.0,
        description="Interval for device discovery (seconds)"
    )
    
    # Data Processing
    buffer_enabled: bool = Field(
        default=True,
        description="Enable offline data buffering"
    )
    buffer_max_size: int = Field(
        default=10000,
        description="Maximum buffer size (number of messages)"
    )
    buffer_flush_interval: float = Field(
        default=30.0,
        description="Buffer flush interval (seconds)"
    )
    
    # Security
    ssl_enabled: bool = Field(
        default=False,
        description="Enable SSL/TLS"
    )
    ssl_cert_file: Optional[Path] = Field(
        default=None,
        description="Path to SSL certificate file"
    )
    ssl_key_file: Optional[Path] = Field(
        default=None,
        description="Path to SSL key file"
    )
    
    # Logging
    log_level: str = Field(
        default="INFO",
        description="Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)"
    )
    log_format: str = Field(
        default="json",
        description="Log format (json, text)"
    )
    
    # Performance
    worker_count: int = Field(
        default=4,
        description="Number of worker threads"
    )
    max_connections: int = Field(
        default=100,
        description="Maximum number of connections"
    )
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Global settings instance
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """
    Get the settings instance.
    
    Returns:
        Settings: The settings instance
    """
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings


def reset_settings() -> None:
    """Reset the settings instance."""
    global _settings
    _settings = None
