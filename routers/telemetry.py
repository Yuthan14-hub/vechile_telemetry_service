from fastapi import APIRouter, Depends, HTTPException, Query, status
from typing import List, Optional
from datetime import datetime
from models.telemetry import (
    TelemetryReading, 
    TelemetryReadingCreate, 
    TelemetryResponse,
    TelemetryQuery,
    TelemetryStats,
    AggregateStats,
    BatchTelemetryCreate,
    BatchTelemetryResponse
)
from services.telemetry_service import TelemetryService

router = APIRouter()

# Dependency to get telemetry service (will be overridden in main.py)
def get_telemetry_service() -> TelemetryService:
    return TelemetryService()

@router.post("/", response_model=TelemetryResponse, status_code=status.HTTP_201_CREATED)
async def store_telemetry_reading(
    reading_data: TelemetryReadingCreate,
    service: TelemetryService = Depends(get_telemetry_service)
):
    """Store a telemetry reading for a vehicle"""
    try:
        reading = await service.store_telemetry_reading(reading_data)
        return TelemetryResponse(**reading.dict())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.post("/batch", response_model=BatchTelemetryResponse)
async def store_batch_telemetry(
    batch_data: BatchTelemetryCreate,
    service: TelemetryService = Depends(get_telemetry_service)
):
    """Store multiple telemetry readings in batch"""
    return await service.store_batch_telemetry(batch_data)

@router.get("/vehicle/{vehicle_id}", response_model=List[TelemetryResponse])
async def get_vehicle_telemetry(
    vehicle_id: str,
    limit: int = Query(10, ge=1, le=1000, description="Maximum number of records"),
    since: Optional[datetime] = Query(None, description="Start time (ISO format)"),
    until: Optional[datetime] = Query(None, description="End time (ISO format)"),
    metrics: Optional[str] = Query(None, description="Comma-separated list of metrics"),
    service: TelemetryService = Depends(get_telemetry_service)
):
    """Get recent telemetry data for a specific vehicle"""
    # Parse metrics parameter
    metrics_list = None
    if metrics:
        metrics_list = [m.strip() for m in metrics.split(',') if m.strip()]
    
    query = TelemetryQuery(
        limit=limit,
        since=since,
        until=until,
        metrics=metrics_list
    )
    
    readings = await service.get_recent_telemetry(vehicle_id, query)
    return [TelemetryResponse(**reading.dict()) for reading in readings]

@router.get("/vehicle/{vehicle_id}/latest", response_model=Optional[TelemetryResponse])
async def get_latest_telemetry(
    vehicle_id: str,
    service: TelemetryService = Depends(get_telemetry_service)
):
    """Get the latest telemetry reading for a vehicle"""
    reading = await service.get_latest_reading(vehicle_id)
    if reading:
        return TelemetryResponse(**reading.dict())
    return None

@router.get("/vehicle/{vehicle_id}/stats", response_model=Optional[TelemetryStats])
async def get_vehicle_telemetry_stats(
    vehicle_id: str,
    time_range: str = Query("24h", regex="^(1h|24h|7d|30d)$", description="Time range for statistics"),
    service: TelemetryService = Depends(get_telemetry_service)
):
    """Get telemetry statistics for a vehicle within a time range"""
    return await service.get_vehicle_telemetry_stats(vehicle_id, time_range)

@router.get("/stats", response_model=AggregateStats)
async def get_aggregate_telemetry_stats(
    service: TelemetryService = Depends(get_telemetry_service)
):
    """Get aggregate telemetry statistics across all vehicles"""
    return await service.get_aggregate_stats()

@router.delete("/cleanup")
async def cleanup_old_telemetry_data(
    service: TelemetryService = Depends(get_telemetry_service)
):
    """Clean up old telemetry data beyond retention period"""
    result = await service.cleanup_old_data()
    return {
        "message": "Cleanup completed",
        **result
    }