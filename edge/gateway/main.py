#!/usr/bin/env python3
"""
Industrial IoT - Edge Gateway

Main entry point for the edge gateway service.
This service runs on edge devices and handles:
- Protocol translation (Modbus, OPC UA, etc. to MQTT/Kafka)
- Local processing and filtering
- Offline buffering
- Device management
"""

import asyncio
import json
import logging
import signal
import sys
from typing import Optional, Dict, Any
from datetime import datetime

from structlog import get_logger
from paho.mqtt import client as mqtt_client
from aiokafka import AIOKafkaProducer
import aiohttp

# Local imports
from config import Settings, get_settings
from protocols.mqtt_handler import MQTTHandler
from protocols.modbus_handler import ModbusHandler
from protocols.opcua_handler import OPCUAHandler
from services.device_manager import DeviceManager
from services.data_processor import DataProcessor

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = get_logger()


class EdgeGateway:
    """
    Main edge gateway class.
    
    Manages all edge gateway functionality including:
    - Protocol handlers
    - MQTT/Kafka connectivity
    - Device management
    - Data processing
    """
    
    def __init__(self, settings: Settings):
        """
        Initialize the edge gateway.
        
        Args:
            settings: Gateway settings
        """
        self.settings = settings
        self.running = False
        
        # Initialize components
        self.device_manager = DeviceManager(settings)
        self.data_processor = DataProcessor(settings)
        
        # Protocol handlers
        self.mqtt_handler: Optional[MQTTHandler] = None
        self.modbus_handler: Optional[ModbusHandler] = None
        self.opcua_handler: Optional[OPCUAHandler] = None
        
        # Kafka producer
        self.kafka_producer: Optional[AIOKafkaProducer] = None
        
        # MQTT client
        self.mqtt_client: Optional[mqtt_client.Client] = None
        
        logger.info("Edge Gateway initialized", settings=settings.dict())
    
    async def start(self) -> None:
        """Start the edge gateway."""
        logger.info("Starting Edge Gateway...")
        self.running = True
        
        # Initialize Kafka producer
        if self.settings.kafka_enabled:
            await self._init_kafka()
        
        # Initialize MQTT client
        if self.settings.mqtt_enabled:
            self._init_mqtt()
        
        # Initialize protocol handlers
        if self.settings.mqtt_enabled:
            self.mqtt_handler = MQTTHandler(
                self.settings,
                self.mqtt_client,
                self.kafka_producer,
                self.device_manager,
                self.data_processor
            )
        
        if self.settings.modbus_enabled:
            self.modbus_handler = ModbusHandler(
                self.settings,
                self.kafka_producer,
                self.device_manager,
                self.data_processor
            )
        
        if self.settings.opcua_enabled:
            self.opcua_handler = OPCUAHandler(
                self.settings,
                self.kafka_producer,
                self.device_manager,
                self.data_processor
            )
        
        # Start protocol handlers
        if self.mqtt_handler:
            await self.mqtt_handler.start()
        
        if self.modbus_handler:
            await self.modbus_handler.start()
        
        if self.opcua_handler:
            await self.opcua_handler.start()
        
        # Start device manager
        await self.device_manager.start()
        
        logger.info("Edge Gateway started successfully")
    
    async def stop(self) -> None:
        """Stop the edge gateway."""
        logger.info("Stopping Edge Gateway...")
        self.running = False
        
        # Stop protocol handlers
        if self.mqtt_handler:
            await self.mqtt_handler.stop()
        
        if self.modbus_handler:
            await self.modbus_handler.stop()
        
        if self.opcua_handler:
            await self.opcua_handler.stop()
        
        # Stop device manager
        await self.device_manager.stop()
        
        # Disconnect MQTT client
        if self.mqtt_client:
            self.mqtt_client.disconnect()
        
        # Close Kafka producer
        if self.kafka_producer:
            await self.kafka_producer.close()
        
        logger.info("Edge Gateway stopped")
    
    async def _init_kafka(self) -> None:
        """Initialize Kafka producer."""
        logger.info("Initializing Kafka producer...")
        
        try:
            self.kafka_producer = AIOKafkaProducer(
                bootstrap_servers=self.settings.kafka_bootstrap_servers
            )
            await self.kafka_producer.start()
            logger.info("Kafka producer initialized")
        except Exception as e:
            logger.error("Failed to initialize Kafka producer", error=str(e))
            self.kafka_producer = None
    
    def _init_mqtt(self) -> None:
        """Initialize MQTT client."""
        logger.info("Initializing MQTT client...")
        
        try:
            self.mqtt_client = mqtt_client.Client(
                client_id=self.settings.gateway_id,
                clean_session=True
            )
            
            # Set up callbacks
            self.mqtt_client.on_connect = self._on_mqtt_connect
            self.mqtt_client.on_disconnect = self._on_mqtt_disconnect
            self.mqtt_client.on_message = self._on_mqtt_message
            
            # Connect
            self.mqtt_client.connect(
                host=self.settings.mqtt_broker,
                port=self.settings.mqtt_port,
                keepalive=60
            )
            
            # Start loop
            self.mqtt_client.loop_start()
            
            logger.info("MQTT client initialized")
        except Exception as e:
            logger.error("Failed to initialize MQTT client", error=str(e))
            self.mqtt_client = None
    
    def _on_mqtt_connect(self, client, userdata, flags, rc) -> None:
        """MQTT connection callback."""
        if rc == 0:
            logger.info("Connected to MQTT broker")
            # Subscribe to topics
            for topic in self.settings.mqtt_subscribe_topics:
                client.subscribe(topic, qos=1)
                logger.info("Subscribed to topic", topic=topic)
        else:
            logger.error("MQTT connection failed", rc=rc)
    
    def _on_mqtt_disconnect(self, client, userdata, rc) -> None:
        """MQTT disconnection callback."""
        logger.warning("Disconnected from MQTT broker", rc=rc)
        # Attempt to reconnect
        if self.running:
            try:
                client.reconnect()
            except Exception as e:
                logger.error("MQTT reconnect failed", error=str(e))
    
    def _on_mqtt_message(self, client, userdata, msg) -> None:
        """MQTT message callback."""
        try:
            topic = msg.topic
            payload = msg.payload.decode('utf-8')
            
            logger.debug("Received MQTT message", topic=topic, payload=payload)
            
            # Process message
            if self.mqtt_handler:
                asyncio.create_task(
                    self.mqtt_handler.handle_message(topic, payload)
                )
        except Exception as e:
            logger.error("Error processing MQTT message", error=str(e))
    
    async def publish_to_kafka(self, topic: str, data: Dict[str, Any]) -> None:
        """
        Publish data to Kafka.
        
        Args:
            topic: Kafka topic
            data: Data to publish
        """
        if not self.kafka_producer:
            logger.warning("Kafka producer not initialized")
            return
        
        try:
            # Add timestamp
            data['timestamp'] = datetime.utcnow().isoformat() + "Z"
            data['gateway_id'] = self.settings.gateway_id
            
            # Serialize to JSON
            value = json.dumps(data).encode('utf-8')
            
            # Send to Kafka
            await self.kafka_producer.send_and_wait(topic, value)
            logger.debug("Published to Kafka", topic=topic, data=data)
        except Exception as e:
            logger.error("Failed to publish to Kafka", topic=topic, error=str(e))
    
    async def publish_to_mqtt(self, topic: str, data: Dict[str, Any]) -> None:
        """
        Publish data to MQTT.
        
        Args:
            topic: MQTT topic
            data: Data to publish
        """
        if not self.mqtt_client:
            logger.warning("MQTT client not initialized")
            return
        
        try:
            # Add timestamp
            data['timestamp'] = datetime.utcnow().isoformat() + "Z"
            data['gateway_id'] = self.settings.gateway_id
            
            # Serialize to JSON
            payload = json.dumps(data)
            
            # Publish
            result = self.mqtt_client.publish(topic, payload, qos=1)
            if result.rc == mqtt_client.MQTT_ERR_SUCCESS:
                logger.debug("Published to MQTT", topic=topic, data=data)
            else:
                logger.error("MQTT publish failed", topic=topic, rc=result.rc)
        except Exception as e:
            logger.error("Failed to publish to MQTT", topic=topic, error=str(e))


async def main():
    """Main entry point."""
    # Load settings
    settings = get_settings()
    
    # Create gateway
    gateway = EdgeGateway(settings)
    
    # Handle signals
    def handle_signal(signame):
        logger.info(f"Received signal {signame}, shutting down...")
        asyncio.create_task(gateway.stop())
    
    # Set up signal handlers
    loop = asyncio.get_event_loop()
    for signame in ('SIGINT', 'SIGTERM'):
        loop.add_signal_handler(
            getattr(signal, signame),
            lambda s=signame: asyncio.create_task(handle_signal(s))
        )
    
    try:
        # Start gateway
        await gateway.start()
        
        # Keep running
        while gateway.running:
            await asyncio.sleep(1)
    except Exception as e:
        logger.error("Edge Gateway error", error=str(e))
    finally:
        await gateway.stop()
        sys.exit(0)


if __name__ == "__main__":
    asyncio.run(main())
