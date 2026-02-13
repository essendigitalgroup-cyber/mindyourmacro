import os
import json
import logging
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
logging.basicConfig(level=logging.INFO, format='%(asctime)s - Scout - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

SHARED_DIR = os.path.join(os.path.dirname(__file__), "../../data/shared")
SEED_TOPICS_FILE = os.path.join(SHARED_DIR, "seed_topics.json")
OUTPUT_FILE = os.path.join(SHARED_DIR, "scout_gaps.json")

class ScoutAgent:
    def __init__(self):
        self.agent = SwarmAgent("Scout")
        self.tavily_key = os.getenv("TAVILY_API_KEY")
        if not self.tavily_key:
            logger.warning("TAVILY_API_KEY not set. Using mock mode or failing.")
            # For now, let's assume the user has set it or will set it.
        else:
            self.tavily = TavilyClient(api_key=self.tavily_key)
            
    def load_seed_topics(self):
        """Loads topics to investigate."""
        if not os.path.exists(SEED_TOPICS_FILE):
             # Default fallback if file is missing
            return ["Gold IRA fees", "Best gold buying apps"]
        with open(SEED_TOPICS_FILE, "r") as f:
            return json.load(f)

    def search_competitors(self, topic):
        """Uses Tavily to find top ranking content for a topic."""
        if not self.tavily_key:
             return []
             
        try:
            logger.info(f"Scouting topic: {topic}")
            # We want 'news' or 'search' depth? 'search' is better for evergreen macro content.
            response = self.tavily.search(query=topic, search_depth="advanced", max_results=5)
            return response.get("results", [])
        except Exception as e:
            logger.error(f"Tavily search failed for '{topic}': {e}")
            return []

    def analyze_gap(self, topic, results):
        """
        Uses the LLM to analyze the search results and determine if there is a 'Market Gap'.
        Looking for:
        1. Thin content (short snippets).
        2. Outdated content (old dates).
        3. Reddit threads in top 3 (huge signal).
        4. Missed angle (e.g., no data tables).
        """
        if not results:
            return None

        # Prepare context for the LLM
        competitor_summary = []
        for res in results:
            competitor_summary.append(f"- URL: {res['url']}\n  Title: {res['title']}\n  Snippet: {res['content']}\n")
            
        competitor_text = "\n".join(competitor_summary)

        prompt = f"""
        You are a Competitive Intelligence Scout for a Macroeconomics blog ('Mind Your Macro').
        
        Analyze these top search results for the topic: "{topic}".
        
        Your Goal: Find a "WEAKNESS" in the current market logic.
        
        Criteria for a Gap:
        1. **Dated**: Are top results > 2 years old?
        2. **Thin**: Are they short, shallow checks?
        3. **Forum Ranking**: Is a Reddit/Quora thread in the top 3? (This means users want real talk, not SEO spam).
        4. **Missing Data**: Do they lack hard data/tables?
        
        If you find a gap, return a JSON object (and ONLY the JSON object).
        If NO clear gap exists (market is saturated with high-quality content), return {{ "gap_found": false }}.
        
        Gap JSON Structure:
        {{
            "gap_found": true,
            "gap_id": "auto_gen_id",
            "keyword": "{topic}",
            "competitor_ranking": "Brief summary of why top results are weak (e.g. 'Top result is a Reddit thread')",
            "gap_type": "Authority_Depth_Gap" | "Recency_Gap" | "Data_Gap",
            "priority_score": 8.5 (float 0-10 based on weakness magnitude),
            "reasoning": "Explanation of how we can win."
        }}
        
        Competitors:
        {competitor_text}
        """

        try:
            response = self.agent.think(prompt, system_message="You are a ruthless editor looking for market weakness.")
            # Clean response
            cleaned = response.replace("```json", "").replace("```", "").strip()
            data = json.loads(cleaned)
            return data if data.get("gap_found") else None
        except Exception as e:
            logger.error(f"Analysis failed for {topic}: {e}")
            return None

    def run(self):
        topics = self.load_seed_topics()
        identified_gaps = []
        
        for topic in topics:
            results = self.search_competitors(topic)
            gap = self.analyze_gap(topic, results)
            if gap:
                # Add timestamp and ID
                gap["gap_id"] = f"macro_{datetime.now().strftime('%Y%m%d')}_{len(identified_gaps)+1}"
                identified_gaps.append(gap)
                logger.info(f"Gap found for '{topic}': {gap['reasoning']}")
            else:
                logger.info(f"No gap found for '{topic}'.")

        # Save to shared file for The Judge
        if identified_gaps:
            with open(OUTPUT_FILE, "w") as f:
                json.dump(identified_gaps, f, indent=2)
            logger.info(f"Saved {len(identified_gaps)} gaps to {OUTPUT_FILE}")
        else:
            logger.info("Scout run complete. No gaps found.")

if __name__ == "__main__":
    scout = ScoutAgent()
    scout.run()
