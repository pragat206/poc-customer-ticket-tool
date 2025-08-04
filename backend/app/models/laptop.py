from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base

class Laptop(Base):
    __tablename__ = "laptops"

    id = Column(Integer, primary_key=True, index=True)
    serial_number = Column(String, unique=True, index=True, nullable=False)
    model = Column(String, nullable=False)
    brand = Column(String, nullable=False)
    specifications = Column(Text, nullable=True)  # JSON string for specs
    rental_status = Column(String, default="available")  # available, rented, maintenance
    customer_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    is_active = Column(Boolean, default=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    customer = relationship("User", backref="rented_laptops")
    tickets = relationship("Ticket", back_populates="laptop")

    def __repr__(self):
        return f"<Laptop(id={self.id}, serial_number='{self.serial_number}', model='{self.model}')>"