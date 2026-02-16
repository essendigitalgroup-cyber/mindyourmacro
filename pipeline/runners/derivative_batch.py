import os
import json
import logging
from datetime import datetime

# Ensure swarm package is accessible
import sys
# __file__ is /Users/suwaid/.../pipeline/runners/derivative_batch.py
# project_root should be /Users/suwaid/.../pipeline/
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '../'))
sys.path.append(project_root)

from swarm.strategist.strategist import StrategistAgent
from swarm.consultant.consultant import ConsultantAgent
from swarm.shared.constants import BRIEFS_DIR, DATA_DIR

logging.basicConfig(level=logging.INFO, format='%(asctime)s - DerivativeBatch - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

DERIVATIVE_TOPICS_FILE = os.path.join(DATA_DIR, "shared", "pilot_topics.json")

def run_derivative_batch():
    logger.info("🚀 Starting Derivative Content Batch Run...")
    
    if not os.path.exists(DERIVATIVE_TOPICS_FILE):
        logger.error(f"Topics file not found: {DERIVATIVE_TOPICS_FILE}")
        return

    with open(DERIVATIVE_TOPICS_FILE, "r") as f:
        topics = json.load(f)

    strategist = StrategistAgent()
    consultant = ConsultantAgent()
    
    generated_briefs = []
    
    # Step 1: Generate Briefs
    logger.info(f"--- Step 1: Generating {len(topics)} Briefs ---")
    for topic_data in topics:
        keyword = topic_data['keyword']
        tax_id = topic_data['taxonomy_id']
        
        # Check if brief already exists (ID format: brief_{tax_id}_{slug})
        safe_tax = tax_id.replace('#', '')
        brief_filename = f"brief_{safe_tax}_{keyword.lower().replace(' ', '_').replace(':', '')}.json"
        brief_path = os.path.join(BRIEFS_DIR, brief_filename)
        
        if os.path.exists(brief_path):
            logger.info(f"Brief already exists for {keyword}. Skipping generation.")
            generated_briefs.append(brief_path)
            continue
            
        logger.info(f"Designing derivative brief for: {keyword} (# {tax_id})...")
        brief = strategist.generate_derivative_brief(topic_data)
        
        if brief:
            with open(brief_path, "w") as f:
                json.dump(brief, f, indent=2)
            generated_briefs.append(brief_path)
            logger.info(f"✅ Brief saved: {brief_filename}")
        else:
            logger.error(f"❌ Failed to generate brief for: {keyword}")

    # Step 2: Produce Articles
    logger.info(f"--- Step 2: Processing {len(generated_briefs)} Briefs into Articles ---")
    for brief_path in generated_briefs:
        logger.info(f"Consultant processing brief: {os.path.basename(brief_path)}")
        consultant.write_from_brief(brief_path)

    logger.info("🎉 Derivative Batch Run Complete.")

if __name__ == "__main__":
    run_derivative_batch()
