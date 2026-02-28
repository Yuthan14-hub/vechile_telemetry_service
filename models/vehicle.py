from pydantic import BaseModel, Field, validator
from typing import Optional, Dict, Any
from datetime import datetime
import uuid
from enum import Enum

class FuelType(str, Enum):
    GASOLINE = "gasoline"
    DIESEL = "diesel"
    ELECTRIC = "electric"
    HYBRID = "hybrid"
    HYDROGEN = "hydrogen"

class TransmissionType(str, Enum):
    MANUAL = "manual"
    AUTOMATIC = "automatic"
    CVT = "cvt"

class VehicleOwner(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None

class VehicleSpecifications(BaseModel):
    engine: Optional[str] = None
    fuel_type: Optional[FuelType] = None
    transmission: Optional[TransmissionType] = None
    color: Optional[str] = None
    weight: Optional[float] = Field(None, gt=0, description="Vehicle weight in kg")
    max_speed: Optional[float] = Field(None, gt=0, description="Maximum speed in km/h")
    engine_capacity: Optional[float] = Field(None, gt=0, description="Engine capacity in liters")

class VehicleBase(BaseModel):
    vin: str = Field(..., min_length=17, max_length=17, description="Vehicle Identification Number")
    make: str = Field(..., min_length=1, max_length=50)
    model: str = Field(..., min_length=1, max_length=50)
    year: int = Field(..., ge=1900, le=datetime.now().year + 2)
    license_plate: Optional[str] = Field(None, max_length=20)
    owner: Optional[VehicleOwner] = None
    specifications: Optional[VehicleSpecifications] = None

    @validator('vin')
    def validate_vin(cls, v):
        # Basic VIN validation (17 characters, no I, O, Q)
        if not v.isalnum():
            raise ValueError('VIN must contain only alphanumeric characters')
        forbidden_chars = {'I', 'O', 'Q'}
        if any(char in v.upper() for char in forbidden_chars):
            raise ValueError('VIN cannot contain letters I, O, or Q')
        return v.upper()

class VehicleCreate(VehicleBase):
    pass

class VehicleUpdate(BaseModel):
    vin: Optional[str] = Field(None, min_length=17, max_length=17)
    make: Optional[str] = Field(None, min_length=1, max_length=50)
    model: Optional[str] = Field(None, min_length=1, max_length=50)
    year: Optional[int] = Field(None, ge=1900, le=datetime.now().year + 2)
    license_plate: Optional[str] = Field(None, max_length=20)
    owner: Optional[VehicleOwner] = None
    specifications: Optional[VehicleSpecifications] = None
    is_active: Optional[bool] = None

    @validator('vin')
    def validate_vin(cls, v):
        if v is not None:
            if not v.isalnum():
                raise ValueError('VIN must contain only alphanumeric characters')
            forbidden_chars = {'I', 'O', 'Q'}
            if any(char in v.upper() for char in forbidden_chars):
                raise ValueError('VIN cannot contain letters I, O, or Q')
            return v.upper()
        return v

class Vehicle(VehicleBase):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True

    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class VehicleResponse(Vehicle):
    pass

class VehicleStats(BaseModel):
    total: int
    active: int
    inactive: int
    by_make: Dict[str, int]