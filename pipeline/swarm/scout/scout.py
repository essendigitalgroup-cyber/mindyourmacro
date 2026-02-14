import os
import json
import logging
import time
import requests
from datetime import datetime
from dotenv import load_dotenv

# Ensure swarm package is accessible
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from swarm.shared.swarm_sdk import SwarmAgent
from tavily import TavilyClient

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - Scout (Harvester) - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

from swarm.shared.constants import SHARED_DIR, POSTS_DIR, DRAFTS_DIR, BRIEFS_DIR, RESEARCH_DIR, SEED_TOPICS_FILE, SOUL_FILE
SEED_TOPICS_FILE = os.path.join(SHARED_DIR, "seed_topics.json")
OUTPUT_FILE = os.path.join(SHARED_DIR, "scout_gaps.json")
CACHE_FILE = os.path.join(SHARED_DIR, "scout_cache.json")
CACHE_TTL_HOURS = 24

class ScoutAgent:
    def __init__(self):
        self.agent = SwarmAgent("Scout")
        self.tavily_key = os.getenv("TAVILY_API_KEY")
        if self.tavily_key:
            self.tavily = TavilyClient(api_key=self.tavily_key)
        else:
            self.tavily = None
            logger.warning("No TAVILY_API_KEY found. SERP analysis will be limited.")

    def load_seed_topics(self):
        """Loads broad seed topics (e.g., 'Gold IRA')."""
        if not os.path.exists(SEED_TOPICS_FILE):
            logger.warning("Seed topics file missing. Using defaults.")
            return ["Gold IRA"]
        with open(SEED_TOPICS_FILE, "r") as f:
            return json.load(f)

    def get_google_suggestions(self, query):
        """
        Hits the unofficial Google Suggest API.
        Returns a list of suggestion strings.
        """
        url = f"http://suggestqueries.google.com/complete/search?client=firefox&q={query}"
        try:
            # Add a slight delay to be polite
            time.sleep(0.5)
            response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'})
            if response.status_code == 200:
                data = response.json()
                # data[0] is original query, data[1] is list of suggestions
                return data[1]
            else:
                logger.warning(f"Suggest API returned {response.status_code}")
                return []
        except Exception as e:
            logger.error(f"Suggest API failed for '{query}': {e}")
            return []

    def harvest_long_tails(self, seed):
        """
        Iterates through Alphabet Soup + Questions to find long-tails.
        """
        long_tails = set()
        
        # 1. Direct Expansion
        base_suggestions = self.get_google_suggestions(seed)
        long_tails.update(base_suggestions)
        
        # 2. Modifiers (vs, for, pricing, review) 
        # (Simplified to save time, can expand to a-z loop if needed)
        modifiers = [" vs ", " for ", " review", " cost", " reddit"]
        for mod in modifiers:
            mod_suggestions = self.get_google_suggestions(f"{seed}{mod}")
            long_tails.update(mod_suggestions)
            
        # Filter: keep only phrases with 4+ words (high intent)
        filtered = [term for term in long_tails if len(term.split()) >= 4]
        return list(filtered)[:10]  # Cap at top 10 per seed to manage volume

    def check_competition_level(self, keyword):
        """
        Checks if the top results for a keyword are 'weak' (Forums, Social Media).
        Returns metadata if weak, None if strong.
        """
        if not self.tavily:
            return None # Cannot check without SERP tool
            
        try:
            logger.info(f"Checking SERP for: {keyword}")
            response = self.tavily.search(query=keyword, max_results=5)
            results = response.get("results", [])
            
            weak_domains = ["reddit.com", "quora.com", "twitter.com", "x.com", "tiktok.com", "pinterest.com"]
            
            top_3_is_weak = False
            weakness_reason = ""
            
            for i, res in enumerate(results[:3]):
                for domain in weak_domains:
                    if domain in res['url']:
                        top_3_is_weak = True
                        weakness_reason = f"Top result #{i+1} is {domain}"
                        break
                if top_3_is_weak:
                    break
            
            if top_3_is_weak:
                return {
                    "keyword": keyword,
                    "competitor_ranking": weakness_reason,
                    "gap_type": "Community_Gap", # It's a gap because users are relying on forums
                    "priority_score": 9.0, # High priority because forums = user pain
                    "reasoning": f"Google is ranking a forum thread ({weakness_reason}). This indicates a lack of high-quality authoritative content."
                }
            
            return None

        except Exception as e:
            logger.error(f"SERP check failed for {keyword}: {e}")
            return None

    def _cache_is_fresh(self):
        """Returns True if cache exists and is under CACHE_TTL_HOURS old."""
        if not os.path.exists(CACHE_FILE):
            return False
        try:
            with open(CACHE_FILE, "r") as f:
                cache = json.load(f)
            cached_at = datetime.fromisoformat(cache.get("cached_at", "2000-01-01"))
            age_hours = (datetime.now() - cached_at).total_seconds() / 3600
            if age_hours < CACHE_TTL_HOURS:
                logger.info(f"Scout cache is {age_hours:.1f}h old (fresh). Skipping harvest.")
                return True
        except Exception:
            pass
        return False

    def _write_cache(self, gaps):
        """Writes results to cache with timestamp."""
        cache = {
            "cached_at": datetime.now().isoformat(),
            "gaps": gaps,
        }
        with open(CACHE_FILE, "w") as f:
            json.dump(cache, f, indent=2)
        logger.info(f"Scout cache written ({len(gaps)} gaps).")

    def run(self):
        # Check cache first
        if self._cache_is_fresh():
            with open(CACHE_FILE, "r") as f:
                cache = json.load(f)
            # Copy cached gaps to output
            with open(OUTPUT_FILE, "w") as f:
                json.dump(cache["gaps"], f, indent=2)
            logger.info(f"Loaded {len(cache['gaps'])} gaps from cache.")
            return

        seeds = self.load_seed_topics()
        all_gaps = []
        
        for seed in seeds:
            logger.info(f"Harvesting: {seed}...")
            long_tails = self.harvest_long_tails(seed)
            logger.info(f"Found {len(long_tails)} long-tails. Checking competition...")
            
            for kw in long_tails:
                gap = self.check_competition_level(kw)
                if gap:
                    gap["gap_id"] = f"auto_{int(time.time())}_{len(all_gaps)}"
                    all_gaps.append(gap)
                    logger.info(f"!! GAP FOUND !! {kw} -> {gap['competitor_ranking']}")
        
        # Save results
        if all_gaps:
            with open(OUTPUT_FILE, "w") as f:
                json.dump(all_gaps, f, indent=2)
            self._write_cache(all_gaps)
            logger.info(f"Saved {len(all_gaps)} Verified Gaps to {OUTPUT_FILE}")
        else:
            logger.info("Run detailed. No forum-dominated gaps found.")

if __name__ == "__main__":
    scout = ScoutAgent()
    scout.run()
