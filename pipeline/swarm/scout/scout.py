import os
import json
import logging
from dotenv import load_dotenv

import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from swarm.shared.swarm_sdk import SwarmAgent
from swarm.shared.constants import SHARED_DIR, TAXONOMY_FILE
from swarm.shared.decision_logger import decision_logger

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - Scout - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

SCOUT_OUTPUT = os.path.join(SHARED_DIR, "scouted_topics.json")

class ScoutAgent:
    def __init__(self):
        self.agent = SwarmAgent("Scout")
        self.taxonomy_context = ""
        try:
            if os.path.exists(TAXONOMY_FILE):
                with open(TAXONOMY_FILE, "r") as f:
                    self.taxonomy_context = f.read()
        except:
            pass

    def run(self):
        prompt = f"""
        You are the Intelligence Scout for a precious metals and macroeconomic finance publisher.
        Your job is to identify 10 trending, high-value, long-tail search queries (keywords) that investors are likely searching right now.
        Categories to explore: Gold IRAs, Silver Stacking, Crypto IRAs, Central Bank Policy, and Inflation Hedging.
        
        To ensure we build a comprehensive moat, look at our editorial strategy:
        {self.taxonomy_context[:5000]}
        
        Output ONLY a JSON list of strings (the exact keywords).
        Example: ["is gold a good hedge against inflation 2026", "goldco fees review", "how to buy physical silver anonymous"]
        """
        try:
            response = self.agent.think(prompt, system_message="SEO Intelligence Scout. JSON List Only.")
            cleaned = response.replace("```json", "").replace("```", "").strip()
            start = cleaned.find("[")
            end = cleaned.rfind("]")
            if start != -1 and end != -1:
                cleaned = cleaned[start:end+1]
            topics = json.loads(cleaned)
            
            if not os.path.exists(SHARED_DIR):
                os.makedirs(SHARED_DIR)
                
            with open(SCOUT_OUTPUT, "w") as f:
                json.dump(topics, f, indent=2)
                
            logger.info(f"Scout identified {len(topics)} new keywords.")
            decision_logger.log(
                agent_name="Scout",
                action="Trend Identification",
                decision=f"Identified {len(topics)} trending keywords",
                rationale=f"Selected these keywords based on 5 core categories and strategy taxonomy: {', '.join(topics)}"
            )
        except Exception as e:
            logger.error(f"Scout failed: {e}")

if __name__ == "__main__":
    ScoutAgent().run()
