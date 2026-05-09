"""
Example usage of SmartTrader
"""

def example_simulator_trading():
    """Example: Run trading in simulator mode"""
    
    from src.trading.engine import TradingEngine
    from src.ui.dashboard import Dashboard
    import yaml
    
    # Load config
    with open('config/config.yaml') as f:
        config = yaml.safe_load(f)
    
    # Create engine in simulator mode
    engine = TradingEngine(config, use_simulator=True)
    
    # Start trading
    engine.start()
    
    # Start dashboard
    dashboard = Dashboard(engine)
    dashboard.run()


def example_manual_news_analysis():
    """Example: Manually analyze news"""
    
    from src.news.aggregator import NewsAggregator
    from src.analysis.sentiment import TradingSignalGenerator
    from src.database import Database
    
    # Initialize
    db = Database()
    aggregator = NewsAggregator()
    signal_gen = TradingSignalGenerator()
    
    # Get news
    news = aggregator.aggregate_all_news()
    
    # Store in database
    for article in news:
        db.insert_news(article)
    
    # Generate signals
    all_signals = []
    for article in news:
        signals = signal_gen.generate_signal(article)
        all_signals.extend(signals)
    
    # Print results
    for signal in all_signals:
        print(f"{signal['symbol']}: {signal['signal_type']} (confidence: {signal['confidence']:.2f})")


def example_simulator_operations():
    """Example: Direct simulator operations"""
    
    from src.simulator.simulator import TradeSimulator
    
    # Create simulator
    sim = TradeSimulator(initial_capital=100000)
    
    # Place buy order
    trade1 = sim.place_order('INFY', 10, 1500, side='BUY', target=1545, stop_loss=1485)
    
    # Close position
    closed = sim.close_position('INFY', 1530)
    
    # Get stats
    stats = sim.get_portfolio_stats()
    
    print(f"P&L: ${stats['total_pnl']:.2f}")
    print(f"Win Rate: {stats['win_rate']:.1f}%")
    print(f"Portfolio Value: ${stats['total_portfolio_value']:.2f}")


def example_broker_operations():
    """Example: Broker operations (requires authentication)"""
    
    from src.broker.kite_connection import BrokerConnection
    
    # Connect to broker
    broker = BrokerConnection(api_key="your-api-key")
    broker.set_access_token("your-access-token")
    
    # Get current price
    price = broker.get_current_price('INFY')
    print(f"INFY Price: ${price}")
    
    # Place order
    order_id = broker.place_order('INFY', 10, 'BUY', price=price)
    print(f"Order placed: {order_id}")
    
    # Get positions
    positions = broker.get_positions()
    print(f"Positions: {positions}")


def example_database_operations():
    """Example: Database operations"""
    
    from src.database import Database
    
    db = Database()
    
    # Insert news
    news_data = {
        'title': 'INFY Q1 Results Beat Expectations',
        'content': 'Infosys reported strong Q1 results...',
        'source': 'Economic Times',
        'url': 'https://example.com/news',
        'sentiment_score': 0.8,
        'sentiment_label': 'BULLISH',
        'stocks': ['INFY', 'TCS']
    }
    
    news_id = db.insert_news(news_data)
    print(f"News stored with ID: {news_id}")
    
    # Get recent news
    recent = db.get_recent_news(limit=10)
    print(f"Found {len(recent)} recent articles")
    
    # Get news for specific stock
    infy_news = db.get_recent_news(limit=5, symbol='INFY')
    print(f"Found {len(infy_news)} articles about INFY")


if __name__ == '__main__':
    print("SmartTrader Examples")
    print("=" * 50)
    print()
    print("1. Run simulator trading:")
    print("   example_simulator_trading()")
    print()
    print("2. Analyze news manually:")
    print("   example_manual_news_analysis()")
    print()
    print("3. Use simulator directly:")
    print("   example_simulator_operations()")
    print()
    print("4. Connect to broker:")
    print("   example_broker_operations()")
    print()
    print("5. Database operations:")
    print("   example_database_operations()")
