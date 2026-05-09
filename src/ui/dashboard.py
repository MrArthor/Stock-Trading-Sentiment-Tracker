"""
Web Dashboard for SmartTrader
"""
from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import logging
from datetime import datetime
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Dashboard:
    """Web dashboard for monitoring and controlling trades"""
    
    def __init__(self, trading_engine, host: str = "0.0.0.0", port: int = 5000):
        self.app = Flask(__name__)
        CORS(self.app)
        
        self.trading_engine = trading_engine
        self.host = host
        self.port = port
        
        self._setup_routes()
    
    def _setup_routes(self):
        """Setup Flask routes"""
        
        @self.app.route('/')
        def index():
            return render_template('index.html')
        
        @self.app.route('/api/portfolio')
        def get_portfolio():
            """Get portfolio statistics"""
            stats = self.trading_engine.get_portfolio_stats()
            return jsonify(stats)
        
        @self.app.route('/api/positions')
        def get_positions():
            """Get open positions"""
            positions = self.trading_engine.get_open_positions()
            return jsonify(positions)
        
        @self.app.route('/api/signals')
        def get_signals():
            """Get active signals"""
            signals = self.trading_engine.get_active_signals()
            return jsonify(signals)
        
        @self.app.route('/api/performance')
        def get_performance():
            """Get performance report"""
            report = self.trading_engine.get_performance_report()
            return jsonify(report)
        
        @self.app.route('/api/trades')
        def get_trades():
            """Get closed trades"""
            if self.trading_engine.use_simulator:
                trades = self.trading_engine.simulator.get_closed_trades()
                return jsonify(trades)
            return jsonify([])
        
        @self.app.route('/api/engine/start', methods=['POST'])
        def start_engine():
            """Start trading engine"""
            try:
                self.trading_engine.start()
                return jsonify({'status': 'started'})
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/engine/stop', methods=['POST'])
        def stop_engine():
            """Stop trading engine"""
            try:
                self.trading_engine.stop()
                return jsonify({'status': 'stopped'})
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/engine/status')
        def engine_status():
            """Get engine status"""
            return jsonify({
                'running': self.trading_engine.running,
                'use_simulator': self.trading_engine.use_simulator,
                'timestamp': datetime.now().isoformat()
            })
        
        @self.app.route('/api/analyze', methods=['POST'])
        def manual_analyze():
            """Manually trigger analysis"""
            try:
                self.trading_engine.analyze_and_trade()
                return jsonify({'status': 'analyzed'})
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/export', methods=['GET'])
        def export_data():
            """Export trades and statistics"""
            try:
                if self.trading_engine.use_simulator:
                    self.trading_engine.simulator.export_trades(
                        './data/trades_export.json'
                    )
                    return jsonify({'status': 'exported'})
                return jsonify({'error': 'Not using simulator'}), 400
            except Exception as e:
                return jsonify({'error': str(e)}), 500
    
    def run(self, debug: bool = False):
        """Run the dashboard"""
        logger.info(f"Starting dashboard at http://{self.host}:{self.port}")
        self.app.run(host=self.host, port=self.port, debug=debug)
