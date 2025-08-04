from pydantic import BaseModel, validator
from typing import Optional
from datetime import datetime
from app.models.ticket import TicketStatus, TicketPriority, TicketCategory

class TicketBase(BaseModel):
    title: str
    description: str
    category: TicketCategory = TicketCategory.OTHER
    priority: TicketPriority = TicketPriority.MEDIUM
    laptop_id: Optional[int] = None

    @validator('title')
    def validate_title(cls, v):
        if len(v.strip()) < 5:
            raise ValueError('Title must be at least 5 characters long')
        return v.strip()

    @validator('description')
    def validate_description(cls, v):
        if len(v.strip()) < 10:
            raise ValueError('Description must be at least 10 characters long')
        return v.strip()

class TicketCreate(TicketBase):
    pass

class TicketUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[TicketCategory] = None
    priority: Optional[TicketPriority] = None
    laptop_id: Optional[int] = None
    internal_notes: Optional[str] = None
    estimated_resolution_time: Optional[datetime] = None

class TicketStatusUpdate(BaseModel):
    status: TicketStatus
    internal_notes: Optional[str] = None
    customer_satisfaction_rating: Optional[int] = None

    @validator('customer_satisfaction_rating')
    def validate_rating(cls, v):
        if v is not None and (v < 1 or v > 5):
            raise ValueError('Rating must be between 1 and 5')
        return v

class TicketResponse(TicketBase):
    id: int
    ticket_number: str
    status: TicketStatus
    customer_id: int
    assigned_to: Optional[int] = None
    estimated_resolution_time: Optional[datetime] = None
    actual_resolution_time: Optional[datetime] = None
    customer_satisfaction_rating: Optional[int] = None
    internal_notes: Optional[str] = None
    is_urgent: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    closed_at: Optional[datetime] = None

    class Config:
        from_attributes = True