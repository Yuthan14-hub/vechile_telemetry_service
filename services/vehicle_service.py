from typing import Dict, List, Optional
from datetime import datetime
from models.vehicle import Vehicle, VehicleCreate, VehicleUpdate, VehicleStats
from fastapi import HTTPException, status
import uuid

class VehicleService:
    def __init__(self):
        self._vehicles: Dict[str, Vehicle] = {}
        self._vin_index: Dict[str, str] = {}  # VIN -> vehicle_id mapping
    
    async def create_vehicle(self, vehicle_data: VehicleCreate) -> Vehicle:
        """Create a new vehicle"""
        # Check if VIN already exists
        if vehicle_data.vin in self._vin_index:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Vehicle with VIN {vehicle_data.vin} already exists"
            )
        
        # Create the vehicle
        vehicle = Vehicle(
            **vehicle_data.dict(),
            id=str(uuid.uuid4()),
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        # Store the vehicle
        self._vehicles[vehicle.id] = vehicle
        self._vin_index[vehicle.vin] = vehicle.id
        
        return vehicle
    
    async def get_vehicle_by_id(self, vehicle_id: str) -> Vehicle:
        """Get vehicle by ID"""
        vehicle = self._vehicles.get(vehicle_id)
        if not vehicle:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Vehicle with ID {vehicle_id} not found"
            )
        return vehicle
    
    async def get_vehicle_by_vin(self, vin: str) -> Optional[Vehicle]:
        """Get vehicle by VIN"""
        vehicle_id = self._vin_index.get(vin.upper())
        if vehicle_id:
            return self._vehicles.get(vehicle_id)
        return None
    
    async def get_all_vehicles(
        self, 
        make: Optional[str] = None,
        model: Optional[str] = None,
        year: Optional[int] = None,
        is_active: Optional[bool] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[Vehicle]:
        """Get all vehicles with optional filtering"""
        vehicles = list(self._vehicles.values())
        
        # Apply filters
        if make:
            vehicles = [v for v in vehicles if make.lower() in v.make.lower()]
        
        if model:
            vehicles = [v for v in vehicles if model.lower() in v.model.lower()]
        
        if year is not None:
            vehicles = [v for v in vehicles if v.year == year]
        
        if is_active is not None:
            vehicles = [v for v in vehicles if v.is_active == is_active]
        
        # Sort by creation date (newest first)
        vehicles.sort(key=lambda x: x.created_at, reverse=True)
        
        # Apply pagination
        return vehicles[skip:skip + limit]
    
    async def update_vehicle(self, vehicle_id: str, update_data: VehicleUpdate) -> Vehicle:
        """Update vehicle information"""
        vehicle = await self.get_vehicle_by_id(vehicle_id)
        
        # Check VIN conflict if VIN is being updated
        if update_data.vin and update_data.vin != vehicle.vin:
            if update_data.vin in self._vin_index:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Vehicle with VIN {update_data.vin} already exists"
                )
        
        # Update vehicle data
        update_dict = update_data.dict(exclude_unset=True)
        
        # Handle VIN update in index
        old_vin = vehicle.vin
        for key, value in update_dict.items():
            if hasattr(vehicle, key):
                setattr(vehicle, key, value)
        
        # Update VIN index if VIN changed
        if update_data.vin and update_data.vin != old_vin:
            del self._vin_index[old_vin]
            self._vin_index[update_data.vin] = vehicle_id
        
        vehicle.updated_at = datetime.utcnow()
        
        return vehicle
    
    async def delete_vehicle(self, vehicle_id: str) -> Vehicle:
        """Delete vehicle (soft delete by marking as inactive)"""
        vehicle = await self.get_vehicle_by_id(vehicle_id)
        vehicle.is_active = False
        vehicle.updated_at = datetime.utcnow()
        return vehicle
    
    async def get_vehicle_stats(self) -> VehicleStats:
        """Get vehicle statistics"""
        all_vehicles = list(self._vehicles.values())
        active_vehicles = [v for v in all_vehicles if v.is_active]
        
        # Count by make
        by_make = {}
        for vehicle in active_vehicles:
            by_make[vehicle.make] = by_make.get(vehicle.make, 0) + 1
        
        return VehicleStats(
            total=len(all_vehicles),
            active=len(active_vehicles),
            inactive=len(all_vehicles) - len(active_vehicles),
            by_make=by_make
        )