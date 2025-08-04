from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from typing import Dict, Any

from app.core.database import get_db
from app.core.security import verify_token
from app.models.user import User, UserRole
from app.models.ticket import Ticket, TicketStatus
from app.models.laptop import Laptop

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

@router.get("/dashboard")
async def get_admin_dashboard(
    current_user: dict = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Get admin dashboard statistics"""
    # User statistics
    total_users = db.query(User).count()
    total_customers = db.query(User).filter(User.role == UserRole.CUSTOMER).count()
    total_technicians = db.query(User).filter(User.role == UserRole.TECHNICIAN).count()
    active_users = db.query(User).filter(User.is_active == True).count()
    
    # Ticket statistics
    total_tickets = db.query(Ticket).count()
    open_tickets = db.query(Ticket).filter(Ticket.status == TicketStatus.OPEN).count()
    in_progress_tickets = db.query(Ticket).filter(Ticket.status == TicketStatus.IN_PROGRESS).count()
    resolved_tickets = db.query(Ticket).filter(Ticket.status == TicketStatus.RESOLVED).count()
    closed_tickets = db.query(Ticket).filter(Ticket.status == TicketStatus.CLOSED).count()
    
    # Laptop statistics
    total_laptops = db.query(Laptop).count()
    available_laptops = db.query(Laptop).filter(Laptop.rental_status == "available").count()
    rented_laptops = db.query(Laptop).filter(Laptop.rental_status == "rented").count()
    maintenance_laptops = db.query(Laptop).filter(Laptop.rental_status == "maintenance").count()
    
    # Recent activity (last 7 days)
    week_ago = datetime.utcnow() - timedelta(days=7)
    recent_tickets = db.query(Ticket).filter(Ticket.created_at >= week_ago).count()
    recent_users = db.query(User).filter(User.created_at >= week_ago).count()
    
    return {
        "users": {
            "total": total_users,
            "customers": total_customers,
            "technicians": total_technicians,
            "active": active_users,
            "recent_registrations": recent_users
        },
        "tickets": {
            "total": total_tickets,
            "open": open_tickets,
            "in_progress": in_progress_tickets,
            "resolved": resolved_tickets,
            "closed": closed_tickets,
            "recent": recent_tickets
        },
        "laptops": {
            "total": total_laptops,
            "available": available_laptops,
            "rented": rented_laptops,
            "maintenance": maintenance_laptops
        }
    }

@router.get("/analytics/tickets")
async def get_ticket_analytics(
    current_user: dict = Depends(require_admin),
    db: Session = Depends(get_db),
    days: int = 30
):
    """Get ticket analytics for the specified number of days"""
    start_date = datetime.utcnow() - timedelta(days=days)
    
    # Daily ticket creation
    daily_tickets = db.query(
        func.date(Ticket.created_at).label('date'),
        func.count(Ticket.id).label('count')
    ).filter(
        Ticket.created_at >= start_date
    ).group_by(
        func.date(Ticket.created_at)
    ).all()
    
    # Status distribution
    status_distribution = db.query(
        Ticket.status,
        func.count(Ticket.id).label('count')
    ).group_by(Ticket.status).all()
    
    # Priority distribution
    priority_distribution = db.query(
        Ticket.priority,
        func.count(Ticket.id).label('count')
    ).group_by(Ticket.priority).all()
    
    # Category distribution
    category_distribution = db.query(
        Ticket.category,
        func.count(Ticket.id).label('count')
    ).group_by(Ticket.category).all()
    
    return {
        "daily_tickets": [{"date": str(item.date), "count": item.count} for item in daily_tickets],
        "status_distribution": [{"status": item.status, "count": item.count} for item in status_distribution],
        "priority_distribution": [{"priority": item.priority, "count": item.count} for item in priority_distribution],
        "category_distribution": [{"category": item.category, "count": item.count} for item in category_distribution]
    }

@router.get("/analytics/laptops")
async def get_laptop_analytics(
    current_user: dict = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Get laptop analytics"""
    # Status distribution
    status_distribution = db.query(
        Laptop.rental_status,
        func.count(Laptop.id).label('count')
    ).group_by(Laptop.rental_status).all()
    
    # Brand distribution
    brand_distribution = db.query(
        Laptop.brand,
        func.count(Laptop.id).label('count')
    ).group_by(Laptop.brand).all()
    
    # Utilization rate
    total_laptops = db.query(Laptop).count()
    rented_laptops = db.query(Laptop).filter(Laptop.rental_status == "rented").count()
    utilization_rate = (rented_laptops / total_laptops * 100) if total_laptops > 0 else 0
    
    return {
        "status_distribution": [{"status": item.rental_status, "count": item.count} for item in status_distribution],
        "brand_distribution": [{"brand": item.brand, "count": item.count} for item in brand_distribution],
        "utilization_rate": round(utilization_rate, 2),
        "total_laptops": total_laptops,
        "rented_laptops": rented_laptops
    }

@router.get("/system/health")
async def get_system_health(
    current_user: dict = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Get system health information"""
    try:
        # Test database connection
        db.execute("SELECT 1")
        db_status = "healthy"
    except Exception as e:
        db_status = f"unhealthy: {str(e)}"
    
    # Check for critical issues
    critical_issues = []
    
    # Check for tickets without assignment for more than 24 hours
    day_ago = datetime.utcnow() - timedelta(hours=24)
    unassigned_tickets = db.query(Ticket).filter(
        Ticket.status == TicketStatus.OPEN,
        Ticket.assigned_to.is_(None),
        Ticket.created_at <= day_ago
    ).count()
    
    if unassigned_tickets > 0:
        critical_issues.append(f"{unassigned_tickets} tickets unassigned for more than 24 hours")
    
    # Check for urgent tickets
    urgent_tickets = db.query(Ticket).filter(
        Ticket.priority == "urgent",
        Ticket.status.in_([TicketStatus.OPEN, TicketStatus.IN_PROGRESS])
    ).count()
    
    if urgent_tickets > 0:
        critical_issues.append(f"{urgent_tickets} urgent tickets pending")
    
    return {
        "database": db_status,
        "critical_issues": critical_issues,
        "timestamp": datetime.utcnow().isoformat()
    }