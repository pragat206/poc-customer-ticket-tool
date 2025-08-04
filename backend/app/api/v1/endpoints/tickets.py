from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import uuid

from app.core.database import get_db
from app.core.security import verify_token
from app.models.ticket import Ticket, TicketStatus, TicketPriority, TicketCategory
from app.models.user import User, UserRole
from app.schemas.ticket import TicketCreate, TicketUpdate, TicketResponse, TicketStatusUpdate

router = APIRouter()

def get_current_user(token: str = Depends(verify_token)):
    return token

def require_admin_or_technician(current_user: dict = Depends(get_current_user)):
    if current_user["role"] not in [UserRole.ADMIN, UserRole.TECHNICIAN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    return current_user

def require_admin(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user

@router.post("/", response_model=TicketResponse)
async def create_ticket(
    ticket_data: TicketCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new ticket"""
    # Generate unique ticket number
    ticket_number = f"TKT-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8].upper()}"
    
    # Create ticket
    db_ticket = Ticket(
        ticket_number=ticket_number,
        title=ticket_data.title,
        description=ticket_data.description,
        category=ticket_data.category,
        priority=ticket_data.priority,
        customer_id=current_user["user_id"],
        laptop_id=ticket_data.laptop_id
    )
    
    db.add(db_ticket)
    db.commit()
    db.refresh(db_ticket)
    
    return db_ticket

@router.get("/", response_model=List[TicketResponse])
async def get_tickets(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status: Optional[TicketStatus] = None,
    priority: Optional[TicketPriority] = None,
    category: Optional[TicketCategory] = None
):
    """Get tickets based on user role and filters"""
    query = db.query(Ticket)
    
    # Filter by user role
    if current_user["role"] == UserRole.CUSTOMER:
        query = query.filter(Ticket.customer_id == current_user["user_id"])
    elif current_user["role"] == UserRole.TECHNICIAN:
        query = query.filter(Ticket.assigned_to == current_user["user_id"])
    
    # Apply filters
    if status:
        query = query.filter(Ticket.status == status)
    if priority:
        query = query.filter(Ticket.priority == priority)
    if category:
        query = query.filter(Ticket.category == category)
    
    tickets = query.offset(skip).limit(limit).all()
    return tickets

@router.get("/{ticket_id}", response_model=TicketResponse)
async def get_ticket(
    ticket_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific ticket"""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    # Check access permissions
    if current_user["role"] == UserRole.CUSTOMER and ticket.customer_id != current_user["user_id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    return ticket

@router.put("/{ticket_id}", response_model=TicketResponse)
async def update_ticket(
    ticket_id: int,
    ticket_data: TicketUpdate,
    current_user: dict = Depends(require_admin_or_technician),
    db: Session = Depends(get_db)
):
    """Update a ticket (admin/technician only)"""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    # Update fields
    update_data = ticket_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(ticket, field, value)
    
    db.commit()
    db.refresh(ticket)
    
    return ticket

@router.patch("/{ticket_id}/status", response_model=TicketResponse)
async def update_ticket_status(
    ticket_id: int,
    status_data: TicketStatusUpdate,
    current_user: dict = Depends(require_admin_or_technician),
    db: Session = Depends(get_db)
):
    """Update ticket status (admin/technician only)"""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    # Update status and related fields
    ticket.status = status_data.status
    if status_data.internal_notes:
        ticket.internal_notes = status_data.internal_notes
    if status_data.customer_satisfaction_rating:
        ticket.customer_satisfaction_rating = status_data.customer_satisfaction_rating
    
    # Set resolution time if status is resolved
    if status_data.status == TicketStatus.RESOLVED:
        ticket.actual_resolution_time = datetime.utcnow()
    elif status_data.status == TicketStatus.CLOSED:
        ticket.closed_at = datetime.utcnow()
    
    db.commit()
    db.refresh(ticket)
    
    return ticket

@router.post("/{ticket_id}/assign/{technician_id}")
async def assign_ticket(
    ticket_id: int,
    technician_id: int,
    current_user: dict = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Assign ticket to technician (admin only)"""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    technician = db.query(User).filter(User.id == technician_id, User.role == UserRole.TECHNICIAN).first()
    if not technician:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Technician not found"
        )
    
    ticket.assigned_to = technician_id
    ticket.status = TicketStatus.IN_PROGRESS
    db.commit()
    
    return {"message": f"Ticket {ticket.ticket_number} assigned to {technician.full_name}"}

@router.get("/dashboard/stats")
async def get_ticket_stats(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get ticket statistics for dashboard"""
    query = db.query(Ticket)
    
    # Filter by user role
    if current_user["role"] == UserRole.CUSTOMER:
        query = query.filter(Ticket.customer_id == current_user["user_id"])
    elif current_user["role"] == UserRole.TECHNICIAN:
        query = query.filter(Ticket.assigned_to == current_user["user_id"])
    
    total_tickets = query.count()
    open_tickets = query.filter(Ticket.status == TicketStatus.OPEN).count()
    in_progress_tickets = query.filter(Ticket.status == TicketStatus.IN_PROGRESS).count()
    resolved_tickets = query.filter(Ticket.status == TicketStatus.RESOLVED).count()
    closed_tickets = query.filter(Ticket.status == TicketStatus.CLOSED).count()
    
    return {
        "total": total_tickets,
        "open": open_tickets,
        "in_progress": in_progress_tickets,
        "resolved": resolved_tickets,
        "closed": closed_tickets
    }