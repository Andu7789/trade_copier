"""
Trade Copier Service - Main service that orchestrates everything
"""
import asyncio
from typing import Optional

from core.mt5_manager import MT5Manager
from core.trade_monitor import TradeMonitor, TradeSnapshot
from core.trade_replicator import TradeReplicator
from database.db_manager import AccountDB, ActivityLogDB
from utils.logger import logger


class TradeCopierService:
    """Main trade copier service"""

    def __init__(self):
        self.mt5_manager = MT5Manager()
        self.trade_monitor = TradeMonitor(self.mt5_manager)
        self.trade_replicator = TradeReplicator(self.mt5_manager)
        self.is_running = False

        # Register callbacks
        self.trade_monitor.register_callback('on_trade_opened', self._handle_trade_opened)
        self.trade_monitor.register_callback('on_trade_closed', self._handle_trade_closed)
        self.trade_monitor.register_callback('on_trade_modified', self._handle_trade_modified)

        logger.info("Trade Copier Service initialized")

    async def start(self):
        """Start the trade copier service"""
        try:
            logger.info("🚀 Starting Trade Copier Service...")

            # Load all accounts from database
            accounts = await AccountDB.get_all()

            # Connect all accounts
            for account in accounts:
                await self.connect_account(account.id)

            # Find and start monitoring master account
            master = await AccountDB.get_master()
            if master:
                await self.trade_monitor.start(master.id)
                logger.info(f"✅ Monitoring master account: {master.account_number}")
            else:
                logger.warning("⚠️ No master account configured")

            self.is_running = True
            logger.info("✅ Trade Copier Service started successfully")

        except Exception as e:
            logger.error(f"Failed to start Trade Copier Service: {e}")
            raise

    async def stop(self):
        """Stop the trade copier service"""
        try:
            logger.info("Stopping Trade Copier Service...")

            # Stop monitoring
            await self.trade_monitor.stop()

            # Disconnect all accounts
            await self.mt5_manager.disconnect_all()

            self.is_running = False
            logger.info("✅ Trade Copier Service stopped")

        except Exception as e:
            logger.error(f"Error stopping Trade Copier Service: {e}")

    async def connect_account(self, account_id: int) -> bool:
        """Connect an account to MT5"""
        try:
            account = await AccountDB.get_by_id(account_id)
            if not account:
                logger.error(f"Account {account_id} not found")
                return False

            # Connect to MT5
            success = await self.mt5_manager.add_account(
                account.id,
                account.login,
                account.password,
                account.server
            )

            if success:
                # Update account info
                await self.update_account_info(account_id)

                # Update status
                await AccountDB.update(account_id, {
                    "status": "active",
                    "last_connected": asyncio.get_event_loop().time()
                })

                await ActivityLogDB.create({
                    "account_id": account_id,
                    "level": "INFO",
                    "message": f"Account connected: {account.account_number}"
                })

                logger.info(f"✅ Account {account.account_number} connected")
                return True
            else:
                await AccountDB.update(account_id, {"status": "error"})
                await ActivityLogDB.create({
                    "account_id": account_id,
                    "level": "ERROR",
                    "message": f"Failed to connect account: {account.account_number}"
                })
                return False

        except Exception as e:
            logger.error(f"Error connecting account {account_id}: {e}")
            return False

    async def disconnect_account(self, account_id: int):
        """Disconnect an account"""
        await self.mt5_manager.remove_account(account_id)
        await AccountDB.update(account_id, {"status": "stopped"})
        logger.info(f"Account {account_id} disconnected")

    async def update_account_info(self, account_id: int):
        """Update account information from MT5"""
        try:
            mt5_account = self.mt5_manager.get_account(account_id)
            if not mt5_account or not mt5_account.is_connected:
                return

            info = await mt5_account.get_account_info()
            if info:
                await AccountDB.update(account_id, {
                    "balance": info['balance'],
                    "equity": info['equity'],
                    "margin": info['margin'],
                    "margin_free": info['margin_free']
                })

        except Exception as e:
            logger.error(f"Error updating account info for {account_id}: {e}")

    async def _handle_trade_opened(self, trade: TradeSnapshot):
        """Handle new trade from master"""
        logger.info(f"📥 Handling opened trade: {trade.ticket}")
        await self.trade_replicator.replicate_open(trade)

    async def _handle_trade_closed(self, trade: TradeSnapshot):
        """Handle closed trade from master"""
        logger.info(f"📥 Handling closed trade: {trade.ticket}")
        await self.trade_replicator.replicate_close(trade)

    async def _handle_trade_modified(self, trade: TradeSnapshot):
        """Handle modified trade from master"""
        logger.info(f"📥 Handling modified trade: {trade.ticket}")
        await self.trade_replicator.replicate_modify(trade)

    async def pause_account(self, account_id: int):
        """Pause an account (stop copying, keep positions)"""
        await AccountDB.update(account_id, {"status": "paused"})
        await ActivityLogDB.create({
            "account_id": account_id,
            "level": "INFO",
            "message": "Account paused"
        })
        logger.info(f"Account {account_id} paused")

    async def resume_account(self, account_id: int):
        """Resume an account"""
        await AccountDB.update(account_id, {"status": "active"})
        await ActivityLogDB.create({
            "account_id": account_id,
            "level": "INFO",
            "message": "Account resumed"
        })
        logger.info(f"Account {account_id} resumed")

    async def stop_account(self, account_id: int, close_positions: bool = False):
        """Stop an account"""
        if close_positions:
            # TODO: Close all open positions
            pass

        await self.disconnect_account(account_id)
        await ActivityLogDB.create({
            "account_id": account_id,
            "level": "INFO",
            "message": "Account stopped"
        })
