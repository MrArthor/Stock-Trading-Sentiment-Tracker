"""
LLM-based Sentiment Analysis and Trading Signal Generation
"""
import os
from typing import Dict, Tuple
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SentimentAnalyzer:
    """Analyzes sentiment using LLM"""
    
    def __init__(self, provider: str = "groq", model: str = "mixtral-8x7b-32768"):
        self.provider = provider
        self.model = model
        self.client = self._init_client()
    
    def _init_client(self):
        """Initialize LLM client"""
        if self.provider == "groq":
            try:
                from groq import Groq
                api_key = os.getenv('GROQ_API_KEY')
                return Groq(api_key=api_key)
            except ImportError:
                logger.warning("Groq SDK not installed. Using fallback sentiment analysis.")
                return None
        elif self.provider == "openai":
            try:
                from openai import OpenAI
                api_key = os.getenv('OPENAI_API_KEY')
                return OpenAI(api_key=api_key)
            except ImportError:
                logger.warning("OpenAI SDK not installed. Using fallback sentiment analysis.")
                return None
        
        return None
    
    def analyze_sentiment(self, text: str, symbol: str = None) -> Dict:
        """
        Analyze sentiment of text using LLM
        Returns dict with sentiment_score (-1 to 1) and label
        """
        
        if self.client and self.provider == "groq":
            return self._analyze_with_groq(text, symbol)
        else:
            return self._analyze_fallback(text, symbol)
    
    def _analyze_with_groq(self, text: str, symbol: str = None) -> Dict:
        """Analyze sentiment using Groq LLM"""
        try:
            prompt = f"""
            Analyze the sentiment of the following text about {'stock ' + symbol if symbol else 'stocks'}.
            
            Text: {text}
            
            Provide your analysis in the following JSON format:
            {{
                "sentiment_score": <float from -1 to 1>,
                "sentiment_label": "<BULLISH|NEUTRAL|BEARISH>",
                "confidence": <float from 0 to 1>,
                "trading_signal": "<BUY|HOLD|SELL>",
                "reasoning": "<brief explanation>"
            }}
            
            Only respond with the JSON, no other text.
            """
            
            message = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            response_text = message.content[0].text
            
            # Parse JSON response
            import json
            result = json.loads(response_text)
            return result
            
        except Exception as e:
            logger.error(f"Error analyzing sentiment with Groq: {e}")
            return self._analyze_fallback(text, symbol)
    
    def _analyze_fallback(self, text: str, symbol: str = None) -> Dict:
        """Fallback sentiment analysis using keyword matching"""
        try:
            from textblob import TextBlob
            
            blob = TextBlob(text)
            polarity = blob.sentiment.polarity
            
            if polarity > 0.1:
                label = "BULLISH"
                signal = "BUY"
            elif polarity < -0.1:
                label = "BEARISH"
                signal = "SELL"
            else:
                label = "NEUTRAL"
                signal = "HOLD"
            
            return {
                "sentiment_score": float(polarity),
                "sentiment_label": label,
                "confidence": abs(polarity),
                "trading_signal": signal,
                "reasoning": f"TextBlob analysis: polarity {polarity:.2f}"
            }
        except:
            return {
                "sentiment_score": 0.0,
                "sentiment_label": "NEUTRAL",
                "confidence": 0.5,
                "trading_signal": "HOLD",
                "reasoning": "Fallback analysis"
            }


class TradingSignalGenerator:
    """Generates trading signals based on sentiment and market analysis"""
    
    def __init__(self):
        self.sentiment_analyzer = SentimentAnalyzer()
    
    def generate_signal(self, news_article: Dict, historical_data: Dict = None) -> Dict:
        """
        Generate trading signal from news article
        """
        
        # Analyze sentiment
        text = f"{news_article.get('title', '')} {news_article.get('content', '')}"
        sentiment = self.sentiment_analyzer.analyze_sentiment(text)
        
        # Extract stocks mentioned
        stocks = news_article.get('stocks', [])
        
        signals = []
        
        for stock in stocks:
            signal = {
                'symbol': stock,
                'signal_type': sentiment.get('trading_signal'),
                'confidence': sentiment.get('confidence', 0),
                'sentiment_label': sentiment.get('sentiment_label'),
                'source': news_article.get('source'),
                'reasoning': sentiment.get('reasoning'),
                'news_title': news_article.get('title'),
            }
            
            # Add price levels if historical data available
            if historical_data and stock in historical_data:
                signal.update(self._calculate_price_levels(
                    historical_data[stock],
                    sentiment.get('trading_signal')
                ))
            
            signals.append(signal)
        
        return signals
    
    def _calculate_price_levels(self, price_data: Dict, signal_type: str) -> Dict:
        """Calculate entry, target, and stop loss levels"""
        current_price = price_data.get('current_price', 0)
        
        if signal_type == "BUY":
            entry_price = current_price
            target_price = current_price * 1.03  # 3% profit target
            stop_loss = current_price * 0.985  # 1.5% stop loss
        elif signal_type == "SELL":
            entry_price = current_price
            target_price = current_price * 0.97  # 3% profit target
            stop_loss = current_price * 1.015  # 1.5% stop loss
        else:
            return {}
        
        return {
            'entry_price': entry_price,
            'target_price': target_price,
            'stop_loss': stop_loss
        }
    
    def aggregate_signals(self, signals_list: list) -> Dict:
        """Aggregate multiple signals for a stock"""
        if not signals_list:
            return {}
        
        # Group by symbol
        by_symbol = {}
        for signal in signals_list:
            symbol = signal['symbol']
            if symbol not in by_symbol:
                by_symbol[symbol] = []
            by_symbol[symbol].append(signal)
        
        # Calculate consensus
        consensus = {}
        for symbol, signals in by_symbol.items():
            buy_count = sum(1 for s in signals if s['signal_type'] == 'BUY')
            sell_count = sum(1 for s in signals if s['signal_type'] == 'SELL')
            hold_count = sum(1 for s in signals if s['signal_type'] == 'HOLD')
            
            total = len(signals)
            avg_confidence = sum(s['confidence'] for s in signals) / total
            
            if buy_count > sell_count:
                final_signal = 'BUY'
            elif sell_count > buy_count:
                final_signal = 'SELL'
            else:
                final_signal = 'HOLD'
            
            consensus[symbol] = {
                'signal': final_signal,
                'confidence': avg_confidence,
                'buy_signals': buy_count,
                'sell_signals': sell_count,
                'hold_signals': hold_count,
                'total_signals': total
            }
        
        return consensus
