"""
Trading Simulator - Simulates live trading with real P&L tracking
"""
import logging
from typing import Dict, List, Optional
from datetime import datetime
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TradeSimulator:
    """Simulates trades and calculates P&L"""
    
    def __init__(self, initial_capital: float = 100000, 
                 commission_percent: float = 0.05,
                 slippage_percent: float = 0.1):
        self.initial_capital = initial_capital
        self.current_capital = initial_capital
        self.commission_percent = commission_percent
        self.slippage_percent = slippage_percent
        
        self.open_positions = {}  # symbol -> position data
        self.closed_trades = []
        self.daily_trades = []
        self.trade_id_counter = 0
        
        self.daily_start_capital = initial_capital
        self.daily_pnl = 0
        self.total_pnl = 0
    
    def place_order(self, symbol: str, quantity: int, entry_price: float, 
                   side: str = "BUY", target: float = None, 
                   stop_loss: float = None) -> Dict:
        """
        Place an order in simulator
        Returns trade record
        """
        
        # Apply slippage
        adjusted_price = self._apply_slippage(entry_price, side)
        
        # Calculate commission
        position_value = adjusted_price * quantity
        commission = (position_value * self.commission_percent) / 100
        
        # Check if enough capital
        total_cost = position_value + commission
        
        if side == "BUY" and total_cost > self.current_capital:
            logger.warning(f"Insufficient capital for {symbol}. Required: {total_cost}, Available: {self.current_capital}")
            return None
        
        self.trade_id_counter += 1
        trade = {
            'trade_id': self.trade_id_counter,
            'symbol': symbol,
            'quantity': quantity,
            'side': side,
            'entry_price': adjusted_price,
            'entry_time': datetime.now(),
            'target': target,
            'stop_loss': stop_loss,
            'commission': commission,
            'position_value': position_value,
            'status': 'OPEN',
            'exit_price': None,
            'exit_time': None,
            'pnl': None,
            'pnl_percent': None
        }
        
        # Update capital
        if side == "BUY":
            self.current_capital -= total_cost
            if symbol not in self.open_positions:
                self.open_positions[symbol] = []
            self.open_positions[symbol].append(trade)
        
        self.daily_trades.append(trade)
        logger.info(f"Order placed: {side} {quantity} {symbol} @ {adjusted_price}")
        
        return trade
    
    def close_position(self, symbol: str, exit_price: float, 
                      quantity: Optional[int] = None) -> Dict:
        """Close a position and calculate P&L"""
        
        if symbol not in self.open_positions or not self.open_positions[symbol]:
            logger.warning(f"No open position for {symbol}")
            return None
        
        # Apply slippage
        adjusted_exit_price = self._apply_slippage(exit_price, "SELL")
        
        position = self.open_positions[symbol][0]
        
        if quantity is None:
            quantity = position['quantity']
        
        # Calculate P&L
        entry_price = position['entry_price']
        position_pnl = (adjusted_exit_price - entry_price) * quantity
        exit_commission = (adjusted_exit_price * quantity * self.commission_percent) / 100
        net_pnl = position_pnl - position['commission'] - exit_commission
        pnl_percent = (net_pnl / (entry_price * quantity)) * 100
        
        position['exit_price'] = adjusted_exit_price
        position['exit_time'] = datetime.now()
        position['pnl'] = net_pnl
        position['pnl_percent'] = pnl_percent
        position['status'] = 'CLOSED'
        
        # Update capital
        exit_value = adjusted_exit_price * quantity
        self.current_capital += exit_value - exit_commission
        
        # Track P&L
        self.total_pnl += net_pnl
        self.daily_pnl += net_pnl
        
        # Move to closed trades
        self.closed_trades.append(position)
        self.open_positions[symbol].pop(0)
        
        logger.info(f"Position closed: {symbol} | P&L: {net_pnl:.2f} ({pnl_percent:.2f}%)")
        
        return position
    
    def update_position(self, symbol: str, current_price: float) -> None:
        """Update unrealized P&L for open positions"""
        
        if symbol not in self.open_positions:
            return
        
        for position in self.open_positions[symbol]:
            unrealized_pnl = (current_price - position['entry_price']) * position['quantity']
            position['unrealized_pnl'] = unrealized_pnl
            position['unrealized_pnl_percent'] = (unrealized_pnl / (position['entry_price'] * position['quantity'])) * 100
    
    def get_portfolio_stats(self) -> Dict:
        """Get current portfolio statistics"""
        
        total_open_value = sum(
            pos['quantity'] * pos['entry_price'] 
            for positions in self.open_positions.values() 
            for pos in positions
        )
        
        total_unrealized_pnl = sum(
            pos.get('unrealized_pnl', 0) 
            for positions in self.open_positions.values() 
            for pos in positions
        )
        
        total_portfolio_value = self.current_capital + total_open_value
        
        # Calculate win rate
        closed_count = len(self.closed_trades)
        winning_trades = sum(1 for t in self.closed_trades if t['pnl'] > 0)
        win_rate = (winning_trades / closed_count * 100) if closed_count > 0 else 0
        
        # Calculate avg win/loss
        profits = [t['pnl'] for t in self.closed_trades if t['pnl'] > 0]
        losses = [t['pnl'] for t in self.closed_trades if t['pnl'] < 0]
        
        avg_profit = sum(profits) / len(profits) if profits else 0
        avg_loss = sum(losses) / len(losses) if losses else 0
        
        profit_factor = abs(sum(profits) / sum(losses)) if losses else 0
        
        return {
            'current_capital': self.current_capital,
            'total_portfolio_value': total_portfolio_value,
            'total_pnl': self.total_pnl,
            'daily_pnl': self.daily_pnl,
            'total_unrealized_pnl': total_unrealized_pnl,
            'open_positions_count': sum(len(pos) for pos in self.open_positions.values()),
            'closed_trades_count': closed_count,
            'win_rate': win_rate,
            'avg_profit': avg_profit,
            'avg_loss': avg_loss,
            'profit_factor': profit_factor,
            'total_return_percent': ((total_portfolio_value - self.initial_capital) / self.initial_capital) * 100
        }
    
    def get_open_positions(self) -> List[Dict]:
        """Get all open positions"""
        positions = []
        for symbol, pos_list in self.open_positions.items():
            for pos in pos_list:
                positions.append(pos)
        return positions
    
    def get_closed_trades(self) -> List[Dict]:
        """Get all closed trades"""
        return self.closed_trades
    
    def reset_daily(self) -> None:
        """Reset daily statistics"""
        self.daily_trades = []
        self.daily_pnl = 0
        self.daily_start_capital = self.current_capital
    
    def _apply_slippage(self, price: float, side: str) -> float:
        """Apply slippage to price"""
        slippage_amount = price * (self.slippage_percent / 100)
        
        if side == "BUY":
            return price + slippage_amount
        else:  # SELL
            return price - slippage_amount
    
    def export_trades(self, filepath: str) -> None:
        """Export trades to JSON"""
        trades_data = {
            'metadata': {
                'initial_capital': self.initial_capital,
                'current_capital': self.current_capital,
                'total_pnl': self.total_pnl,
                'export_time': datetime.now().isoformat()
            },
            'closed_trades': self.closed_trades,
            'open_positions': self.get_open_positions(),
            'stats': self.get_portfolio_stats()
        }
        
        with open(filepath, 'w') as f:
            json.dump(trades_data, f, indent=2, default=str)
        
        logger.info(f"Trades exported to {filepath}")
