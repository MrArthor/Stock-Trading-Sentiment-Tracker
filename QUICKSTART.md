# SmartTrader Quick Start Guide

## 1. Installation Steps

### Step 1: Navigate to Project Directory
```bash
cd /home/vansh/Desktop/Code/SmartTrader
```

### Step 2: Create Virtual Environment (Recommended)
```bash
python3 -m venv venv
source venv/bin/activate
# On Windows: venv\Scripts\activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Setup Configuration

1. Open `config/config.yaml`
2. Update LLM API key:
   ```yaml
   llm:
     api_key: "your-groq-api-key"
   ```
   
   Get API key from: https://console.groq.com/keys

3. Add stocks to monitor (optional):
   ```yaml
   stocks:
     - "SYMBOL1"
     - "SYMBOL2"
   ```

### Step 5: Set Environment Variable
```bash
export GROQ_API_KEY="your-api-key"
```

## 2. Running SmartTrader

### Simulator Mode (Recommended for Testing)
```bash
python main.py
```

Then open browser: `http://localhost:5000`

### What Happens
1. ✅ Trading engine starts in simulator mode
2. ✅ News aggregation begins
3. ✅ LLM analysis runs every 5 minutes
4. ✅ Trading signals are generated
5. ✅ Simulator executes trades with realistic slippage
6. ✅ Dashboard displays real-time P&L

## 3. Using the Dashboard

### Portfolio Section
- Current capital and portfolio value
- P&L tracking (daily and total)
- Return percentage
- Win rate

### Open Positions
- Shows all active trades
- Entry and current prices
- Unrealized P&L
- Click to view details

### Active Signals
- Recent trading signals generated
- Confidence levels
- Signal type (BUY/SELL/HOLD)

### Controls
- **Start Engine**: Begin trading
- **Stop Engine**: Pause trading (keeps open positions)
- **Analyze Now**: Manually trigger news analysis
- **Export Data**: Download trades as JSON

## 4. Example Workflow

### Day 1: Initial Setup
```bash
# 1. Start application
python main.py

# 2. Visit http://localhost:5000
# 3. Click "Start Engine"

# 4. Monitor positions and P&L
# 5. View active signals

# 6. At end of day, positions auto-close
```

### Day 2: Analyze Performance
```bash
# 1. Start application
python main.py

# 2. Check "Performance Metrics" section
# 3. View closed trades
# 4. Export data for analysis
# 5. Click "Export Data" button

# 6. Analyze trades_export.json
```

## 5. API Endpoints Reference

### Get Current Status
```bash
curl http://localhost:5000/api/engine/status
```

### Get Portfolio
```bash
curl http://localhost:5000/api/portfolio
```

### Get Open Positions
```bash
curl http://localhost:5000/api/positions
```

### Get Trading Signals
```bash
curl http://localhost:5000/api/signals
```

### Trigger Analysis
```bash
curl -X POST http://localhost:5000/api/analyze
```

### Start Engine
```bash
curl -X POST http://localhost:5000/api/engine/start
```

### Stop Engine
```bash
curl -X POST http://localhost:5000/api/engine/stop
```

## 6. Configuration Tips

### Increase Trade Frequency
In `config/config.yaml`:
```yaml
trading:
  analysis_interval: 2  # Check every 2 minutes instead of 5
```

### Reduce Risk
```yaml
trading:
  max_loss_per_trade: 1.0      # 1% instead of 2%
  position_size: 0.5           # Smaller positions
```

### Increase Risk
```yaml
trading:
  max_loss_per_trade: 5.0      # 5% per trade
  position_size: 2.0           # Larger positions
```

### Monitor More Stocks
```yaml
stocks:
  - "INFY"
  - "TCS"
  - "RELIANCE"
  - "WIPRO"
  - "HDFC"
  - "ICICIBANK"
  - "MARUTI"
  - "BAJAJFINSV"
  - "LT"
  - "HCLTECH"
  - "SBIN"        # Add new
  - "AXIS"        # Add new
```

## 7. Troubleshooting

### Dashboard Not Loading
```bash
# Check if Flask is running
curl http://localhost:5000

# If not, restart with debug output
python main.py
```

### No Trades Executing
1. Check logs: `tail -f logs/smarttrader.log`
2. Verify news is being aggregated
3. Check LLM API key is valid
4. Ensure market hours or use simulator mode

### API Key Errors
```bash
# Verify environment variable
echo $GROQ_API_KEY

# Set if needed
export GROQ_API_KEY="your-key"

# Verify in config.yaml
cat config/config.yaml
```

### Database Errors
```bash
# Reset database
rm data/smarttrader.db

# It will be recreated on next run
python main.py
```

## 8. Live Trading (Advanced)

⚠️ **WARNING**: Only proceed after extensive simulator testing!

### Setup Live Trading
1. Get Zerodha API key: https://kite.zerodha.com
2. Update `config/config.yaml`:
   ```yaml
   simulator:
     enabled: false
   
   broker:
     api_key: "your-kite-api-key"
     secret_key: "your-secret"
   ```

3. Run with live trading enabled

### Risk Management Checklist
- [ ] Tested extensively in simulator (minimum 100 trades)
- [ ] Set tight stop losses
- [ ] Limited daily loss to 5% or less
- [ ] Set max positions limit
- [ ] Reduced initial position size
- [ ] Monitored first day of trading

## 9. Monitoring & Maintenance

### Check Logs Daily
```bash
tail -50 logs/smarttrader.log
```

### Export Weekly Reports
```bash
# Download trades from dashboard
# Or via terminal:
curl http://localhost:5000/api/export > weekly_report.json
```

### Performance Metrics Review
- Weekly win rate
- Average P&L per trade
- Profit factor
- Total return

## 10. Support

For issues:
1. Check logs: `logs/smarttrader.log`
2. Review README.md for details
3. Verify configuration in `config/config.yaml`
4. Test each component independently

---

**Happy Trading! 📈**
