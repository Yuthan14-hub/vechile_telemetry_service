from typing import Dict, List, Optional, Set
from datetime import datetime, timedelta
from models.telemetry import (
    TelemetryReading, 
    TelemetryReadingCreate, 
    TelemetryQuery,
    TelemetryStats,
    MetricStats,
    AggregateStats,
    BatchTelemetryCreate,
    BatchTelemetryResponse
)
from config.settings import get_settings
from fastapi import HTTPException, status
import uuid

class TelemetryService:
    def __init__(self):
        self._telemetry_data: Dict[str, List[TelemetryReading]] = {}
        self.settings = get_settings()
    
    async def store_telemetry_reading(self, reading_data: TelemetryReadingCreate) -> TelemetryReading:
        """Store a single telemetry reading"""
        # Validate metrics against allowed metrics
        self._validate_metrics(reading_data.metrics)
        
        # Create telemetry reading
        reading = TelemetryReading(
            **reading_data.dict(),
            id=str(uuid.uuid4()),
            created_at=datetime.utcnow()
        )
        
        # Get or create telemetry list for vehicle
        if reading.vehicle_id not in self._telemetry_data:
            self._telemetry_data[reading.vehicle_id] = []
        
        vehicle_telemetry = self._telemetry_data[reading.vehicle_id]
        
        # Add new reading
        vehicle_telemetry.append(reading)
        
        # Sort by timestamp (most recent first)
        vehicle_telemetry.sort(key=lambda x: x.timestamp, reverse=True)
        
        # Limit records per vehicle
        if len(vehicle_telemetry) > self.settings.max_records_per_vehicle:
            vehicle_telemetry[:] = vehicle_telemetry[:self.settings.max_records_per_vehicle]
        
        return reading
    
    async def store_batch_telemetry(self, batch_data: BatchTelemetryCreate) -> BatchTelemetryResponse:
        """Store multiple telemetry readings in batch"""
        successful_readings = []
        errors = []
        
        for i, reading_data in enumerate(batch_data.readings):
            try:
                reading = await self.store_telemetry_reading(reading_data)
                successful_readings.append(reading)
            except Exception as e:
                errors.append({
                    "index": i,
                    "error": str(e),
                    "vehicle_id": reading_data.vehicle_id
                })
        
        return BatchTelemetryResponse(
            success_count=len(successful_readings),
            failed_count=len(errors),
            successful_readings=successful_readings,
            errors=errors
        )
    
    async def get_recent_telemetry(
        self, 
        vehicle_id: str, 
        query: TelemetryQuery
    ) -> List[TelemetryReading]:
        """Get recent telemetry for a vehicle"""
        vehicle_telemetry = self._telemetry_data.get(vehicle_id, [])
        
        if not vehicle_telemetry:
            return []
        
        filtered_data = list(vehicle_telemetry)
        
        # Filter by time range
        if query.since:
            filtered_data = [
                reading for reading in filtered_data 
                if reading.timestamp >= query.since
            ]
        
        if query.until:
            filtered_data = [
                reading for reading in filtered_data 
                if reading.timestamp <= query.until
            ]
        
        # Filter by specific metrics if requested
        if query.metrics:
            for reading in filtered_data:
                filtered_metrics = {
                    metric: reading.metrics[metric] 
                    for metric in query.metrics 
                    if metric in reading.metrics
                }
                reading.metrics = filtered_metrics
        
        # Apply limit
        return filtered_data[:query.limit]
    
    async def get_latest_reading(self, vehicle_id: str) -> Optional[TelemetryReading]:
        """Get the latest telemetry reading for a vehicle"""
        vehicle_telemetry = self._telemetry_data.get(vehicle_id, [])
        return vehicle_telemetry[0] if vehicle_telemetry else None
    
    async def get_vehicle_telemetry_stats(
        self, 
        vehicle_id: str, 
        time_range: str = "24h"
    ) -> Optional[TelemetryStats]:
        """Get telemetry statistics for a vehicle"""
        vehicle_telemetry = self._telemetry_data.get(vehicle_id, [])
        
        if not vehicle_telemetry:
            return None
        
        # Calculate time cutoff
        cutoff_time = self._get_cutoff_time(time_range)
        
        # Filter readings within time range
        recent_readings = [
            reading for reading in vehicle_telemetry 
            if reading.timestamp >= cutoff_time
        ]
        
        if not recent_readings:
            return None
        
        # Calculate statistics for each metric
        all_metrics: Set[str] = set()
        for reading in recent_readings:
            all_metrics.update(reading.metrics.keys())
        
        metric_stats = {}
        for metric in all_metrics:
            values = [
                reading.metrics[metric] 
                for reading in recent_readings 
                if metric in reading.metrics
            ]
            
            if values:
                metric_stats[metric] = MetricStats(
                    count=len(values),
                    min_value=min(values),
                    max_value=max(values),
                    avg_value=sum(values) / len(values),
                    latest_value=recent_readings[0].metrics.get(metric)
                )
        
        return TelemetryStats(
            vehicle_id=vehicle_id,
            time_range=time_range,
            total_readings=len(recent_readings),
            first_reading=recent_readings[-1].timestamp if recent_readings else None,
            last_reading=recent_readings[0].timestamp if recent_readings else None,
            metrics=metric_stats
        )
    
    async def get_aggregate_stats(self) -> AggregateStats:
        """Get aggregate statistics across all vehicles"""
        total_readings = sum(len(readings) for readings in self._telemetry_data.values())
        
        # Count vehicles with recent data (within last hour)
        one_hour_ago = datetime.utcnow() - timedelta(hours=1)
        vehicles_with_recent_data = 0
        
        all_timestamps = []
        
        for vehicle_id, readings in self._telemetry_data.items():
            if readings:
                latest_reading = readings[0]
                if latest_reading.timestamp >= one_hour_ago:
                    vehicles_with_recent_data += 1
                
                # Collect all timestamps
                for reading in readings:
                    all_timestamps.append(reading.timestamp)
        
        # Find oldest and newest readings
        oldest_reading = None
        newest_reading = None
        if all_timestamps:
            all_timestamps.sort()
            oldest_reading = all_timestamps[0]
            newest_reading = all_timestamps[-1]
        
        return AggregateStats(
            total_vehicles=len(self._telemetry_data),
            total_readings=total_readings,
            vehicles_with_recent_data=vehicles_with_recent_data,
            oldest_reading=oldest_reading,
            newest_reading=newest_reading
        )
    
    async def cleanup_old_data(self) -> Dict[str, any]:
        """Clean up old telemetry data beyond retention period"""
        cutoff_date = datetime.utcnow() - timedelta(days=self.settings.data_retention_days)
        removed_count = 0
        
        for vehicle_id, readings in self._telemetry_data.items():
            original_length = len(readings)
            
            # Filter out old readings
            filtered_readings = [
                reading for reading in readings 
                if reading.timestamp >= cutoff_date
            ]
            
            self._telemetry_data[vehicle_id] = filtered_readings
            removed_count += (original_length - len(filtered_readings))
        
        return {
            "removed_readings": removed_count,
            "cutoff_date": cutoff_date.isoformat()
        }
    
    def _validate_metrics(self, metrics: Dict[str, float]) -> None:
        """Validate telemetry metrics against allowed metrics"""
        for metric_name in metrics.keys():
            if metric_name not in self.settings.allowed_metrics:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Metric '{metric_name}' is not allowed. Allowed metrics: {self.settings.allowed_metrics}"
                )
    
    def _get_cutoff_time(self, time_range: str) -> datetime:
        """Calculate cutoff time based on time range string"""
        now = datetime.utcnow()
        
        if time_range == "1h":
            return now - timedelta(hours=1)
        elif time_range == "24h":
            return now - timedelta(hours=24)
        elif time_range == "7d":
            return now - timedelta(days=7)
        elif time_range == "30d":
            return now - timedelta(days=30)
        else:
            # Default to 24h
            return now - timedelta(hours=24)