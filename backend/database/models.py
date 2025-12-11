"""
Database models
"""
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import enum


Base = declarative_base()


class AccountStatus(enum.Enum):
    """Account status enum"""
    ACTIVE = "active"
    PAUSED = "paused"
    STOPPED = "stopped"
    ERROR = "error"


class Account(Base):
    """MT5 Account model"""
    __tablename__ = "accounts"

    id = Column(Integer, primary_key=True, index=True)
    account_number = Column(Integer, unique=True, nullable=False, index=True)
    server = Column(String, nullable=False)
    login = Column(Integer, nullable=False)
    password = Column(String, nullable=False)  # Encrypted
    is_master = Column(Boolean, default=False, nullable=False)

    # Risk management settings
    lot_multiplier = Column(Float, default=1.0, nullable=False)
    max_lot_size = Column(Float, default=100.0, nullable=False)
    min_lot_size = Column(Float, default=0.01, nullable=False)

    # Status
    status = Column(String, default=AccountStatus.ACTIVE.value, nullable=False)
    last_connected = Column(DateTime, nullable=True)
    balance = Column(Float, default=0.0)
    equity = Column(Float, default=0.0)
    margin = Column(Float, default=0.0)
    margin_free = Column(Float, default=0.0)

    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    trades = relationship("Trade", back_populates="account", cascade="all, delete-orphan")
    logs = relationship("ActivityLog", back_populates="account", cascade="all, delete-orphan")


class Trade(Base):
    """Trade record"""
    __tablename__ = "trades"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("accounts.id"), nullable=False, index=True)
    master_trade_id = Column(Integer, nullable=True, index=True)  # Reference to master trade

    # MT5 Trade details
    ticket = Column(Integer, nullable=False, index=True)
    symbol = Column(String, nullable=False)
    trade_type = Column(String, nullable=False)  # BUY, SELL
    volume = Column(Float, nullable=False)
    open_price = Column(Float, nullable=False)
    current_price = Column(Float, default=0.0)
    sl = Column(Float, default=0.0)
    tp = Column(Float, default=0.0)
    open_time = Column(DateTime, nullable=False)
    close_time = Column(DateTime, nullable=True)
    profit = Column(Float, default=0.0)
    commission = Column(Float, default=0.0)
    swap = Column(Float, default=0.0)
    comment = Column(String, default="")

    # Status
    is_open = Column(Boolean, default=True, nullable=False)

    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    account = relationship("Account", back_populates="trades")


class ActivityLog(Base):
    """Activity and error log"""
    __tablename__ = "activity_logs"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("accounts.id"), nullable=True, index=True)
    level = Column(String, nullable=False)  # INFO, WARNING, ERROR
    message = Column(String, nullable=False)
    details = Column(String, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    # Relationships
    account = relationship("Account", back_populates="logs")


class AppSettings(Base):
    """Application settings"""
    __tablename__ = "app_settings"

    id = Column(Integer, primary_key=True, index=True)
    key = Column(String, unique=True, nullable=False, index=True)
    value = Column(String, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
