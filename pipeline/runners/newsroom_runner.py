import os
import sys
import json
import logging

# Add pipeline root and project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../'))) # Project Root (for pipeline.swarm...)
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))    # Pipeline Dir (for swarm.shared...)

from pipeline.swarm.newsroom.editorial_board import EditorialBoardAgent
from swarm.shared.constants import SHARED_DIR

logging.basicConfig(level=logging.INFO, format='%(asctime)s - NewsroomRunner - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

APPROVED_TOPICS_FILE = os.path.join(SHARED_DIR, 'approved_topics.json')
GAPS_FILE = os.path.join(SHARED_DIR, 'gap_analysis.json')

def run_newsroom():
    logger.info("🎬 Starting Daily Newsroom Cycle...")
    
    # 1. Run Editorial Board (Fetch News)
    editor = EditorialBoardAgent()
    editor.run_daily_meeting()
    
    # 2. Balance the Slate (80/20 Rule)
    balance_content_slate()

def balance_content_slate():
    """Ensures we have enough Pillars to balance the News."""
    logger.info("⚖️ Balancing Content Slate...")
    logger.info(f"Checking Approved Topics File: {APPROVED_TOPICS_FILE}")
    
    if not os.path.exists(APPROVED_TOPICS_FILE):
        logger.error(f"❌ File not found: {APPROVED_TOPICS_FILE}")
        return

    with open(APPROVED_TOPICS_FILE, 'r') as f:
        topics = json.load(f)
        
    news_count = sum(1 for t in topics if "news_" in t['gap_id'])
    pillar_count = len(topics) - news_count
    
    logger.info(f"Current Queue: {news_count} News / {pillar_count} Pillars")
    
    # Target Ratio: 4 Pillars for every 1 News (80/20)
    # If we have 2 News, we need 8 Pillars total.
    target_pillars = news_count * 4
    pillars_needed = target_pillars - pillar_count
    
    if pillars_needed > 0:
        logger.info(f"🔻 Deficit! Need {pillars_needed} more Pillars to maintain 80/20 balance.")
        inject_pillars(pillars_needed)
    else:
        logger.info("✅ Slate is balanced.")

def inject_pillars(count):
    """Injects high-priority Pillars from Gap Analysis."""
    if not os.path.exists(GAPS_FILE):
        logger.warning("Gap Analysis file not found. Cannot inject pillars.")
        return

    with open(GAPS_FILE, 'r') as f:
        gaps = json.load(f)
        
    # Get high priority gaps not already in queue
    candidates = [g for g in gaps if g.get('priority') == 'High']
    if not candidates:
        candidates = gaps # Fallback to any gap
        
    # Load current IDs to avoid dupes
    with open(APPROVED_TOPICS_FILE, 'r') as f:
        current_topics = json.load(f)
    current_ids = [t['gap_id'] for t in current_topics]
    
    added_count = 0
    for gap in candidates:
        if added_count >= count:
            break
            
        if gap['gap_id'] not in current_ids:
            # Transform Gap to Topic format
            new_topic = {
                "keyword": gap['keyword'],
                "gap_id": gap['gap_id'],
                "competitor_ranking": gap.get('competitor_ranking', 'Strategic Gap'),
                "search_volume": gap.get('search_volume', 1000)
            }
            current_topics.append(new_topic)
            added_count += 1
            logger.info(f"➕ Injected Pillar: {gap['keyword']}")
            
    if added_count > 0:
        with open(APPROVED_TOPICS_FILE, 'w') as f:
            json.dump(current_topics, f, indent=2)
        logger.info(f"✅ Injected {added_count} Pillars. Queue balanced.")
    else:
        logger.warning("⚠️ Could not find enough fresh Pillars to inject.")

if __name__ == "__main__":
    run_newsroom()
