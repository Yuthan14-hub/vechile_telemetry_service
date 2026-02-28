from fastapi import APIRouter, Depends, HTTPException, Query, status
from typing import List, Optional
from models.vehicle import (
    Vehicle, VehicleCreate, VehicleUpdate, VehicleResponse, VehicleStats
)
from services.vehicle_service import VehicleService

router = APIRouter()

# Dependency to get vehicle service (will be overridden in main.py)
def get_vehicle_service() -> VehicleService:
    return VehicleService()

@router.post("/", response_model=VehicleResponse, status_code=status.HTTP_201_CREATED)
async def create_vehicle(
    vehicle_data: VehicleCreate,
    service: VehicleService = Depends(get_vehicle_service)
):
    """Create a new vehicle"""
    try:
        vehicle = await service.create_vehicle(vehicle_data)
        return VehicleResponse(**vehicle.dict())
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.get("/", response_model=List[VehicleResponse])
async def get_all_vehicles(
    make: Optional[str] = Query(None, description="Filter by vehicle make"),
    model: Optional[str] = Query(None, description="Filter by vehicle model"),
    year: Optional[int] = Query(None, description="Filter by vehicle year"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records to return"),
    service: VehicleService = Depends(get_vehicle_service)
):
    """Get all vehicles with optional filtering and pagination"""
    vehicles = await service.get_all_vehicles(
        make=make,
        model=model,
        year=year,
        is_active=is_active,
        skip=skip,
        limit=limit
    )
    return [VehicleResponse(**vehicle.dict()) for vehicle in vehicles]

@router.get("/stats", response_model=VehicleStats)
async def get_vehicle_statistics(
    service: VehicleService = Depends(get_vehicle_service)
):
    """Get vehicle statistics"""
    return await service.get_vehicle_stats()

@router.get("/vin/{vin}", response_model=VehicleResponse)
async def get_vehicle_by_vin(
    vin: str,
    service: VehicleService = Depends(get_vehicle_service)
):
    """Get vehicle by VIN"""
    vehicle = await service.get_vehicle_by_vin(vin)
    if not vehicle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vehicle with VIN {vin} not found"
        )
    return VehicleResponse(**vehicle.dict())

@router.get("/{vehicle_id}", response_model=VehicleResponse)
async def get_vehicle_by_id(
    vehicle_id: str,
    service: VehicleService = Depends(get_vehicle_service)
):
    """Get vehicle by ID"""
    vehicle = await service.get_vehicle_by_id(vehicle_id)
    return VehicleResponse(**vehicle.dict())

@router.put("/{vehicle_id}", response_model=VehicleResponse)
async def update_vehicle(
    vehicle_id: str,
    update_data: VehicleUpdate,
    service: VehicleService = Depends(get_vehicle_service)
):
    """Update vehicle information"""
    vehicle = await service.update_vehicle(vehicle_id, update_data)
    return VehicleResponse(**vehicle.dict())

@router.delete("/{vehicle_id}", response_model=VehicleResponse)
async def delete_vehicle(
    vehicle_id: str,
    service: VehicleService = Depends(get_vehicle_service)
):
    """Delete vehicle (soft delete)"""
    vehicle = await service.delete_vehicle(vehicle_id)
    return VehicleResponse(**vehicle.dict())