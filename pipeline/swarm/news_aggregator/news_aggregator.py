"""
NewsAggregator Agent — fetches headlines from high-signal RSS feeds.
Outputs a JSON digest that Orion can use for NEWS/EDITORIAL content.
No API key required.
"""

import os
import json
import logging
import time
import xml.etree.ElementTree as ET
import requests
from datetime import datetime

import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

logging.basicConfig(level=logging.INFO, format='%(asctime)s - NewsAggregator - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

from swarm.shared.constants import SHARED_DIR, POSTS_DIR, DRAFTS_DIR, BRIEFS_DIR, RESEARCH_DIR, SEED_TOPICS_FILE, SOUL_FILE
OUTPUT_FILE = os.path.join(SHARED_DIR, "news_digest.json")

# High-signal, free RSS feeds mapped to content pillars
FEEDS = {
    "macro": [
        {"name": "CNBC Investing", "url": "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=15839069"},
    ],
    "gold": [
        {"name": "Kitco News", "url": "https://www.kitco.com/rss/"},
        {"name": "Investing.com Gold", "url": "https://www.investing.com/rss/news_14.rss"},
    ],
    "crypto": [
        {"name": "CoinDesk", "url": "https://www.coindesk.com/arc/outboundfeeds/rss/"},
    ],
    "geopolitics": [
        {"name": "OilPrice.com", "url": "https://oilprice.com/rss/main"},
    ],
}


class NewsAggregatorAgent:
    def __init__(self):
        self.headlines = []

    def fetch_feed(self, feed_info, pillar):
        """Parses a single RSS feed and extracts headlines."""
        name = feed_info["name"]
        url = feed_info["url"]
        try:
            resp = requests.get(url, timeout=15, headers={"User-Agent": "MindYourMacro/1.0"})
            if resp.status_code != 200:
                logger.warning(f"{name} returned {resp.status_code}")
                return

            root = ET.fromstring(resp.content)

            # Standard RSS 2.0 parsing
            items = root.findall(".//item")
            count = 0
            for item in items[:5]:  # Top 5 per feed
                title_el = item.find("title")
                link_el = item.find("link")
                desc_el = item.find("description")
                pub_el = item.find("pubDate")

                if title_el is not None and title_el.text:
                    entry = {
                        "source": name,
                        "pillar": pillar,
                        "title": title_el.text.strip(),
                        "url": link_el.text.strip() if link_el is not None and link_el.text else "",
                        "summary": (desc_el.text.strip()[:200] if desc_el is not None and desc_el.text else ""),
                        "published": pub_el.text.strip() if pub_el is not None and pub_el.text else "",
                    }
                    self.headlines.append(entry)
                    count += 1

            logger.info(f"  {name}: {count} headlines fetched")

        except ET.ParseError as e:
            logger.error(f"{name} XML parse error: {e}")
        except Exception as e:
            logger.error(f"{name} fetch failed: {e}")

    def run(self):
        logger.info("--- NewsAggregator: Scanning RSS feeds ---")
        self.headlines = []

        for pillar, feeds in FEEDS.items():
            logger.info(f"Pillar: {pillar}")
            for feed in feeds:
                self.fetch_feed(feed, pillar)
                time.sleep(0.5)  # Polite delay

        # Save digest
        digest = {
            "generated_at": datetime.now().isoformat(),
            "total_headlines": len(self.headlines),
            "headlines": self.headlines,
        }

        with open(OUTPUT_FILE, "w") as f:
            json.dump(digest, f, indent=2)

        logger.info(f"Saved {len(self.headlines)} headlines to {OUTPUT_FILE}")
        return digest


if __name__ == "__main__":
    agent = NewsAggregatorAgent()
    agent.run()
