from pydantic_settings import BaseSettings
from typing import List
from functools import lru_cache

class Settings(BaseSettings):
    # Server settings
    port: int = 8000
    debug: bool = True
    
    # Telemetry settings
    max_records_per_vehicle: int = 1000
    data_retention_days: int = 7
    
    # Allowed telemetry metrics
    allowed_metrics: List[str] = [
        "speed",
        "engine_temperature", 
        "battery_level",
        "fuel_level",
        "tire_pressure",
        "rpm",
        "odometer",
        "gps_latitude",
        "gps_longitude", 
        "acceleration",
        "brake_pressure",
        "coolant_temperature",
        "oil_pressure",
        "voltage",
        "current"
    ]
    
    # API settings
    api_title: str = "Vehicle Telemetry Service"
    api_version: str = "1.0.0"
    
    class Config:
        env_file = ".env"
        case_sensitive = False

@lru_cache()
def get_settings():
    return Settings()