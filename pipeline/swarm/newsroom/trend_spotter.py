import feedparser
import logging
from pytrends.request import TrendReq
from datetime import datetime

logging.basicConfig(level=logging.INFO, format='%(asctime)s - TrendSpotter - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class TrendSpotter:
    def __init__(self):
        self.rss_feeds = [
            "https://www.kitco.com/rss/latestnews.xml",
            "https://www.cnbc.com/id/10000664/device/rss/rss.html", # Finance
            "https://feeds.feedburner.com/zerohedge/feed" # Macro (Use with caution)
        ]
        self.pytrends = TrendReq(hl='en-US', tz=360)

    def fetch_rss_news(self):
        """Fetches top news from configured RSS feeds."""
        news_items = []
        for url in self.rss_feeds:
            try:
                feed = feedparser.parse(url)
                logger.info(f"Parsed {len(feed.entries)} entries from {url}")
                for entry in feed.entries[:5]: # Top 5 per feed
                    news_items.append({
                        "title": entry.title,
                        "link": entry.link,
                        "source": feed.feed.get('title', 'Unknown Source'),
                        "published": entry.get('published', str(datetime.now())),
                        "type": "RSS"
                    })
            except Exception as e:
                logger.error(f"Failed to fetch RSS {url}: {e}")
        return news_items

    def fetch_google_trends(self, keywords=["Gold Price", "Silver Price", "Inflation"]):
        """Fetches trending interest for keywords."""
        trends = []
        try:
            self.pytrends.build_payload(keywords, cat=0, timeframe='now 1-d')
            data = self.pytrends.interest_over_time()
            if not data.empty:
                # Calculate average interest
                for kw in keywords:
                    avg_score = data[kw].mean()
                    if avg_score > 75: # High interest threshold
                        trends.append({
                            "title": f"Spike in '{kw}' Interest",
                            "link": f"https://trends.google.com/trends/explore?q={kw}",
                            "source": "Google Trends",
                            "score": avg_score,
                            "type": "TREND"
                        })
        except Exception as e:
             # Pytrends often fails due to rate limits. Fail gracefully.
             logger.warning(f"Google Trends fetch failed (Rate Limit?): {e}")
        return trends

    def get_consolidated_intel(self):
        news = self.fetch_rss_news()
        trends = self.fetch_google_trends()
        return news + trends

if __name__ == "__main__":
    spotter = TrendSpotter()
    intel = spotter.get_consolidated_intel()
    import json
    print(json.dumps(intel, indent=2))
