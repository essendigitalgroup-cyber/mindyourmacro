import os
import json
import logging
from dotenv import load_dotenv

import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from swarm.shared.swarm_sdk import SwarmAgent

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - Judge - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

from swarm.shared.constants import SHARED_DIR, POSTS_DIR, DRAFTS_DIR, BRIEFS_DIR, RESEARCH_DIR, SEED_TOPICS_FILE, SOUL_FILE
INPUT_FILE = os.path.join(SHARED_DIR, "scout_gaps.json")
OUTPUT_FILE = os.path.join(SHARED_DIR, "approved_topics.json")

class JudgeAgent:
    def __init__(self):
        self.agent = SwarmAgent("Judge")
        
    def evaluate_gap(self, gap_data):
        """
        Applies The Judge's Rubric:
        1. Contrarian Score (0-10)
        2. Monetization Score (0-10)
        3. Viral Hook (0-10)
        
        Total must be > 7.5 average (or > 22 total) to pass.
        """
        prompt = f"""
        You are The Judge. Your job is to KILL boring ideas.
        
        Evaluate this content opportunity:
        - Topic: {gap_data['keyword']}
        - Market Gap: {gap_data['competitor_ranking']}
        - Reasoning: {gap_data['reasoning']}
        
        Score it on these 3 criteria (0-10):
        1. **Contrarian Score**: Does this challenge the status quo? (10 = "Everything you know is wrong", 0 = "Water is wet")
        2. **Monetization Score**: Is there a clear affiliate path (Gold, Silver, Crypto, Security)? (10 = Direct high-ticket affiliate, 0 = No product)
        3. **Viral Hook**: Can we write a title that triggers Fear or Greed? (10 = "The Dollar Dies Tomorrow", 0 = "Economic update")
        
        Return ONLY a JSON object:
        {{
            "scores": {{ "contrarian": 8, "monetization": 9, "viral": 7 }},
            "total_score": 24,
            "verdict": "APPROVED" | "REJECTED",
            "critique": "One sentence explanation."
        }}
        """
        
        try:
            response = self.agent.think(prompt, system_message="You represent the ruthless editorial board.")
            cleaned = response.replace("```json", "").replace("```", "").strip()
            result = json.loads(cleaned)
            
            # Auto-reject if total score < 22 (avg 7.3)
            if result["total_score"] < 22:
                result["verdict"] = "REJECTED"
                
            return result
        except Exception as e:
            logger.error(f"Judge failed on {gap_data['keyword']}: {e}")
            return None

    def run(self):
        if not os.path.exists(INPUT_FILE):
            logger.warning("No scout gaps found to judge.")
            return

        with open(INPUT_FILE, "r") as f:
            gaps = json.load(f)
            
        approved_topics = []
        
        for gap in gaps:
            logger.info(f"Judging: {gap['keyword']}...")
            verdict = self.evaluate_gap(gap)
            
            if verdict and verdict["verdict"] == "APPROVED":
                gap["judge_score"] = verdict["total_score"]
                gap["judge_critique"] = verdict["critique"]
                approved_topics.append(gap)
                logger.info(f"APPROVED! Score: {verdict['total_score']}")
            else:
                logger.info(f"REJECTED. Score: {verdict['total_score'] if verdict else 'N/A'}")

        with open(OUTPUT_FILE, "w") as f:
            json.dump(approved_topics, f, indent=2)
        logger.info(f"Session Complete. {len(approved_topics)} topics approved for Orion.")

if __name__ == "__main__":
    judge = JudgeAgent()
    judge.run()
