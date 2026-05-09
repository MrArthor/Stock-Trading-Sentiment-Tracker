"""
Main Trading Engine - Orchestrates all components
"""
import logging
import schedule
import time
from typing import Dict, List
from datetime import datetime
import threading

from src.news.aggregator import NewsAggregator
from src.analysis.sentiment import SentimentAnalyzer, TradingSignalGenerator
from src.simulator.simulator import TradeSimulator
from src.broker.kite_connection import BrokerConnection
from src.database import Database

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TradingEngine:
    """Main trading engine that orchestrates all components"""
    
    def __init__(self, config: Dict, use_simulator: bool = True):
        self.config = config
        self.use_simulator = use_simulator
        
        # Initialize components
        self.db = Database(config.get('database', {}).get('path', './data/smarttrader.db'))
        self.news_aggregator = NewsAggregator()
        self.signal_generator = TradingSignalGenerator()
        
        # Initialize broker or simulator
        if use_simulator:
            initial_capital = config.get('simulator', {}).get('initial_capital', 100000)
            self.simulator = TradeSimulator(initial_capital=initial_capital)
            self.broker = None
            logger.info(f"Simulator initialized with capital: {initial_capital}")
        else:
            broker_config = config.get('broker', {})
            self.broker = BrokerConnection(
                api_key=broker_config.get('api_key'),
                access_token=broker_config.get('access_token')
            )
            self.simulator = None
        
        self.active_signals = {}
        self.running = False
    
    def start(self):
        """Start the trading engine"""
        logger.info("Starting Trading Engine...")
        self.running = True
        
        # Schedule tasks
        schedule.every(5).minutes.do(self.analyze_and_trade)
        schedule.every(1).hours.do(self.aggregate_news)
        schedule.every(1).days.at("15:35").do(self.close_end_of_day)
        
        # Run scheduler in background
        self._run_scheduler()
    
    def stop(self):
        """Stop the trading engine"""
        logger.info("Stopping Trading Engine...")
        self.running = False
    
    def _run_scheduler(self):
        """Run scheduler in background thread"""
        def _scheduler_loop():
            while self.running:
                schedule.run_pending()
                time.sleep(1)
        
        scheduler_thread = threading.Thread(target=_scheduler_loop, daemon=True)
        scheduler_thread.start()
    
    def aggregate_news(self):
        """Fetch and aggregate news"""
        try:
            logger.info("Aggregating news...")
            news_articles = self.news_aggregator.aggregate_all_news()
            
            for article in news_articles:
                # Store in database
                self.db.insert_news(article)
                
                logger.debug(f"Stored news: {article.get('title', '')[:80]}")
            
            logger.info(f"Aggregated {len(news_articles)} articles")
        except Exception as e:
            logger.error(f"Error aggregating news: {e}")
    
    def analyze_and_trade(self):
        """Analyze recent news and generate trading signals"""
        try:
            # Check if market is open
            if self.broker and not self.broker.is_market_open():
                logger.info("Market is closed")
                return
            
            # Get recent news
            recent_news = self.db.get_recent_news(limit=50)
            
            if not recent_news:
                logger.info("No recent news available")
                return
            
            # Generate signals
            all_signals = []
            for news_row in recent_news:
                # Convert tuple to dict
                news_dict = self._row_to_dict(news_row)
                signals = self.signal_generator.generate_signal(news_dict)
                all_signals.extend(signals)
            
            # Aggregate signals
            consensus = self.signal_generator.aggregate_signals(all_signals)
            
            logger.info(f"Generated signals for {len(consensus)} stocks")
            
            # Execute trades based on signals
            for symbol, signal_data in consensus.items():
                self._execute_signal(symbol, signal_data)
            
        except Exception as e:
            logger.error(f"Error in analyze_and_trade: {e}")
    
    def _execute_signal(self, symbol: str, signal_data: Dict):
        """Execute trade based on signal"""
        try:
            signal_type = signal_data.get('signal')
            confidence = signal_data.get('confidence', 0)
            
            # Only trade if confidence is sufficient
            if confidence < 0.6:
                logger.debug(f"Signal confidence too low for {symbol}: {confidence}")
                return
            
            # Get current price
            if self.broker:
                current_price = self.broker.get_current_price(symbol)
            else:
                # In simulator, use a mock price
                current_price = 1000  # Placeholder
            
            if not current_price:
                logger.warning(f"Could not get price for {symbol}")
                return
            
            # Calculate position size
            position_size = self._calculate_position_size(symbol, current_price)
            
            if signal_type == "BUY" and symbol not in self.active_signals:
                # Place buy order
                if self.use_simulator:
                    target = current_price * 1.03
                    stop_loss = current_price * 0.985
                    self.simulator.place_order(
                        symbol=symbol,
                        quantity=position_size,
                        entry_price=current_price,
                        side="BUY",
                        target=target,
                        stop_loss=stop_loss
                    )
                else:
                    self.broker.place_order(
                        symbol=symbol,
                        quantity=position_size,
                        side="BUY",
                        price=current_price,
                        order_type="MARKET"
                    )
                
                self.active_signals[symbol] = {
                    'signal': signal_type,
                    'entry_price': current_price,
                    'time': datetime.now(),
                    'confidence': confidence
                }
                
                logger.info(f"BUY signal executed: {symbol} @ {current_price} (confidence: {confidence:.2f})")
            
            elif signal_type == "SELL" and symbol in self.active_signals:
                # Close position
                if self.use_simulator:
                    self.simulator.close_position(symbol, current_price)
                else:
                    # Get position and sell
                    positions = self.broker.get_positions()
                    # Need to implement sell logic for broker
                
                del self.active_signals[symbol]
                logger.info(f"SELL signal executed: {symbol} @ {current_price}")
        
        except Exception as e:
            logger.error(f"Error executing signal for {symbol}: {e}")
    
    def _calculate_position_size(self, symbol: str, price: float) -> int:
        """Calculate position size based on risk management"""
        
        if self.use_simulator:
            capital = self.simulator.current_capital
        else:
            portfolio = self.broker.get_portfolio_value()
            capital = portfolio.get('equity', {}).get('available', 0)
        
        # Risk 1% of capital per trade
        risk_amount = capital * 0.01
        stop_loss_distance = price * 0.015  # 1.5% stop loss
        
        position_size = int(risk_amount / stop_loss_distance)
        
        # Ensure minimum and maximum
        position_size = max(1, min(position_size, int(capital / (price * 2))))
        
        return position_size
    
    def close_end_of_day(self):
        """Close all positions at end of day"""
        logger.info("Closing positions at end of day...")
        
        if self.use_simulator:
            open_positions = self.simulator.get_open_positions()
            
            for position in open_positions:
                symbol = position['symbol']
                # Get close price (mock in simulator)
                close_price = 1000  # Placeholder
                
                self.simulator.close_position(symbol, close_price)
            
            # Export daily results
            stats = self.simulator.get_portfolio_stats()
            logger.info(f"Daily P&L: {stats['daily_pnl']:.2f} | Total P&L: {stats['total_pnl']:.2f}")
            
            # Reset for next day
            self.simulator.reset_daily()
    
    def get_portfolio_stats(self) -> Dict:
        """Get current portfolio statistics"""
        if self.use_simulator:
            return self.simulator.get_portfolio_stats()
        else:
            portfolio = self.broker.get_portfolio_value()
            return portfolio
    
    def get_open_positions(self) -> List[Dict]:
        """Get open positions"""
        if self.use_simulator:
            return self.simulator.get_open_positions()
        else:
            return self.broker.get_positions()
    
    def get_active_signals(self) -> Dict:
        """Get active trading signals"""
        return self.active_signals
    
    def _row_to_dict(self, row):
        """Convert database row tuple to dictionary"""
        keys = ['id', 'title', 'content', 'source', 'url', 'sentiment_score', 
                'sentiment_label', 'stocks', 'published_at', 'created_at']
        return dict(zip(keys, row))
    
    def get_performance_report(self) -> Dict:
        """Generate performance report"""
        if not self.use_simulator:
            return {}
        
        closed_trades = self.simulator.get_closed_trades()
        stats = self.simulator.get_portfolio_stats()
        
        return {
            'total_trades': len(closed_trades),
            'winning_trades': sum(1 for t in closed_trades if t['pnl'] > 0),
            'losing_trades': sum(1 for t in closed_trades if t['pnl'] < 0),
            'win_rate': stats['win_rate'],
            'avg_profit': stats['avg_profit'],
            'avg_loss': stats['avg_loss'],
            'profit_factor': stats['profit_factor'],
            'total_pnl': stats['total_pnl'],
            'daily_pnl': stats['daily_pnl'],
            'portfolio_value': stats['total_portfolio_value'],
            'return_percent': stats['total_return_percent']
        }
