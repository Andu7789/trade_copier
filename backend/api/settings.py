"""
Settings API endpoints
"""
from fastapi import APIRouter
from pydantic import BaseModel


router = APIRouter()


class SettingsResponse(BaseModel):
    check_interval: float = 1.0
    max_reconnect_attempts: int = 3
    reconnect_delay: int = 5


@router.get("/", response_model=SettingsResponse)
async def get_settings():
    """Get application settings"""
    return SettingsResponse()


@router.put("/")
async def update_settings(settings: SettingsResponse):
    """Update application settings"""
    # TODO: Implement settings persistence
    return {"message": "Settings updated", "settings": settings}
