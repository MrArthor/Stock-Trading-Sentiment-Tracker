# SmartTrader - AI-Powered Stock Market Trading & Analysis System

A comprehensive Python-based trading tool that combines real-time news analysis, LLM-powered sentiment analysis, and automated trading with live P&L tracking.

## Features

### 1. **News Aggregation & Analysis**
- Scrapes news from multiple reliable sources (Economic Times, Moneycontrol, Reuters, etc.)
- Automatically extracts relevant stock symbols from news articles
- Filters and deduplicates news items
- Stores news history in SQLite database

### 2. **LLM-Powered Sentiment Analysis**
- Uses Groq's Mixtral LLM or OpenAI for advanced sentiment analysis
- Analyzes news sentiment and generates trading signals
- Confidence-based signal filtering
- Consensus signal generation from multiple news sources

### 3. **Trading Signal Generation**
- Generates BUY/SELL/HOLD signals based on news sentiment
- Calculates entry price, target, and stop loss levels
- Risk-adjusted position sizing
- Aggregates multiple signals for consensus

### 4. **Trading Simulator**
- Simulates live trading with realistic slippage and commission
- Real-time P&L calculation
- Open position tracking
- Closed trade history
- Detailed performance statistics

### 5. **Broker Integration**
- Zerodha Kite Connect API integration
- Live order placement and management
- Real-time market data
- Portfolio monitoring
- Live trading hours validation

### 6. **Web Dashboard**
- Real-time portfolio statistics
- Open positions tracking
- Active trading signals display
- P&L visualization
- Performance metrics
- Trade history
- Engine control (Start/Stop)
- Manual analysis trigger
- Data export functionality

## Project Structure

```
SmartTrader/
├── config/
│   └── config.yaml                 # Configuration file
├── src/
│   ├── database.py                 # Database models
│   ├── news/
│   │   └── aggregator.py          # News scraper
│   ├── analysis/
│   │   └── sentiment.py            # LLM sentiment analysis
│   ├── trading/
│   │   └── engine.py               # Main trading engine
│   ├── broker/
│   │   └── kite_connection.py      # Zerodha integration
│   ├── simulator/
│   │   └── simulator.py            # Trading simulator
│   └── ui/
│       └── dashboard.py            # Web dashboard
├── templates/
│   └── index.html                  # Dashboard HTML
├── static/
│   ├── css/
│   │   └── dashboard.css           # Dashboard styles
│   └── js/
│       └── dashboard.js            # Dashboard logic
├── data/                           # Data storage
├── logs/                           # Log files
├── main.py                         # Entry point
└── requirements.txt                # Dependencies
```

## Installation

### 1. Clone and Setup

```bash
cd /home/vansh/Desktop/Code/SmartTrader
```

### 2. Create Virtual Environment (Optional)

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API Keys

Edit `config/config.yaml`:

```yaml
# LLM Configuration
llm:
  provider: "groq"  # or "openai"
  api_key: "your-groq-api-key"

# Broker Configuration (for live trading)
broker:
  api_key: "your-kite-api-key"
  access_token: ""  # Will be filled after login
  secret_key: "your-secret-key"

# Simulator Configuration
simulator:
  enabled: true  # Set to false for live trading
  initial_capital: 100000
```

### 5. Set Environment Variables

```bash
export GROQ_API_KEY="your-api-key"
# Or for OpenAI:
export OPENAI_API_KEY="your-api-key"
```

## Usage

### Running in Simulator Mode (Recommended for Testing)

```bash
python main.py
```

This will:
1. Start the trading engine in simulator mode
2. Launch the web dashboard at `http://localhost:5000`
3. Begin news aggregation and analysis
4. Execute trades in the simulator

### Running in Live Trading Mode

**⚠️ WARNING: Live trading involves real money. Test thoroughly in simulator mode first.**

1. Update `config.yaml`:
```yaml
simulator:
  enabled: false  # Enable live trading

broker:
  api_key: "your-kite-api-key"
  access_token: "your-access-token"
```

2. Run:
```bash
python main.py
```

## Dashboard Features

Access the dashboard at: `http://localhost:5000`

### Main Components

1. **Portfolio Statistics**
   - Current capital
   - Portfolio value
   - Total P&L and Daily P&L
   - Return percentage
   - Win rate

2. **Open Positions**
   - Symbol and quantity
   - Entry price and current price
   - Unrealized P&L
   - Position-level P&L percentage

3. **Active Trading Signals**
   - Stock symbol
   - Signal type (BUY/SELL/HOLD)
   - Entry price
   - Signal confidence
   - Signal time

4. **Recent Closed Trades**
   - Symbol and prices
   - Quantity
   - Realized P&L
   - Trade performance

5. **Performance Metrics**
   - Total trades
   - Winning/losing trades
   - Win rate
   - Profit factor
   - Average profit/loss

6. **Controls**
   - Start/Stop engine
   - Manual analysis trigger
   - Data export

## API Endpoints

### Portfolio & Positions
- `GET /api/portfolio` - Get portfolio statistics
- `GET /api/positions` - Get open positions
- `GET /api/trades` - Get closed trades

### Signals & Analysis
- `GET /api/signals` - Get active signals
- `POST /api/analyze` - Trigger manual analysis
- `GET /api/performance` - Get performance report

### Engine Control
- `GET /api/engine/status` - Check engine status
- `POST /api/engine/start` - Start trading engine
- `POST /api/engine/stop` - Stop trading engine

### Data Management
- `GET /api/export` - Export trades and statistics

## Configuration Details

### Risk Management Settings

```yaml
trading:
  max_loss_per_trade: 2.0      # Max loss per trade (%)
  max_daily_loss: 5.0          # Max daily loss (%)
  max_positions: 10            # Max concurrent positions
  position_size: 1.0           # Base position size
  
  # Exit Strategy
  profit_target: 3.0           # Take profit at 3%
  stop_loss: 1.5               # Stop loss at 1.5%
  trailing_stop: 0.5           # Trailing stop
```

### News Sources

Default monitored stocks:
- INFY, TCS, RELIANCE, WIPRO, HDFC
- ICICIBANK, MARUTI, BAJAJFINSV, LT, HCLTECH

Edit in `config.yaml` to add/remove stocks.

## Trading Logic

### Signal Generation Process

1. **News Aggregation**
   - Scrape news from multiple sources every hour
   - Extract relevant stock mentions
   - Store in database

2. **Sentiment Analysis**
   - Use LLM to analyze news sentiment
   - Generate trading signals (BUY/SELL/HOLD)
   - Calculate confidence scores

3. **Signal Aggregation**
   - Combine signals from multiple news sources
   - Calculate consensus signal
   - Filter by confidence threshold

4. **Trade Execution**
   - Check position sizing rules
   - Verify capital availability
   - Place orders in simulator or broker API
   - Track P&L in real-time

5. **End-of-Day Close**
   - Automatically close all positions at market close
   - Calculate daily P&L
   - Reset for next trading day

## Performance Metrics

The system tracks:
- **P&L**: Profit/Loss per trade and total
- **Win Rate**: Percentage of profitable trades
- **Profit Factor**: Ratio of gross profit to gross loss
- **Average Win/Loss**: Mean profit/loss per trade
- **Return %**: Overall return on initial capital
- **Sharpe Ratio**: Risk-adjusted returns

## Database

SQLite database stores:
- News articles with sentiment analysis
- Trading signals
- Executed trades
- Portfolio snapshots
- Sentiment history

Access database:
```bash
sqlite3 data/smarttrader.db
```

## Logging

Log files are saved to `logs/smarttrader.log`

View logs:
```bash
tail -f logs/smarttrader.log
```

## Troubleshooting

### News not being aggregated
- Check network connection
- Verify news sources are accessible
- Check API rate limits

### No trading signals generated
- Ensure recent news exists
- Check LLM API key configuration
- Verify confidence threshold settings

### Simulator not showing P&L
- Check that trades are being executed
- Verify capital is sufficient
- Look at logs for error messages

### Dashboard not connecting
- Ensure Flask server is running
- Check port 5000 is available
- Verify browser JavaScript is enabled

## Development

### Adding New News Sources

Edit `src/news/aggregator.py`:

```python
def scrape_newsource(self) -> List[Dict]:
    """Scrape news source"""
    articles = []
    try:
        # Your scraping logic
        pass
    except Exception as e:
        logger.error(f"Error scraping: {e}")
    return articles
```

### Customizing Trading Logic

Edit `src/trading/engine.py`:

```python
def _execute_signal(self, symbol: str, signal_data: Dict):
    # Your custom trading logic
    pass
```

### Adding New Indicators

Create in `src/analysis/`:

```python
class TechnicalAnalysis:
    def calculate_rsi(self, data):
        # RSI calculation
        pass
```

## Disclaimer

This tool is for educational and research purposes. 

**⚠️ WARNING:**
- Always test thoroughly in simulator mode before live trading
- Past performance does not guarantee future results
- Financial trading involves significant risk
- Use proper risk management
- Never invest more than you can afford to lose

## Support & Contributing

For issues, questions, or contributions, please refer to the documentation or create an issue in the project repository.

## License

This project is provided as-is for educational purposes.

---

**Last Updated**: May 2026
**Version**: 1.0.0
