"""
Account management API endpoints
"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

from database.db_manager import AccountDB, ActivityLogDB
from utils.encryption import encryption
from main import get_trade_copier_service


router = APIRouter()


class AccountCreate(BaseModel):
    account_number: int
    server: str
    login: int
    password: str
    is_master: bool = False
    lot_multiplier: float = 1.0
    max_lot_size: float = 100.0
    min_lot_size: float = 0.01


class AccountUpdate(BaseModel):
    lot_multiplier: Optional[float] = None
    max_lot_size: Optional[float] = None
    min_lot_size: Optional[float] = None
    status: Optional[str] = None


class AccountResponse(BaseModel):
    id: int
    account_number: int
    server: str
    login: int
    is_master: bool
    lot_multiplier: float
    max_lot_size: float
    min_lot_size: float
    status: str
    balance: float
    equity: float
    margin: float
    margin_free: float
    last_connected: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True


@router.get("/", response_model=List[AccountResponse])
async def get_accounts():
    """Get all accounts"""
    accounts = await AccountDB.get_all()
    return accounts


@router.get("/{account_id}", response_model=AccountResponse)
async def get_account(account_id: int):
    """Get account by ID"""
    account = await AccountDB.get_by_id(account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    return account


@router.post("/", response_model=AccountResponse)
async def create_account(account_data: AccountCreate):
    """Create new account"""
    try:
        # Encrypt password
        encrypted_password = encryption.encrypt(account_data.password)

        # Create account
        account = await AccountDB.create({
            "account_number": account_data.account_number,
            "server": account_data.server,
            "login": account_data.login,
            "password": encrypted_password,
            "is_master": account_data.is_master,
            "lot_multiplier": account_data.lot_multiplier,
            "max_lot_size": account_data.max_lot_size,
            "min_lot_size": account_data.min_lot_size,
            "status": "stopped"
        })

        await ActivityLogDB.create({
            "account_id": account.id,
            "level": "INFO",
            "message": f"Account created: {account.account_number}"
        })

        return account

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{account_id}", response_model=AccountResponse)
async def update_account(account_id: int, update_data: AccountUpdate):
    """Update account settings"""
    account = await AccountDB.get_by_id(account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    # Build update dict
    update_dict = {}
    if update_data.lot_multiplier is not None:
        update_dict["lot_multiplier"] = update_data.lot_multiplier
    if update_data.max_lot_size is not None:
        update_dict["max_lot_size"] = update_data.max_lot_size
    if update_data.min_lot_size is not None:
        update_dict["min_lot_size"] = update_data.min_lot_size
    if update_data.status is not None:
        update_dict["status"] = update_data.status

    updated_account = await AccountDB.update(account_id, update_dict)

    await ActivityLogDB.create({
        "account_id": account_id,
        "level": "INFO",
        "message": "Account settings updated"
    })

    return updated_account


@router.delete("/{account_id}")
async def delete_account(account_id: int):
    """Delete account"""
    service = get_trade_copier_service()

    # Disconnect if connected
    await service.disconnect_account(account_id)

    # Delete from database
    success = await AccountDB.delete(account_id)
    if not success:
        raise HTTPException(status_code=404, detail="Account not found")

    return {"message": "Account deleted successfully"}


@router.post("/{account_id}/connect")
async def connect_account(account_id: int):
    """Connect account to MT5"""
    service = get_trade_copier_service()

    success = await service.connect_account(account_id)
    if not success:
        raise HTTPException(status_code=400, detail="Failed to connect account")

    return {"message": "Account connected successfully"}


@router.post("/{account_id}/disconnect")
async def disconnect_account(account_id: int):
    """Disconnect account from MT5"""
    service = get_trade_copier_service()

    await service.disconnect_account(account_id)
    return {"message": "Account disconnected successfully"}


@router.post("/{account_id}/pause")
async def pause_account(account_id: int):
    """Pause account (stop copying, keep positions)"""
    service = get_trade_copier_service()

    await service.pause_account(account_id)
    return {"message": "Account paused"}


@router.post("/{account_id}/resume")
async def resume_account(account_id: int):
    """Resume account"""
    service = get_trade_copier_service()

    await service.resume_account(account_id)
    return {"message": "Account resumed"}


@router.post("/{account_id}/stop")
async def stop_account(account_id: int, close_positions: bool = False):
    """Stop account"""
    service = get_trade_copier_service()

    await service.stop_account(account_id, close_positions)
    return {"message": "Account stopped"}


@router.get("/{account_id}/refresh")
async def refresh_account_info(account_id: int):
    """Refresh account information from MT5"""
    service = get_trade_copier_service()

    await service.update_account_info(account_id)

    account = await AccountDB.get_by_id(account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    return account
