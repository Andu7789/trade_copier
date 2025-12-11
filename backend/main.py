"""
MT5 Trade Copier - Main Application Entry Point
"""
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn

from api import accounts, trades, settings, status
from core.trade_copier_service import TradeCopierService
from database.db_manager import init_db
from utils.config import settings as app_settings


# Global service instance
trade_copier_service: TradeCopierService = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    global trade_copier_service

    # Startup
    print("🚀 Starting MT5 Trade Copier...")
    await init_db()
    trade_copier_service = TradeCopierService()
    await trade_copier_service.start()
    print("✅ Trade Copier Service Started")

    yield

    # Shutdown
    print("🛑 Shutting down MT5 Trade Copier...")
    if trade_copier_service:
        await trade_copier_service.stop()
    print("✅ Trade Copier Service Stopped")


app = FastAPI(
    title="MT5 Trade Copier",
    description="Professional MetaTrader 5 Trade Copying System",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=app_settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(accounts.router, prefix="/api/accounts", tags=["Accounts"])
app.include_router(trades.router, prefix="/api/trades", tags=["Trades"])
app.include_router(settings.router, prefix="/api/settings", tags=["Settings"])
app.include_router(status.router, prefix="/api/status", tags=["Status"])


@app.get("/")
async def root():
    return {
        "message": "MT5 Trade Copier API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


def get_trade_copier_service() -> TradeCopierService:
    """Dependency to get trade copier service"""
    return trade_copier_service


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
