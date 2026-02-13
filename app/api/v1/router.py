from fastapi import APIRouter

from app.api.v1.auth import router as auth_router
from app.api.v1.buses import router as buses_router
from app.api.v1.tickets import router as tickets_router

api_router = APIRouter()

api_router.include_router(auth_router, prefix="/auth", tags=["auth"])
api_router.include_router(buses_router, prefix="/buses", tags=["buses"])
api_router.include_router(tickets_router, prefix="/tickets", tags=["tickets"])
