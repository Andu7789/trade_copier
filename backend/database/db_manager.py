"""
Database manager
"""
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import select, update, delete
from typing import List, Optional
from contextlib import asynccontextmanager

from database.models import Base, Account, Trade, ActivityLog, AppSettings, AccountStatus
from utils.config import settings
from utils.logger import logger


# Create async engine
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=False,
    future=True
)

# Create session factory
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)


async def init_db():
    """Initialize database"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database initialized")


@asynccontextmanager
async def get_db():
    """Get database session"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception as e:
            await session.rollback()
            raise e


class AccountDB:
    """Account database operations"""

    @staticmethod
    async def create(account_data: dict) -> Account:
        """Create new account"""
        async with get_db() as db:
            account = Account(**account_data)
            db.add(account)
            await db.flush()
            await db.refresh(account)
            logger.info(f"Account created: {account.account_number}")
            return account

    @staticmethod
    async def get_all() -> List[Account]:
        """Get all accounts"""
        async with get_db() as db:
            result = await db.execute(select(Account))
            return result.scalars().all()

    @staticmethod
    async def get_by_id(account_id: int) -> Optional[Account]:
        """Get account by ID"""
        async with get_db() as db:
            result = await db.execute(select(Account).where(Account.id == account_id))
            return result.scalar_one_or_none()

    @staticmethod
    async def get_master() -> Optional[Account]:
        """Get master account"""
        async with get_db() as db:
            result = await db.execute(select(Account).where(Account.is_master == True))
            return result.scalar_one_or_none()

    @staticmethod
    async def get_slaves() -> List[Account]:
        """Get all slave accounts"""
        async with get_db() as db:
            result = await db.execute(select(Account).where(Account.is_master == False))
            return result.scalars().all()

    @staticmethod
    async def get_active_slaves() -> List[Account]:
        """Get active slave accounts"""
        async with get_db() as db:
            result = await db.execute(
                select(Account).where(
                    Account.is_master == False,
                    Account.status == AccountStatus.ACTIVE.value
                )
            )
            return result.scalars().all()

    @staticmethod
    async def update(account_id: int, update_data: dict) -> Optional[Account]:
        """Update account"""
        async with get_db() as db:
            await db.execute(
                update(Account).where(Account.id == account_id).values(**update_data)
            )
            return await AccountDB.get_by_id(account_id)

    @staticmethod
    async def delete(account_id: int) -> bool:
        """Delete account"""
        async with get_db() as db:
            result = await db.execute(delete(Account).where(Account.id == account_id))
            logger.info(f"Account deleted: ID {account_id}")
            return result.rowcount > 0


class TradeDB:
    """Trade database operations"""

    @staticmethod
    async def create(trade_data: dict) -> Trade:
        """Create new trade"""
        async with get_db() as db:
            trade = Trade(**trade_data)
            db.add(trade)
            await db.flush()
            await db.refresh(trade)
            return trade

    @staticmethod
    async def get_open_trades(account_id: int) -> List[Trade]:
        """Get open trades for account"""
        async with get_db() as db:
            result = await db.execute(
                select(Trade).where(
                    Trade.account_id == account_id,
                    Trade.is_open == True
                )
            )
            return result.scalars().all()

    @staticmethod
    async def get_by_ticket(account_id: int, ticket: int) -> Optional[Trade]:
        """Get trade by ticket"""
        async with get_db() as db:
            result = await db.execute(
                select(Trade).where(
                    Trade.account_id == account_id,
                    Trade.ticket == ticket
                )
            )
            return result.scalar_one_or_none()

    @staticmethod
    async def update(trade_id: int, update_data: dict) -> Optional[Trade]:
        """Update trade"""
        async with get_db() as db:
            await db.execute(
                update(Trade).where(Trade.id == trade_id).values(**update_data)
            )
            result = await db.execute(select(Trade).where(Trade.id == trade_id))
            return result.scalar_one_or_none()

    @staticmethod
    async def get_all_trades(limit: int = 100) -> List[Trade]:
        """Get all recent trades"""
        async with get_db() as db:
            result = await db.execute(
                select(Trade).order_by(Trade.created_at.desc()).limit(limit)
            )
            return result.scalars().all()


class ActivityLogDB:
    """Activity log database operations"""

    @staticmethod
    async def create(log_data: dict) -> ActivityLog:
        """Create log entry"""
        async with get_db() as db:
            log = ActivityLog(**log_data)
            db.add(log)
            await db.flush()
            return log

    @staticmethod
    async def get_recent(limit: int = 100) -> List[ActivityLog]:
        """Get recent logs"""
        async with get_db() as db:
            result = await db.execute(
                select(ActivityLog).order_by(ActivityLog.timestamp.desc()).limit(limit)
            )
            return result.scalars().all()

    @staticmethod
    async def get_by_account(account_id: int, limit: int = 50) -> List[ActivityLog]:
        """Get logs for specific account"""
        async with get_db() as db:
            result = await db.execute(
                select(ActivityLog)
                .where(ActivityLog.account_id == account_id)
                .order_by(ActivityLog.timestamp.desc())
                .limit(limit)
            )
            return result.scalars().all()
