from pydantic import BaseModel, Field, validator
from typing import Optional, Dict, Any, List
from datetime import datetime
import uuid

class Location(BaseModel):
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    altitude: Optional[float] = None
    accuracy: Optional[float] = Field(None, ge=0)

class TelemetryReadingBase(BaseModel):
    vehicle_id: str = Field(..., description="ID of the vehicle")
    timestamp: Optional[datetime] = Field(default_factory=datetime.utcnow)
    location: Optional[Location] = None
    metrics: Dict[str, float] = Field(..., description="Telemetry metrics data")
    device_id: Optional[str] = Field(None, description="ID of the device that recorded the data")

    @validator('metrics')
    def validate_metrics(cls, v):
        if not v:
            raise ValueError('Metrics cannot be empty')
        
        for metric_name, value in v.items():
            if not isinstance(value, (int, float)):
                raise ValueError(f'Metric {metric_name} must be a number')
            
            # Basic value validation for common metrics
            if metric_name == 'speed' and value < 0:
                raise ValueError('Speed cannot be negative')
            elif metric_name == 'battery_level' and not (0 <= value <= 100):
                raise ValueError('Battery level must be between 0 and 100')
            elif metric_name == 'fuel_level' and not (0 <= value <= 100):
                raise ValueError('Fuel level must be between 0 and 100')
            elif metric_name in ['gps_latitude'] and not (-90 <= value <= 90):
                raise ValueError('GPS latitude must be between -90 and 90')
            elif metric_name in ['gps_longitude'] and not (-180 <= value <= 180):
                raise ValueError('GPS longitude must be between -180 and 180')
        
        return v

class TelemetryReadingCreate(TelemetryReadingBase):
    pass

class TelemetryReading(TelemetryReadingBase):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class TelemetryResponse(TelemetryReading):
    pass

class TelemetryQuery(BaseModel):
    limit: int = Field(10, ge=1, le=1000, description="Maximum number of records to return")
    since: Optional[datetime] = Field(None, description="Start time for data retrieval")
    until: Optional[datetime] = Field(None, description="End time for data retrieval")
    metrics: Optional[List[str]] = Field(None, description="Specific metrics to retrieve")

class MetricStats(BaseModel):
    count: int
    min_value: float
    max_value: float
    avg_value: float
    latest_value: Optional[float] = None

class TelemetryStats(BaseModel):
    vehicle_id: str
    time_range: str
    total_readings: int
    first_reading: Optional[datetime] = None
    last_reading: Optional[datetime] = None
    metrics: Dict[str, MetricStats]

class AggregateStats(BaseModel):
    total_vehicles: int
    total_readings: int
    vehicles_with_recent_data: int
    oldest_reading: Optional[datetime] = None
    newest_reading: Optional[datetime] = None

class BatchTelemetryCreate(BaseModel):
    readings: List[TelemetryReadingCreate] = Field(..., min_items=1, max_items=100)

class BatchTelemetryResponse(BaseModel):
    success_count: int
    failed_count: int
    successful_readings: List[TelemetryResponse]
    errors: List[Dict[str, Any]]