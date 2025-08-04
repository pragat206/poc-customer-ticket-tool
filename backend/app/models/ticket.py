from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum

class TicketStatus(str, enum.Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    PENDING_CUSTOMER = "pending_customer"
    RESOLVED = "resolved"
    CLOSED = "closed"
    CANCELLED = "cancelled"

class TicketPriority(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"

class TicketCategory(str, enum.Enum):
    HARDWARE_ISSUE = "hardware_issue"
    SOFTWARE_ISSUE = "software_issue"
    NETWORK_ISSUE = "network_issue"
    PERFORMANCE_ISSUE = "performance_issue"
    OTHER = "other"

class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)
    ticket_number = Column(String, unique=True, index=True, nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    status = Column(Enum(TicketStatus), default=TicketStatus.OPEN)
    priority = Column(Enum(TicketPriority), default=TicketPriority.MEDIUM)
    category = Column(Enum(TicketCategory), default=TicketCategory.OTHER)
    
    # Foreign Keys
    customer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    assigned_to = Column(Integer, ForeignKey("users.id"), nullable=True)
    laptop_id = Column(Integer, ForeignKey("laptops.id"), nullable=True)
    
    # Additional fields
    estimated_resolution_time = Column(DateTime(timezone=True), nullable=True)
    actual_resolution_time = Column(DateTime(timezone=True), nullable=True)
    customer_satisfaction_rating = Column(Integer, nullable=True)  # 1-5 scale
    internal_notes = Column(Text, nullable=True)
    is_urgent = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    closed_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    customer = relationship("User", foreign_keys=[customer_id], back_populates="tickets")
    assigned_technician = relationship("User", foreign_keys=[assigned_to], back_populates="assigned_tickets")
    laptop = relationship("Laptop", back_populates="tickets")

    def __repr__(self):
        return f"<Ticket(id={self.id}, ticket_number='{self.ticket_number}', status='{self.status}')>"