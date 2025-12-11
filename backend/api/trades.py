"""
Trade viewing API endpoints
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

from database.db_manager import TradeDB


router = APIRouter()


class TradeResponse(BaseModel):
    id: int
    account_id: int
    master_trade_id: Optional[int]
    ticket: int
    symbol: str
    trade_type: str
    volume: float
    open_price: float
    current_price: float
    sl: float
    tp: float
    open_time: datetime
    close_time: Optional[datetime]
    profit: float
    commission: float
    swap: float
    is_open: bool
    created_at: datetime

    class Config:
        from_attributes = True


@router.get("/", response_model=List[TradeResponse])
async def get_all_trades(limit: int = 100):
    """Get all recent trades"""
    trades = await TradeDB.get_all_trades(limit)
    return trades


@router.get("/account/{account_id}", response_model=List[TradeResponse])
async def get_account_trades(account_id: int):
    """Get open trades for an account"""
    trades = await TradeDB.get_open_trades(account_id)
    return trades


@router.get("/account/{account_id}/ticket/{ticket}", response_model=TradeResponse)
async def get_trade_by_ticket(account_id: int, ticket: int):
    """Get trade by ticket number"""
    trade = await TradeDB.get_by_ticket(account_id, ticket)
    if not trade:
        raise HTTPException(status_code=404, detail="Trade not found")
    return trade
