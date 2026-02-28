from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uvicorn
from datetime import datetime
import logging

from routers import vehicles, telemetry
from services.vehicle_service import VehicleService
from services.telemetry_service import TelemetryService
from config.settings import get_settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global service instances (in a real app, use dependency injection)
vehicle_service = VehicleService()
telemetry_service = TelemetryService()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("🚗 Vehicle Telemetry Service starting up...")
    yield
    # Shutdown
    logger.info("🛑 Vehicle Telemetry Service shutting down...")

app = FastAPI(
    title="Vehicle Telemetry Service",
    description="Backend service for collecting and storing vehicle operational data",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check endpoint
@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint to verify service status"""
    return {
        "status": "OK",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "Vehicle Telemetry Service",
        "version": "1.0.0"
    }

# Include routers with proper dependency overrides
app.include_router(
    vehicles.router,
    prefix="/api/vehicles",
    tags=["Vehicles"]
)

app.include_router(
    telemetry.router,
    prefix="/api/telemetry", 
    tags=["Telemetry"]
)

# Override dependencies to use our global service instances
app.dependency_overrides[vehicles.get_vehicle_service] = lambda: vehicle_service
app.dependency_overrides[telemetry.get_telemetry_service] = lambda: telemetry_service

@app.get("/", tags=["Root"])
async def read_root():
    """Root endpoint with API information"""
    return {
        "message": "Vehicle Telemetry Service API",
        "version": "1.0.0",
        "docs_url": "/docs",
        "health_check": "/health"
    }

if __name__ == "__main__":
    settings = get_settings()
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=settings.port,
        reload=settings.debug,
        log_level="info"
    )