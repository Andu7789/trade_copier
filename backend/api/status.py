"""
Status and monitoring API endpoints
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from pydantic import BaseModel
from typing import List
from datetime import datetime
import asyncio
import json

from database.db_manager import ActivityLogDB, AccountDB
from main import get_trade_copier_service


router = APIRouter()


class ActivityLogResponse(BaseModel):
    id: int
    account_id: int | None
    level: str
    message: str
    details: str | None
    timestamp: datetime

    class Config:
        from_attributes = True


class SystemStatus(BaseModel):
    is_running: bool
    total_accounts: int
    active_accounts: int
    master_account_id: int | None
    uptime: str


@router.get("/logs", response_model=List[ActivityLogResponse])
async def get_activity_logs(limit: int = 100):
    """Get recent activity logs"""
    logs = await ActivityLogDB.get_recent(limit)
    return logs


@router.get("/logs/account/{account_id}", response_model=List[ActivityLogResponse])
async def get_account_logs(account_id: int, limit: int = 50):
    """Get logs for specific account"""
    logs = await ActivityLogDB.get_by_account(account_id, limit)
    return logs


@router.get("/system", response_model=SystemStatus)
async def get_system_status():
    """Get system status"""
    service = get_trade_copier_service()

    accounts = await AccountDB.get_all()
    active_accounts = [a for a in accounts if a.status == "active"]
    master = await AccountDB.get_master()

    return SystemStatus(
        is_running=service.is_running,
        total_accounts=len(accounts),
        active_accounts=len(active_accounts),
        master_account_id=master.id if master else None,
        uptime="N/A"  # TODO: Calculate actual uptime
    )


# WebSocket for real-time updates
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass


manager = ConnectionManager()


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time updates"""
    await manager.connect(websocket)

    try:
        while True:
            # Keep connection alive and send periodic updates
            service = get_trade_copier_service()

            # Get current status
            accounts = await AccountDB.get_all()

            status_data = {
                "type": "status_update",
                "timestamp": datetime.utcnow().isoformat(),
                "accounts": [
                    {
                        "id": acc.id,
                        "account_number": acc.account_number,
                        "status": acc.status,
                        "balance": acc.balance,
                        "equity": acc.equity,
                        "is_master": acc.is_master
                    }
                    for acc in accounts
                ]
            }

            await websocket.send_json(status_data)
            await asyncio.sleep(2)  # Send updates every 2 seconds

    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        manager.disconnect(websocket)
