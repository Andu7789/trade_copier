"""
MT5 Connection Manager
"""
import MetaTrader5 as mt5
from typing import Optional, Dict, List
from datetime import datetime
import asyncio
from concurrent.futures import ThreadPoolExecutor

from utils.logger import logger
from utils.encryption import encryption


class MT5Account:
    """Represents a connected MT5 account"""

    def __init__(self, account_id: int, login: int, password: str, server: str):
        self.account_id = account_id
        self.login = login
        self.password = password
        self.server = server
        self.is_connected = False
        self.last_error = None
        self.executor = ThreadPoolExecutor(max_workers=1)

    async def connect(self) -> bool:
        """Connect to MT5 account"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(self.executor, self._connect_sync)

    def _connect_sync(self) -> bool:
        """Synchronous connect"""
        try:
            if not mt5.initialize():
                self.last_error = "MT5 initialization failed"
                logger.error(f"Account {self.login}: {self.last_error}")
                return False

            if not mt5.login(self.login, self.password, self.server):
                error_code = mt5.last_error()
                self.last_error = f"Login failed: {error_code}"
                logger.error(f"Account {self.login}: {self.last_error}")
                mt5.shutdown()
                return False

            self.is_connected = True
            logger.info(f"✅ Connected to account {self.login} on {self.server}")
            return True

        except Exception as e:
            self.last_error = str(e)
            logger.error(f"Account {self.login} connection error: {e}")
            return False

    async def disconnect(self):
        """Disconnect from MT5"""
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(self.executor, self._disconnect_sync)

    def _disconnect_sync(self):
        """Synchronous disconnect"""
        try:
            mt5.shutdown()
            self.is_connected = False
            logger.info(f"Disconnected from account {self.login}")
        except Exception as e:
            logger.error(f"Disconnect error for account {self.login}: {e}")

    async def get_account_info(self) -> Optional[Dict]:
        """Get account information"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(self.executor, self._get_account_info_sync)

    def _get_account_info_sync(self) -> Optional[Dict]:
        """Synchronous get account info"""
        try:
            if not self.is_connected:
                return None

            info = mt5.account_info()
            if info is None:
                return None

            return {
                "balance": info.balance,
                "equity": info.equity,
                "margin": info.margin,
                "margin_free": info.margin_free,
                "profit": info.profit,
                "currency": info.currency,
                "leverage": info.leverage,
            }
        except Exception as e:
            logger.error(f"Error getting account info for {self.login}: {e}")
            return None

    async def get_positions(self) -> List[Dict]:
        """Get open positions"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(self.executor, self._get_positions_sync)

    def _get_positions_sync(self) -> List[Dict]:
        """Synchronous get positions"""
        try:
            if not self.is_connected:
                return []

            positions = mt5.positions_get()
            if positions is None:
                return []

            return [
                {
                    "ticket": pos.ticket,
                    "symbol": pos.symbol,
                    "type": "BUY" if pos.type == mt5.ORDER_TYPE_BUY else "SELL",
                    "volume": pos.volume,
                    "price_open": pos.price_open,
                    "price_current": pos.price_current,
                    "sl": pos.sl,
                    "tp": pos.tp,
                    "profit": pos.profit,
                    "swap": pos.swap,
                    "commission": pos.commission,
                    "time": datetime.fromtimestamp(pos.time),
                    "comment": pos.comment,
                }
                for pos in positions
            ]
        except Exception as e:
            logger.error(f"Error getting positions for {self.login}: {e}")
            return []

    async def open_trade(self, symbol: str, trade_type: str, volume: float,
                        sl: float = 0.0, tp: float = 0.0, comment: str = "") -> Optional[int]:
        """Open a trade"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            self.executor, self._open_trade_sync, symbol, trade_type, volume, sl, tp, comment
        )

    def _open_trade_sync(self, symbol: str, trade_type: str, volume: float,
                         sl: float, tp: float, comment: str) -> Optional[int]:
        """Synchronous open trade"""
        try:
            if not self.is_connected:
                logger.error(f"Account {self.login} not connected")
                return None

            # Get symbol info
            symbol_info = mt5.symbol_info(symbol)
            if symbol_info is None:
                logger.error(f"Symbol {symbol} not found")
                return None

            if not symbol_info.visible:
                if not mt5.symbol_select(symbol, True):
                    logger.error(f"Failed to select symbol {symbol}")
                    return None

            # Determine order type and price
            order_type = mt5.ORDER_TYPE_BUY if trade_type == "BUY" else mt5.ORDER_TYPE_SELL
            price = mt5.symbol_info_tick(symbol).ask if trade_type == "BUY" else mt5.symbol_info_tick(symbol).bid

            # Create request
            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": symbol,
                "volume": volume,
                "type": order_type,
                "price": price,
                "sl": sl,
                "tp": tp,
                "deviation": 20,
                "magic": 234000,
                "comment": comment,
                "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": mt5.ORDER_FILLING_IOC,
            }

            # Send order
            result = mt5.order_send(request)

            if result is None:
                logger.error(f"Order send failed: {mt5.last_error()}")
                return None

            if result.retcode != mt5.TRADE_RETCODE_DONE:
                logger.error(f"Order failed: {result.retcode} - {result.comment}")
                return None

            logger.info(f"✅ Trade opened: {symbol} {trade_type} {volume} lots, ticket: {result.order}")
            return result.order

        except Exception as e:
            logger.error(f"Error opening trade for {self.login}: {e}")
            return None

    async def close_trade(self, ticket: int) -> bool:
        """Close a trade"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(self.executor, self._close_trade_sync, ticket)

    def _close_trade_sync(self, ticket: int) -> bool:
        """Synchronous close trade"""
        try:
            if not self.is_connected:
                return False

            # Get position
            positions = mt5.positions_get(ticket=ticket)
            if positions is None or len(positions) == 0:
                logger.warning(f"Position {ticket} not found")
                return False

            position = positions[0]

            # Determine close type
            close_type = mt5.ORDER_TYPE_SELL if position.type == mt5.ORDER_TYPE_BUY else mt5.ORDER_TYPE_BUY
            price = mt5.symbol_info_tick(position.symbol).bid if position.type == mt5.ORDER_TYPE_BUY else mt5.symbol_info_tick(position.symbol).ask

            # Create close request
            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": position.symbol,
                "volume": position.volume,
                "type": close_type,
                "position": ticket,
                "price": price,
                "deviation": 20,
                "magic": 234000,
                "comment": "Close by copier",
                "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": mt5.ORDER_FILLING_IOC,
            }

            # Send close order
            result = mt5.order_send(request)

            if result is None or result.retcode != mt5.TRADE_RETCODE_DONE:
                logger.error(f"Close failed for ticket {ticket}: {result.retcode if result else 'None'}")
                return False

            logger.info(f"✅ Trade closed: ticket {ticket}")
            return True

        except Exception as e:
            logger.error(f"Error closing trade {ticket}: {e}")
            return False

    async def modify_trade(self, ticket: int, sl: float = None, tp: float = None) -> bool:
        """Modify trade SL/TP"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(self.executor, self._modify_trade_sync, ticket, sl, tp)

    def _modify_trade_sync(self, ticket: int, sl: float, tp: float) -> bool:
        """Synchronous modify trade"""
        try:
            if not self.is_connected:
                return False

            # Get position
            positions = mt5.positions_get(ticket=ticket)
            if positions is None or len(positions) == 0:
                logger.warning(f"Position {ticket} not found")
                return False

            position = positions[0]

            # Use existing values if not provided
            new_sl = sl if sl is not None else position.sl
            new_tp = tp if tp is not None else position.tp

            # Create modify request
            request = {
                "action": mt5.TRADE_ACTION_SLTP,
                "position": ticket,
                "symbol": position.symbol,
                "sl": new_sl,
                "tp": new_tp,
            }

            # Send modify order
            result = mt5.order_send(request)

            if result is None or result.retcode != mt5.TRADE_RETCODE_DONE:
                logger.error(f"Modify failed for ticket {ticket}: {result.retcode if result else 'None'}")
                return False

            logger.info(f"✅ Trade modified: ticket {ticket}, SL: {new_sl}, TP: {new_tp}")
            return True

        except Exception as e:
            logger.error(f"Error modifying trade {ticket}: {e}")
            return False


class MT5Manager:
    """Manages multiple MT5 account connections"""

    def __init__(self):
        self.accounts: Dict[int, MT5Account] = {}
        logger.info("MT5Manager initialized")

    async def add_account(self, account_id: int, login: int, encrypted_password: str, server: str) -> bool:
        """Add and connect an account"""
        try:
            # Decrypt password
            password = encryption.decrypt(encrypted_password)

            # Create account connection
            mt5_account = MT5Account(account_id, login, password, server)

            # Connect
            if await mt5_account.connect():
                self.accounts[account_id] = mt5_account
                return True
            else:
                logger.error(f"Failed to connect account {login}")
                return False

        except Exception as e:
            logger.error(f"Error adding account {login}: {e}")
            return False

    async def remove_account(self, account_id: int):
        """Remove and disconnect an account"""
        if account_id in self.accounts:
            await self.accounts[account_id].disconnect()
            del self.accounts[account_id]
            logger.info(f"Account {account_id} removed")

    def get_account(self, account_id: int) -> Optional[MT5Account]:
        """Get account by ID"""
        return self.accounts.get(account_id)

    async def disconnect_all(self):
        """Disconnect all accounts"""
        for account in self.accounts.values():
            await account.disconnect()
        self.accounts.clear()
        logger.info("All accounts disconnected")
