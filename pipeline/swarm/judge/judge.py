import os
import json
import logging
import time
from dotenv import load_dotenv

import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from swarm.shared.swarm_sdk import SwarmAgent
from swarm.shared.constants import SHARED_DIR
from swarm.shared.decision_logger import decision_logger
load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - Judge - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

SCOUT_INPUT = os.path.join(SHARED_DIR, "scouted_topics.json")
APPROVED_OUTPUT = os.path.join(SHARED_DIR, "approved_topics.json")

class JudgeAgent:
    def __init__(self):
        self.agent = SwarmAgent("Judge")

    def run(self):
        if not os.path.exists(SCOUT_INPUT):
            logger.warning(f"No scout input found at {SCOUT_INPUT}")
            return
            
        with open(SCOUT_INPUT, "r") as f:
            try:
                keywords = json.load(f)
            except:
                logger.error("Scout file is not valid JSON")
                return
            
        approved_topics = []
        
        for kw in keywords:
            prompt = f"""
            You are the Editorial Judge for a top-tier macroeconomic and precious metals publication.
            Evaluate this keyword/topic for viability: "{kw}"
            
            Score it out of 10 for:
            - Monetization Potential (high CPAs, e.g. Gold IRAs)
            - Search Intent (buyer intent or high informational value limit)
            
            If the total score implies high value for a media engine, approve it. Otherwise reject it.
            
            Return ONLY a JSON object:
            {{
                "verdict": "APPROVED" or "REJECTED",
                "reason": "short explanation of the logic"
            }}
            """
            try:
                response = self.agent.think(prompt, system_message="Editorial Judge. JSON Only.")
                cleaned = response.replace("```json", "").replace("```", "").strip()
                start = cleaned.find("{")
                end = cleaned.rfind("}")
                if start != -1 and end != -1:
                    cleaned = cleaned[start:end+1]
                result = json.loads(cleaned)
                
                if result.get("verdict") == "APPROVED":
                    approved_topics.append({
                        "keyword": kw,
                        "gap_id": f"topic_{int(time.time()*1000)}" # ensure unique MS
                    })
                    logger.info(f"✅ APPROVED: {kw}")
                    decision_logger.log("Judge", f"Approval: {kw}", "APPROVED", result.get('reason'))
                else:
                    logger.info(f"❌ REJECTED: {kw} - {result.get('reason')}")
                    decision_logger.log("Judge", f"Rejection: {kw}", "REJECTED", result.get('reason'))
            except Exception as e:
                logger.error(f"Judge failed on evaluating '{kw}': {e}")
                
            time.sleep(1) # OpenRouter rate limiting respect
            
        if not os.path.exists(SHARED_DIR):
            os.makedirs(SHARED_DIR)
            
        # Append existing approved topics
        existing_topics = []
        if os.path.exists(APPROVED_OUTPUT):
            try:
                with open(APPROVED_OUTPUT, "r") as f:
                    existing_topics = json.load(f)
            except Exception:
                pass
                
        existing_kws = {t["keyword"] for t in existing_topics}
        final_topics = existing_topics
        for t in approved_topics:
            if t["keyword"] not in existing_kws:
                final_topics.append(t)
                
        with open(APPROVED_OUTPUT, "w") as f:
            json.dump(final_topics, f, indent=2)
            
        logger.info(f"Judge cycle complete. {len(approved_topics)} total approved keywords tracked.")

if __name__ == "__main__":
    JudgeAgent().run()
