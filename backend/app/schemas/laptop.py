from pydantic import BaseModel, validator
from typing import Optional
from datetime import datetime

class LaptopBase(BaseModel):
    serial_number: str
    model: str
    brand: str
    specifications: Optional[str] = None
    notes: Optional[str] = None

    @validator('serial_number')
    def validate_serial_number(cls, v):
        if len(v.strip()) < 3:
            raise ValueError('Serial number must be at least 3 characters long')
        return v.strip()

    @validator('model')
    def validate_model(cls, v):
        if len(v.strip()) < 2:
            raise ValueError('Model must be at least 2 characters long')
        return v.strip()

    @validator('brand')
    def validate_brand(cls, v):
        if len(v.strip()) < 2:
            raise ValueError('Brand must be at least 2 characters long')
        return v.strip()

class LaptopCreate(LaptopBase):
    pass

class LaptopUpdate(BaseModel):
    model: Optional[str] = None
    brand: Optional[str] = None
    specifications: Optional[str] = None
    rental_status: Optional[str] = None
    customer_id: Optional[int] = None
    notes: Optional[str] = None
    is_active: Optional[bool] = None

class LaptopResponse(LaptopBase):
    id: int
    rental_status: str
    customer_id: Optional[int] = None
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True