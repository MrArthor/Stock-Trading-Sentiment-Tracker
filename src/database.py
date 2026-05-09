"""
Database Models for SmartTrader
"""
import sqlite3
from datetime import datetime
import json
from typing import List, Dict, Optional

class Database:
    def __init__(self, db_path: str = "./data/smarttrader.db"):
        self.db_path = db_path
        self.init_db()
    
    def get_connection(self):
        return sqlite3.connect(self.db_path)
    
    def init_db(self):
        """Initialize database tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # News Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS news (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                content TEXT,
                source TEXT,
                url TEXT UNIQUE,
                sentiment_score REAL,
                sentiment_label TEXT,
                stocks TEXT,
                published_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Trading Signals Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS trading_signals (
                id INTEGER PRIMARY KEY,
                symbol TEXT NOT NULL,
                signal_type TEXT,
                entry_price REAL,
                stop_loss REAL,
                target_price REAL,
                confidence REAL,
                news_source TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Trades Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS trades (
                id INTEGER PRIMARY KEY,
                symbol TEXT NOT NULL,
                entry_price REAL,
                entry_time TIMESTAMP,
                exit_price REAL,
                exit_time TIMESTAMP,
                quantity INTEGER,
                pnl REAL,
                pnl_percent REAL,
                status TEXT,
                signal_id INTEGER,
                FOREIGN KEY (signal_id) REFERENCES trading_signals(id)
            )
        ''')
        
        # Portfolio Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS portfolio (
                id INTEGER PRIMARY KEY,
                date DATE,
                capital REAL,
                positions TEXT,
                total_pnl REAL,
                daily_pnl REAL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Sentiment History Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sentiment_history (
                id INTEGER PRIMARY KEY,
                symbol TEXT,
                sentiment_score REAL,
                news_count INTEGER,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def insert_news(self, news_data: Dict):
        """Insert news article"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT OR IGNORE INTO news 
                (title, content, source, url, sentiment_score, sentiment_label, stocks, published_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                news_data.get('title'),
                news_data.get('content'),
                news_data.get('source'),
                news_data.get('url'),
                news_data.get('sentiment_score'),
                news_data.get('sentiment_label'),
                json.dumps(news_data.get('stocks', [])),
                news_data.get('published_at')
            ))
            conn.commit()
            return cursor.lastrowid
        except Exception as e:
            print(f"Error inserting news: {e}")
            return None
        finally:
            conn.close()
    
    def insert_trade(self, trade_data: Dict):
        """Insert trade record"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO trades 
                (symbol, entry_price, entry_time, quantity, status, signal_id)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                trade_data.get('symbol'),
                trade_data.get('entry_price'),
                trade_data.get('entry_time'),
                trade_data.get('quantity'),
                'OPEN',
                trade_data.get('signal_id')
            ))
            conn.commit()
            return cursor.lastrowid
        except Exception as e:
            print(f"Error inserting trade: {e}")
            return None
        finally:
            conn.close()
    
    def update_trade_exit(self, trade_id: int, exit_price: float, exit_time: datetime):
        """Update trade with exit information"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT entry_price, quantity FROM trades WHERE id = ?
            ''', (trade_id,))
            
            result = cursor.fetchone()
            if result:
                entry_price, quantity = result
                pnl = (exit_price - entry_price) * quantity
                pnl_percent = ((exit_price - entry_price) / entry_price) * 100
                
                cursor.execute('''
                    UPDATE trades 
                    SET exit_price = ?, exit_time = ?, pnl = ?, pnl_percent = ?, status = ?
                    WHERE id = ?
                ''', (exit_price, exit_time, pnl, pnl_percent, 'CLOSED', trade_id))
                
                conn.commit()
                return True
        except Exception as e:
            print(f"Error updating trade: {e}")
        finally:
            conn.close()
        
        return False
    
    def get_open_trades(self) -> List[Dict]:
        """Get all open trades"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM trades WHERE status = "OPEN"')
        rows = cursor.fetchall()
        conn.close()
        
        return rows
    
    def get_recent_news(self, limit: int = 50, symbol: Optional[str] = None) -> List[Dict]:
        """Get recent news"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if symbol:
            cursor.execute('''
                SELECT * FROM news 
                WHERE stocks LIKE ? 
                ORDER BY published_at DESC LIMIT ?
            ''', (f'%{symbol}%', limit))
        else:
            cursor.execute('''
                SELECT * FROM news 
                ORDER BY published_at DESC LIMIT ?
            ''', (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return rows
