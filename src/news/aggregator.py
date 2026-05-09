"""
News Scraper and Aggregator
"""
import requests
import feedparser
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
from typing import List, Dict
import re
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class NewsAggregator:
    """Aggregates news from multiple sources"""
    
    def __init__(self):
        self.sources = {
            'economictimes': 'https://feeds.economictimes.indiatimes.com/markets/news',
            'moneycontrol': 'https://feeds.moneycontrol.com/mcnews/',
            'reuters_india': 'https://feeds.reuters.com/reuters/businessNews',
            'bseindia': 'https://www.bseindia.com',
        }
        
        self.stocks = [
            "INFY", "TCS", "RELIANCE", "WIPRO", "HDFC", 
            "ICICIBANK", "MARUTI", "BAJAJFINSV", "LT", "HCLTECH"
        ]
    
    def scrape_economictimes(self) -> List[Dict]:
        """Scrape Economic Times news"""
        articles = []
        try:
            url = 'https://feeds.economictimes.indiatimes.com/markets/news'
            feed = feedparser.parse(url)
            
            for entry in feed.entries[:20]:
                article = {
                    'title': entry.get('title', ''),
                    'content': entry.get('summary', ''),
                    'url': entry.get('link', ''),
                    'source': 'Economic Times',
                    'published_at': datetime(*entry.published_parsed[:6]) if hasattr(entry, 'published_parsed') else datetime.now(),
                    'stocks': self._extract_stocks(entry.get('title', '') + ' ' + entry.get('summary', ''))
                }
                articles.append(article)
            
            logger.info(f"Scraped {len(articles)} articles from Economic Times")
        except Exception as e:
            logger.error(f"Error scraping Economic Times: {e}")
        
        return articles
    
    def scrape_moneycontrol(self) -> List[Dict]:
        """Scrape Moneycontrol news"""
        articles = []
        try:
            url = 'https://www.moneycontrol.com/news/markets/'
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find news items (adjust selectors based on current website structure)
            news_items = soup.find_all('div', class_='article-item')[:20]
            
            for item in news_items:
                title_elem = item.find('h3')
                link_elem = item.find('a')
                
                if title_elem and link_elem:
                    article = {
                        'title': title_elem.get_text().strip(),
                        'url': link_elem.get('href', ''),
                        'source': 'Moneycontrol',
                        'published_at': datetime.now(),
                        'stocks': self._extract_stocks(title_elem.get_text())
                    }
                    articles.append(article)
            
            logger.info(f"Scraped {len(articles)} articles from Moneycontrol")
        except Exception as e:
            logger.error(f"Error scraping Moneycontrol: {e}")
        
        return articles
    
    def scrape_reuters(self) -> List[Dict]:
        """Scrape Reuters India news"""
        articles = []
        try:
            url = 'https://www.reuters.com/business/india-business/'
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            news_items = soup.find_all('h3')[:20]
            
            for item in news_items:
                link = item.find('a')
                if link:
                    article = {
                        'title': link.get_text().strip(),
                        'url': link.get('href', ''),
                        'source': 'Reuters',
                        'published_at': datetime.now(),
                        'stocks': self._extract_stocks(link.get_text())
                    }
                    articles.append(article)
            
            logger.info(f"Scraped {len(articles)} articles from Reuters")
        except Exception as e:
            logger.error(f"Error scraping Reuters: {e}")
        
        return articles
    
    def _extract_stocks(self, text: str) -> List[str]:
        """Extract stock symbols from text"""
        found_stocks = []
        text_upper = text.upper()
        
        for stock in self.stocks:
            if stock in text_upper:
                # Check it's not part of another word
                pattern = r'\b' + stock + r'\b'
                if re.search(pattern, text_upper):
                    found_stocks.append(stock)
        
        return list(set(found_stocks))
    
    def aggregate_all_news(self) -> List[Dict]:
        """Aggregate news from all sources"""
        all_news = []
        
        all_news.extend(self.scrape_economictimes())
        all_news.extend(self.scrape_moneycontrol())
        all_news.extend(self.scrape_reuters())
        
        # Remove duplicates based on URL
        seen_urls = set()
        unique_news = []
        
        for article in all_news:
            if article['url'] not in seen_urls:
                seen_urls.add(article['url'])
                unique_news.append(article)
        
        logger.info(f"Total unique articles aggregated: {len(unique_news)}")
        return unique_news
