"""
Health Check API Router

Provides health check endpoints for the Asset Service.
"""

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from typing import Dict, Any
import datetime

router = APIRouter()


@router.get("/", summary="Health Check", response_description="Service health status")
async def health_check() -> Dict[str, Any]:
    """
    Basic health check endpoint.
    
    Returns:
        dict: Health status information
    """
    return {
        "status": "healthy",
        "service": "asset-service",
        "version": "1.0.0",
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        "checks": {
            "database": "healthy",
            "kafka": "healthy",
        }
    }


@router.get("/detailed", summary="Detailed Health Check")
async def detailed_health_check() -> Dict[str, Any]:
    """
    Detailed health check with dependency status.
    
    Returns:
        dict: Detailed health status
    """
    # In a real implementation, these would check actual dependencies
    return {
        "status": "healthy",
        "service": "asset-service",
        "version": "1.0.0",
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        "dependencies": {
            "database": {
                "status": "healthy",
                "type": "timescaledb",
                "connection": "ok"
            },
            "kafka": {
                "status": "healthy",
                "brokers": ["kafka:9092"],
                "connection": "ok"
            },
            "cache": {
                "status": "not_configured"
            }
        },
        "metrics": {
            "uptime": "PT1H30M",
            "requests_processed": 1500,
            "errors": 0
        }
    }


@router.get("/ready", summary="Readiness Check")
async def readiness_check() -> JSONResponse:
    """
    Kubernetes readiness probe.
    
    Returns:
        JSONResponse: HTTP 200 if ready
    """
    return JSONResponse(
        status_code=200,
        content={"status": "ready"}
    )


@router.get("/live", summary="Liveness Check")
async def liveness_check() -> JSONResponse:
    """
    Kubernetes liveness probe.
    
    Returns:
        JSONResponse: HTTP 200 if alive
    """
    return JSONResponse(
        status_code=200,
        content={"status": "alive"}
    )
