import logging
import json
import os
from swarm.shared.swarm_sdk import SwarmAgent
from swarm.shared.constants import DATA_DIR
from pipeline.swarm.newsroom.trend_spotter import TrendSpotter

logging.basicConfig(level=logging.INFO, format='%(asctime)s - EditorialBoard - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class EditorialBoardAgent:
    def __init__(self):
        self.agent = SwarmAgent("Editorial Board")
        self.spotter = TrendSpotter()
        self.approved_topics_path = os.path.join(DATA_DIR, 'approved_topics.json')

    def run_daily_meeting(self):
        """Fetches news, filters it, and potentially approves new topics."""
        logger.info("📰 Convening Editorial Board...")
        
        # 1. Get Intel
        intel = self.spotter.get_consolidated_intel()
        if not intel:
            logger.info("No fresh news found today.")
            return

        # 2. Review Intel
        approved_topics = self._review_intel(intel)
        
        # 3. Update Pipeline
        if approved_topics:
            self._save_topics(approved_topics)
            logger.info(f"✅ Approved {len(approved_topics)} new topics for production.")
        else:
            logger.info("❌ No topics approved today.")

    def _review_intel(self, intel):
        """LLM Filter for News Items."""
        
        # Load existing topics to avoid duplicates
        existing_keywords = []
        if os.path.exists(self.approved_topics_path):
            with open(self.approved_topics_path, 'r') as f:
                existing = json.load(f)
                existing_keywords = [t['keyword'] for t in existing]

        prompt = f"""
        You are the Editor-in-Chief of 'Mind Your Macro'.
        Your Goal: Select High-Value News Topics for our daily content cycle.
        
        CRITERIA:
        1. **Relevance:** Must benefit a US Retirement Investor (Gold IRAs, Inflation, Market Crashes).
        2. **Impact:** Ignore "Daily Fluff". Only select impactful macro events.
        3. **Balance:** We want max 3 news topics per day.
        
        INTEL FEED:
        {json.dumps(intel, indent=2)}
        
        EXISTING QUEUE (Duplicate Check):
        {existing_keywords}
        
        INSTRUCTIONS:
        - Analyze the Intel Feed.
        - Select 0-3 items that are worthy of a 3,000-word analysis.
        - Generate a strong SEO Keyword and a "Gap ID" for each.
        - If nothing is good enough, return an empty list.
        
        OUTPUT JSON:
        [
            {{
                "keyword": "Silver Price Prediction 2026",
                "gap_id": "news_silver_pred_2026_feb",
                "competitor_ranking": "News Spike - High Urgency",
                "search_volume": 50000
            }}
        ]
        """
        try:
            response = self.agent.think(prompt, system_message="Editor-in-Chief. JSON Only.")
            cleaned = response.replace("```json", "").replace("```", "").strip()
            return json.loads(cleaned)
        except Exception as e:
            logger.error(f"Editorial review failed: {e}")
            return []

    def _save_topics(self, new_topics):
        """Appends new topics to approved_topics.json."""
        current_topics = []
        if os.path.exists(self.approved_topics_path):
            with open(self.approved_topics_path, 'r') as f:
                current_topics = json.load(f)
        
        # Append unique
        start_count = len(current_topics)
        existing_ids = [t['gap_id'] for t in current_topics]
        
        for topic in new_topics:
            if topic['gap_id'] not in existing_ids:
                current_topics.append(topic)
        
        if len(current_topics) > start_count:
            with open(self.approved_topics_path, 'w') as f:
                json.dump(current_topics, f, indent=2)

if __name__ == "__main__":
    editor = EditorialBoardAgent()
    editor.run_daily_meeting()
