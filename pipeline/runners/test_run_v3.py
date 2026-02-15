
import os
import json
import logging
import sys
# Add pipeline directory to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))

from swarm.strategist.strategist import StrategistAgent
from swarm.consultant.consultant import ConsultantAgent
from swarm.statistician.statistician import StatisticianAgent
from swarm.link_injector.link_injector import LinkInjector
from swarm.shared.constants import SHARED_DIR, BRIEFS_DIR, DRAFTS_DIR

logging.basicConfig(level=logging.INFO, format='%(asctime)s - V3_TEST - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

TOPICS_FILE = os.path.join(SHARED_DIR, "approved_topics.json")

def setup_test_data():
    """Seeds a single high-value topic for the test."""
    topic = [{
        "keyword": "Gold IRA Rollover Guide 2026",
        "gap_id": "gold_ira_roll_2026",
        "competitor_ranking": "High competition, low quality content. Users ask 'Tax rules' and 'Fees'.",
        "search_volume": 12000
    }]
    with open(TOPICS_FILE, "w") as f:
        json.dump(topic, f, indent=2)
    logger.info("Test topic seeded: Gold IRA Rollover Guide 2026")

def main():
    logger.info("Starting V3 Infrastructure Test Run...")
    
    # 0. Setup
    setup_test_data()
    
    # 1. Strategist (V3 Brief)
    logger.info("--- Step 1: Strategist (Brief Gen) ---")
    strategist = StrategistAgent()
    strategist.run()
    
    # Verify Brief
    brief_path = os.path.join(BRIEFS_DIR, "brief_gold_ira_roll_2026.json")
    if os.path.exists(brief_path):
        with open(brief_path, 'r') as f:
            brief = json.load(f)
        logger.info(f"Brief Generated. Intent: {brief.get('intent')}, Voice: {brief.get('voice_notes')}")
        logger.info(f"Outline: {json.dumps(brief.get('outline', []), indent=2)}")
    else:
        logger.error("❌ FAILURE: Strategist failed to generate brief.")
        return

    logger.info("Strategist Verification Complete.")
    return

if __name__ == "__main__":
    main()
