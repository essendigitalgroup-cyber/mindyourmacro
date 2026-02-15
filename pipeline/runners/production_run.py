import os
import sys
import json
import logging
import time

# Add pipeline root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

from pipeline.swarm.strategist.strategist import StrategistAgent
from pipeline.swarm.consultant.consultant import ConsultantAgent
from pipeline.swarm.statistician.statistician import StatisticianAgent
from pipeline.swarm.link_injector.link_injector import LinkInjector
from pipeline.swarm.publisher.publisher import PublisherAgent



# Setup Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '../data/shared'))
BRIEFS_DIR = os.path.join(DATA_DIR, 'briefs')
DRAFTS_DIR = os.path.join(DATA_DIR, 'drafts')
TOPICS_FILE = os.path.join(DATA_DIR, 'approved_topics.json')

def main():
    logger.info("🚀 STARTING V3 PRODUCTION RUN (55 Articles Target)")
    
    # 1. Load Topics
    if not os.path.exists(TOPICS_FILE):
        logger.error(f"❌ Topics file not found: {TOPICS_FILE}")
        return

    with open(TOPICS_FILE, 'r') as f:
        topics = json.load(f)
        
    logger.info(f"Loaded {len(topics)} topics from approved_topics.json")
    
    # Initialize Agents
    strategist = StrategistAgent()
    consultant = ConsultantAgent()
    statistician = StatisticianAgent()
    injector = LinkInjector()
    publisher = PublisherAgent()


    for i, topic in enumerate(topics):
        keyword = topic['keyword']
        gap_id = topic['gap_id']
        logger.info(f"\n--- Processing Topic {i+1}/{len(topics)}: {keyword} (ID: {gap_id}) ---")
        
        # Step 1: Brief Generation
        brief_filename = f"brief_{gap_id}.json"
        brief_path = os.path.join(BRIEFS_DIR, brief_filename)
        
        if os.path.exists(brief_path):
            logger.info(f"✅ Brief exists: {brief_filename} (Skipping Generation)")
        else:
            logger.info(f"Generating Brief for: {keyword}")
            # Strategist run needs to target this specific keyword. 
            # Currently Strategist pulls from 'gap_analysis.json'. 
            # We need to bypass or ensure gap analysis matches.
            # Ideally Strategist has a method 'generate_brief(topic_data)'.
            # For now, we rely on Strategist pulling from approved_topics if we set it up right.
            # But Strategist.run() iterates ALL. We should probably modify Strategist to accept a single target?
            # Or just let it run once and hope it picks the right one? 
            # Actually, standard Strategist iterates approved_topics.json that doesn't have a 'status'.
            # It checks if brief exists. So calling strategist.run() is safe, it will skip existing.
            strategist.run()

        # Step 2: Draft Generation
        real_brief_id = gap_id
        if os.path.exists(brief_path):
             with open(brief_path, 'r') as f:
                 brief_data = json.load(f)
             real_brief_id = brief_data.get('brief_id', gap_id)

        draft_filename = f"draft_{real_brief_id}.md"
        draft_path = os.path.join(DRAFTS_DIR, draft_filename)
        
        if os.path.exists(draft_path):
            logger.info(f"✅ Draft exists: {draft_filename} (Skipping Generation)")
        else:
            logger.info(f"Writing Draft for: {brief_path}")
            if os.path.exists(brief_path):
                consultant.write_from_brief(brief_path)
            else:
                logger.error(f"❌ Brief missing for {gap_id}, cannot write draft.")
                continue



        # Step 3: Statistician
        # Statistician scans ALL drafts. We can run it once per loop or once at end.
        # Running per loop is safer for incremental progress.
        logger.info("Running Statistician...")
        statistician.run()

        # Step 4: Link Injector
        logger.info("Running Link Injector...")
        injector.run()

        # Step 5: Publisher (Move to _posts)
        logger.info("Running Publisher...")
        if publisher.publish_draft(draft_filename):
            logger.info(f"✅ Published {draft_filename}")
        else:
            logger.error(f"❌ Failed to publish {draft_filename}")

        # Step 6: Repurposer (Derivative Content)
        # Import here to avoid circular dependencies if any
        from pipeline.swarm.repurposer.repurposer import RepurposerAgent
        repurposer = RepurposerAgent()
        
        logger.info("Running Repurposer...")
        try:
            with open(draft_path, 'r') as f:
                final_content = f.read()
            slug = draft_filename.replace(".md", "")
            repurposer.repurpose_content(final_content, slug)
        except Exception as e:
            logger.error(f"Repurposing failed for {draft_filename}: {e}")

    logger.info("🎉 PRODUCTION RUN COMPLETE")

if __name__ == "__main__":
    main()
