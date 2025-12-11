"""
Trade Replicator - Replicates trades from master to slave accounts
"""
import asyncio
from typing import Dict, List, Optional
from datetime import datetime

from core.mt5_manager import MT5Manager
from core.trade_monitor import TradeSnapshot
from database.db_manager import AccountDB, TradeDB, ActivityLogDB
from database.models import AccountStatus
from utils.logger import logger


class TradeMapping:
    """Maps master trade to slave trades"""

    def __init__(self, master_ticket: int):
        self.master_ticket = master_ticket
        self.slave_tickets: Dict[int, int] = {}  # account_id -> slave_ticket


class TradeReplicator:
    """Replicates trades from master to slave accounts"""

    def __init__(self, mt5_manager: MT5Manager):
        self.mt5_manager = mt5_manager
        self.trade_mappings: Dict[int, TradeMapping] = {}  # master_ticket -> TradeMapping

    async def replicate_open(self, master_trade: TradeSnapshot):
        """Replicate trade opening to all active slaves"""
        try:
            logger.info(f"🔄 Replicating open trade: {master_trade.ticket}")

            # Get active slave accounts
            slave_accounts = await AccountDB.get_active_slaves()

            if not slave_accounts:
                logger.warning("No active slave accounts to replicate to")
                return

            # Create mapping
            mapping = TradeMapping(master_trade.master_ticket)
            self.trade_mappings[master_trade.ticket] = mapping

            # Replicate to each slave
            tasks = []
            for account in slave_accounts:
                task = self._open_trade_on_slave(account, master_trade, mapping)
                tasks.append(task)

            # Execute in parallel
            await asyncio.gather(*tasks, return_exceptions=True)

            logger.info(f"✅ Trade replication completed for {master_trade.ticket}")

        except Exception as e:
            logger.error(f"Error replicating open trade: {e}")
            await ActivityLogDB.create({
                "level": "ERROR",
                "message": f"Failed to replicate open trade {master_trade.ticket}",
                "details": str(e)
            })

    async def _open_trade_on_slave(self, account, master_trade: TradeSnapshot, mapping: TradeMapping):
        """Open trade on a slave account"""
        try:
            # Get MT5 account
            mt5_account = self.mt5_manager.get_account(account.id)
            if not mt5_account or not mt5_account.is_connected:
                logger.warning(f"Slave account {account.account_number} not connected")
                return

            # Calculate adjusted volume
            adjusted_volume = self._calculate_volume(
                master_trade.volume,
                account.lot_multiplier,
                account.max_lot_size,
                account.min_lot_size
            )

            # Open trade
            slave_ticket = await mt5_account.open_trade(
                symbol=master_trade.symbol,
                trade_type=master_trade.trade_type,
                volume=adjusted_volume,
                sl=master_trade.sl,
                tp=master_trade.tp,
                comment=f"Copy:{master_trade.ticket}"
            )

            if slave_ticket:
                # Store mapping
                mapping.slave_tickets[account.id] = slave_ticket

                # Save to database
                await TradeDB.create({
                    "account_id": account.id,
                    "master_trade_id": master_trade.ticket,
                    "ticket": slave_ticket,
                    "symbol": master_trade.symbol,
                    "trade_type": master_trade.trade_type,
                    "volume": adjusted_volume,
                    "open_price": master_trade.price_open,
                    "sl": master_trade.sl,
                    "tp": master_trade.tp,
                    "open_time": datetime.utcnow(),
                    "is_open": True
                })

                logger.info(
                    f"✅ Opened on slave {account.account_number}: "
                    f"{master_trade.symbol} {adjusted_volume} lots, ticket: {slave_ticket}"
                )

                await ActivityLogDB.create({
                    "account_id": account.id,
                    "level": "INFO",
                    "message": f"Trade opened: {master_trade.symbol} {master_trade.trade_type} {adjusted_volume} lots",
                    "details": f"Master ticket: {master_trade.ticket}, Slave ticket: {slave_ticket}"
                })
            else:
                logger.error(f"Failed to open trade on slave {account.account_number}")
                await ActivityLogDB.create({
                    "account_id": account.id,
                    "level": "ERROR",
                    "message": f"Failed to open trade: {master_trade.symbol}",
                    "details": mt5_account.last_error
                })

        except Exception as e:
            logger.error(f"Error opening trade on slave {account.account_number}: {e}")

    async def replicate_close(self, master_trade: TradeSnapshot):
        """Replicate trade closing to all slaves"""
        try:
            logger.info(f"🔄 Replicating close trade: {master_trade.ticket}")

            # Get mapping
            mapping = self.trade_mappings.get(master_trade.ticket)
            if not mapping:
                logger.warning(f"No mapping found for master ticket {master_trade.ticket}")
                return

            # Close on each slave
            tasks = []
            for account_id, slave_ticket in mapping.slave_tickets.items():
                task = self._close_trade_on_slave(account_id, slave_ticket)
                tasks.append(task)

            # Execute in parallel
            await asyncio.gather(*tasks, return_exceptions=True)

            # Remove mapping
            del self.trade_mappings[master_trade.ticket]

            logger.info(f"✅ Trade close replication completed for {master_trade.ticket}")

        except Exception as e:
            logger.error(f"Error replicating close trade: {e}")

    async def _close_trade_on_slave(self, account_id: int, slave_ticket: int):
        """Close trade on a slave account"""
        try:
            # Get MT5 account
            mt5_account = self.mt5_manager.get_account(account_id)
            if not mt5_account or not mt5_account.is_connected:
                logger.warning(f"Slave account {account_id} not connected")
                return

            # Close trade
            success = await mt5_account.close_trade(slave_ticket)

            if success:
                # Update database
                db_trade = await TradeDB.get_by_ticket(account_id, slave_ticket)
                if db_trade:
                    await TradeDB.update(db_trade.id, {
                        "is_open": False,
                        "close_time": datetime.utcnow()
                    })

                logger.info(f"✅ Closed on slave account {account_id}: ticket {slave_ticket}")

                await ActivityLogDB.create({
                    "account_id": account_id,
                    "level": "INFO",
                    "message": f"Trade closed: ticket {slave_ticket}"
                })
            else:
                logger.error(f"Failed to close trade on slave account {account_id}")

        except Exception as e:
            logger.error(f"Error closing trade on slave {account_id}: {e}")

    async def replicate_modify(self, master_trade: TradeSnapshot):
        """Replicate trade modification to all slaves"""
        try:
            logger.info(f"🔄 Replicating modify trade: {master_trade.ticket}")

            # Get mapping
            mapping = self.trade_mappings.get(master_trade.ticket)
            if not mapping:
                logger.warning(f"No mapping found for master ticket {master_trade.ticket}")
                return

            # Modify on each slave
            tasks = []
            for account_id, slave_ticket in mapping.slave_tickets.items():
                task = self._modify_trade_on_slave(account_id, slave_ticket, master_trade.sl, master_trade.tp)
                tasks.append(task)

            # Execute in parallel
            await asyncio.gather(*tasks, return_exceptions=True)

            logger.info(f"✅ Trade modify replication completed for {master_trade.ticket}")

        except Exception as e:
            logger.error(f"Error replicating modify trade: {e}")

    async def _modify_trade_on_slave(self, account_id: int, slave_ticket: int, sl: float, tp: float):
        """Modify trade on a slave account"""
        try:
            # Get MT5 account
            mt5_account = self.mt5_manager.get_account(account_id)
            if not mt5_account or not mt5_account.is_connected:
                logger.warning(f"Slave account {account_id} not connected")
                return

            # Modify trade
            success = await mt5_account.modify_trade(slave_ticket, sl, tp)

            if success:
                # Update database
                db_trade = await TradeDB.get_by_ticket(account_id, slave_ticket)
                if db_trade:
                    await TradeDB.update(db_trade.id, {
                        "sl": sl,
                        "tp": tp
                    })

                logger.info(f"✅ Modified on slave account {account_id}: ticket {slave_ticket}")

                await ActivityLogDB.create({
                    "account_id": account_id,
                    "level": "INFO",
                    "message": f"Trade modified: ticket {slave_ticket}, SL: {sl}, TP: {tp}"
                })
            else:
                logger.error(f"Failed to modify trade on slave account {account_id}")

        except Exception as e:
            logger.error(f"Error modifying trade on slave {account_id}: {e}")

    def _calculate_volume(self, master_volume: float, multiplier: float,
                          max_lot: float, min_lot: float) -> float:
        """Calculate adjusted volume for slave account"""
        adjusted = master_volume * multiplier

        # Apply limits
        adjusted = max(adjusted, min_lot)
        adjusted = min(adjusted, max_lot)

        # Round to 2 decimals
        adjusted = round(adjusted, 2)

        return adjusted
