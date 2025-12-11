"""
Trade Monitor - Monitors master account for trade changes
"""
import asyncio
from typing import Dict, Set, Optional
from datetime import datetime

from core.mt5_manager import MT5Manager
from database.db_manager import TradeDB, ActivityLogDB
from utils.logger import logger


class TradeSnapshot:
    """Represents a snapshot of a trade"""

    def __init__(self, ticket: int, symbol: str, trade_type: str, volume: float,
                 price_open: float, sl: float, tp: float, profit: float):
        self.ticket = ticket
        self.symbol = symbol
        self.trade_type = trade_type
        self.volume = volume
        self.price_open = price_open
        self.sl = sl
        self.tp = tp
        self.profit = profit

    def __eq__(self, other):
        if not isinstance(other, TradeSnapshot):
            return False
        return (self.ticket == other.ticket and
                self.symbol == other.symbol and
                self.trade_type == other.trade_type and
                self.volume == other.volume and
                self.sl == other.sl and
                self.tp == other.tp)

    def sl_tp_changed(self, other) -> bool:
        """Check if SL or TP changed"""
        return self.sl != other.sl or self.tp != other.tp


class TradeMonitor:
    """Monitors master account for trade changes"""

    def __init__(self, mt5_manager: MT5Manager):
        self.mt5_manager = mt5_manager
        self.master_account_id: Optional[int] = None
        self.current_trades: Dict[int, TradeSnapshot] = {}
        self.is_running = False
        self.monitor_task: Optional[asyncio.Task] = None
        self.callbacks = {
            'on_trade_opened': [],
            'on_trade_closed': [],
            'on_trade_modified': []
        }

    def register_callback(self, event: str, callback):
        """Register callback for trade events"""
        if event in self.callbacks:
            self.callbacks[event].append(callback)

    async def start(self, master_account_id: int, check_interval: float = 1.0):
        """Start monitoring master account"""
        self.master_account_id = master_account_id
        self.is_running = True
        self.monitor_task = asyncio.create_task(self._monitor_loop(check_interval))
        logger.info(f"Trade monitor started for account {master_account_id}")

    async def stop(self):
        """Stop monitoring"""
        self.is_running = False
        if self.monitor_task:
            self.monitor_task.cancel()
            try:
                await self.monitor_task
            except asyncio.CancelledError:
                pass
        logger.info("Trade monitor stopped")

    async def _monitor_loop(self, check_interval: float):
        """Main monitoring loop"""
        while self.is_running:
            try:
                await self._check_trades()
                await asyncio.sleep(check_interval)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in monitor loop: {e}")
                await asyncio.sleep(check_interval)

    async def _check_trades(self):
        """Check for trade changes"""
        try:
            # Get master account
            master_account = self.mt5_manager.get_account(self.master_account_id)
            if not master_account or not master_account.is_connected:
                return

            # Get current positions
            positions = await master_account.get_positions()

            # Convert to snapshots
            new_trades = {
                pos['ticket']: TradeSnapshot(
                    ticket=pos['ticket'],
                    symbol=pos['symbol'],
                    trade_type=pos['type'],
                    volume=pos['volume'],
                    price_open=pos['price_open'],
                    sl=pos['sl'],
                    tp=pos['tp'],
                    profit=pos['profit']
                )
                for pos in positions
            }

            # Find new tickets
            current_tickets = set(self.current_trades.keys())
            new_tickets = set(new_trades.keys())

            # Detect new trades
            opened_tickets = new_tickets - current_tickets
            for ticket in opened_tickets:
                trade = new_trades[ticket]
                logger.info(f"🆕 New trade detected: {ticket} - {trade.symbol} {trade.trade_type} {trade.volume}")
                await self._notify_trade_opened(trade)

            # Detect closed trades
            closed_tickets = current_tickets - new_tickets
            for ticket in closed_tickets:
                trade = self.current_trades[ticket]
                logger.info(f"❌ Trade closed: {ticket} - {trade.symbol}")
                await self._notify_trade_closed(trade)

            # Detect modified trades
            for ticket in current_tickets & new_tickets:
                old_trade = self.current_trades[ticket]
                new_trade = new_trades[ticket]

                if old_trade.sl_tp_changed(new_trade):
                    logger.info(f"📝 Trade modified: {ticket} - SL: {new_trade.sl}, TP: {new_trade.tp}")
                    await self._notify_trade_modified(new_trade)

            # Update current trades
            self.current_trades = new_trades

        except Exception as e:
            logger.error(f"Error checking trades: {e}")

    async def _notify_trade_opened(self, trade: TradeSnapshot):
        """Notify callbacks about opened trade"""
        for callback in self.callbacks['on_trade_opened']:
            try:
                await callback(trade)
            except Exception as e:
                logger.error(f"Error in trade_opened callback: {e}")

    async def _notify_trade_closed(self, trade: TradeSnapshot):
        """Notify callbacks about closed trade"""
        for callback in self.callbacks['on_trade_closed']:
            try:
                await callback(trade)
            except Exception as e:
                logger.error(f"Error in trade_closed callback: {e}")

    async def _notify_trade_modified(self, trade: TradeSnapshot):
        """Notify callbacks about modified trade"""
        for callback in self.callbacks['on_trade_modified']:
            try:
                await callback(trade)
            except Exception as e:
                logger.error(f"Error in trade_modified callback: {e}")
