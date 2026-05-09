"""
Broker Integration - Zerodha Kite Connect
"""
import logging
from typing import Dict, List, Optional
from kiteconnect import KiteConnect
from datetime import datetime, time
import pytz

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BrokerConnection:
    """Manages connection with Zerodha Kite Connect"""
    
    def __init__(self, api_key: str, access_token: str = None):
        self.api_key = api_key
        self.access_token = access_token
        self.kite = KiteConnect(api_key=api_key)
        self.connected = False
    
    def set_access_token(self, access_token: str):
        """Set access token after login"""
        self.access_token = access_token
        self.kite.set_access_token(access_token)
        self.connected = True
        logger.info("Broker connection established")
    
    def get_login_url(self) -> str:
        """Get login URL for user authentication"""
        return self.kite.login_url()
    
    def get_current_price(self, symbol: str) -> Optional[float]:
        """Get current market price"""
        try:
            if not self.connected:
                logger.error("Not connected to broker")
                return None
            
            # Format symbol for Kite (e.g., "NSE:INFY")
            kite_symbol = f"NSE:{symbol}"
            
            quote = self.kite.quote(kite_symbol)
            if quote and kite_symbol in quote:
                return quote[kite_symbol]['last_price']
            
            return None
        except Exception as e:
            logger.error(f"Error getting price for {symbol}: {e}")
            return None
    
    def place_order(self, symbol: str, quantity: int, side: str, price: float = None, 
                   order_type: str = "MARKET") -> Optional[str]:
        """
        Place an order
        side: "BUY" or "SELL"
        order_type: "MARKET" or "LIMIT"
        Returns order ID
        """
        try:
            if not self.connected:
                logger.error("Not connected to broker")
                return None
            
            kite_symbol = f"NSE:{symbol}"
            
            order_id = self.kite.place_order(
                tradingsymbol=kite_symbol,
                exchange="NSE",
                quantity=quantity,
                side=side,
                order_type=order_type,
                price=price,
                variety="regular"
            )
            
            logger.info(f"Order placed: {order_id} for {symbol}")
            return order_id
            
        except Exception as e:
            logger.error(f"Error placing order: {e}")
            return None
    
    def cancel_order(self, order_id: str) -> bool:
        """Cancel an order"""
        try:
            if not self.connected:
                return False
            
            self.kite.cancel_order(order_id=order_id, variety="regular")
            logger.info(f"Order cancelled: {order_id}")
            return True
        except Exception as e:
            logger.error(f"Error cancelling order: {e}")
            return False
    
    def get_orders(self) -> List[Dict]:
        """Get all orders"""
        try:
            if not self.connected:
                return []
            
            return self.kite.orders()
        except Exception as e:
            logger.error(f"Error fetching orders: {e}")
            return []
    
    def get_positions(self) -> Dict:
        """Get current positions"""
        try:
            if not self.connected:
                return {}
            
            positions = self.kite.positions()
            return positions.get('net', {})
        except Exception as e:
            logger.error(f"Error fetching positions: {e}")
            return {}
    
    def get_portfolio_value(self) -> Dict:
        """Get portfolio value"""
        try:
            if not self.connected:
                return {}
            
            margins = self.kite.margins()
            return margins
        except Exception as e:
            logger.error(f"Error fetching portfolio: {e}")
            return {}
    
    def get_historical_data(self, symbol: str, interval: str = "5minute", 
                           days: int = 1) -> Optional[List[Dict]]:
        """
        Get historical data
        interval: "1minute", "5minute", "15minute", "30minute", "60minute", "day"
        """
        try:
            if not self.connected:
                return None
            
            kite_symbol = f"NSE:{symbol}"
            
            # Get data for the specified period
            from datetime import datetime, timedelta
            
            to_date = datetime.now()
            from_date = to_date - timedelta(days=days)
            
            data = self.kite.historical_data(
                instrument_token=self._get_instrument_token(symbol),
                from_date=from_date,
                to_date=to_date,
                interval=interval
            )
            
            return data
            
        except Exception as e:
            logger.error(f"Error fetching historical data: {e}")
            return None
    
    def _get_instrument_token(self, symbol: str) -> int:
        """Get instrument token from symbol"""
        try:
            if not self.connected:
                return None
            
            # This would typically be cached or fetched from a master list
            # For now, returning a placeholder
            logger.warning(f"Instrument token lookup for {symbol} not implemented")
            return None
        except Exception as e:
            logger.error(f"Error getting instrument token: {e}")
            return None
    
    def is_market_open(self) -> bool:
        """Check if market is currently open (IST)"""
        ist = pytz.timezone('Asia/Kolkata')
        now = datetime.now(ist)
        
        # Market hours: 9:15 AM to 3:30 PM IST, Monday to Friday
        market_open = time(9, 15)
        market_close = time(15, 30)
        
        if now.weekday() >= 5:  # Saturday or Sunday
            return False
        
        return market_open <= now.time() <= market_close
