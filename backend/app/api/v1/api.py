from fastapi import APIRouter
from app.api.v1.endpoints import auth, users, tickets, laptops, admin

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(tickets.router, prefix="/tickets", tags=["tickets"])
api_router.include_router(laptops.router, prefix="/laptops", tags=["laptops"])
api_router.include_router(admin.router, prefix="/admin", tags=["admin"])