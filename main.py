"""
SmartTrader - Stock Market Trading Tool with News Analysis
Main Entry Point
"""
import yaml
import logging
import sys
from pathlib import Path

from src.trading.engine import TradingEngine
from src.ui.dashboard import Dashboard

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def load_config(config_path: str = './config/config.yaml') -> dict:
    """Load configuration from YAML file"""
    try:
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        logger.info(f"Configuration loaded from {config_path}")
        return config
    except FileNotFoundError:
        logger.error(f"Configuration file not found: {config_path}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Error loading configuration: {e}")
        sys.exit(1)

def main():
    """Main entry point"""
    
    # Load configuration
    config = load_config()
    
    # Create logs directory if it doesn't exist
    Path('./logs').mkdir(exist_ok=True)
    
    # Determine if using simulator or live trading
    use_simulator = config.get('simulator', {}).get('enabled', True)
    
    logger.info(f"Starting SmartTrader in {'SIMULATOR' if use_simulator else 'LIVE'} mode")
    
    # Initialize trading engine
    trading_engine = TradingEngine(config, use_simulator=use_simulator)
    
    # Initialize dashboard
    dashboard = Dashboard(
        trading_engine,
        host=config.get('dashboard', {}).get('host', '0.0.0.0'),
        port=config.get('dashboard', {}).get('port', 5000)
    )
    
    try:
        logger.info("Starting TradingEngine...")
        trading_engine.start()
        
        logger.info("Starting Dashboard...")
        dashboard.run(debug=config.get('debug', False))
    
    except KeyboardInterrupt:
        logger.info("Shutting down...")
        trading_engine.stop()
    except Exception as e:
        logger.error(f"Error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
