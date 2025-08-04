from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.core.database import get_db
from app.core.security import verify_token
from app.models.laptop import Laptop
from app.models.user import User, UserRole
from app.schemas.laptop import LaptopCreate, LaptopUpdate, LaptopResponse

router = APIRouter()

def get_current_user(token: str = Depends(verify_token)):
    return token

def require_admin(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user

@router.post("/", response_model=LaptopResponse)
async def create_laptop(
    laptop_data: LaptopCreate,
    current_user: dict = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Create a new laptop (admin only)"""
    # Check if serial number already exists
    existing_laptop = db.query(Laptop).filter(Laptop.serial_number == laptop_data.serial_number).first()
    if existing_laptop:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Laptop with this serial number already exists"
        )
    
    # Create laptop
    db_laptop = Laptop(
        serial_number=laptop_data.serial_number,
        model=laptop_data.model,
        brand=laptop_data.brand,
        specifications=laptop_data.specifications,
        notes=laptop_data.notes
    )
    
    db.add(db_laptop)
    db.commit()
    db.refresh(db_laptop)
    
    return db_laptop

@router.get("/", response_model=List[LaptopResponse])
async def get_laptops(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status: Optional[str] = None,
    customer_id: Optional[int] = None
):
    """Get laptops with filters"""
    query = db.query(Laptop)
    
    # Filter by user role
    if current_user["role"] == UserRole.CUSTOMER:
        query = query.filter(Laptop.customer_id == current_user["user_id"])
    
    # Apply filters
    if status:
        query = query.filter(Laptop.rental_status == status)
    if customer_id:
        query = query.filter(Laptop.customer_id == customer_id)
    
    laptops = query.offset(skip).limit(limit).all()
    return laptops

@router.get("/{laptop_id}", response_model=LaptopResponse)
async def get_laptop(
    laptop_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific laptop"""
    laptop = db.query(Laptop).filter(Laptop.id == laptop_id).first()
    if not laptop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Laptop not found"
        )
    
    # Check access permissions for customers
    if current_user["role"] == UserRole.CUSTOMER and laptop.customer_id != current_user["user_id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    return laptop

@router.put("/{laptop_id}", response_model=LaptopResponse)
async def update_laptop(
    laptop_id: int,
    laptop_data: LaptopUpdate,
    current_user: dict = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Update laptop (admin only)"""
    laptop = db.query(Laptop).filter(Laptop.id == laptop_id).first()
    if not laptop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Laptop not found"
        )
    
    # Update fields
    update_data = laptop_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(laptop, field, value)
    
    db.commit()
    db.refresh(laptop)
    
    return laptop

@router.post("/{laptop_id}/assign/{customer_id}")
async def assign_laptop_to_customer(
    laptop_id: int,
    customer_id: int,
    current_user: dict = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Assign laptop to customer (admin only)"""
    laptop = db.query(Laptop).filter(Laptop.id == laptop_id).first()
    if not laptop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Laptop not found"
        )
    
    customer = db.query(User).filter(User.id == customer_id, User.role == UserRole.CUSTOMER).first()
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )
    
    laptop.customer_id = customer_id
    laptop.rental_status = "rented"
    db.commit()
    
    return {"message": f"Laptop {laptop.serial_number} assigned to {customer.full_name}"}

@router.post("/{laptop_id}/return")
async def return_laptop(
    laptop_id: int,
    current_user: dict = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Return laptop from customer (admin only)"""
    laptop = db.query(Laptop).filter(Laptop.id == laptop_id).first()
    if not laptop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Laptop not found"
        )
    
    laptop.customer_id = None
    laptop.rental_status = "available"
    db.commit()
    
    return {"message": f"Laptop {laptop.serial_number} returned successfully"}

@router.get("/available", response_model=List[LaptopResponse])
async def get_available_laptops(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all available laptops"""
    laptops = db.query(Laptop).filter(
        Laptop.rental_status == "available",
        Laptop.is_active == True
    ).all()
    return laptops