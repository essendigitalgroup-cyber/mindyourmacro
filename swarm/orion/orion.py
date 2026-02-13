import os
import json
import logging
from dotenv import load_dotenv

# Ensure swarm package is accessible
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from swarm.shared.swarm_sdk import SwarmAgent

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - Orion - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

SHARED_DIR = os.path.join(os.path.dirname(__file__), "../../data/shared")
BRIEFS_DIR = os.path.join(SHARED_DIR, "briefs")
DRAFTS_DIR = os.path.join(SHARED_DIR, "drafts")
SOUL_FILE = os.path.join(os.path.dirname(__file__), "../../data/.openclaw/SOUL.md")

if not os.path.exists(DRAFTS_DIR):
    os.makedirs(DRAFTS_DIR)

class OrionAgent:
    def __init__(self):
        self.agent = SwarmAgent("Orion")
        self.soul = self._load_soul()

    def _load_soul(self):
        if os.path.exists(SOUL_FILE):
            with open(SOUL_FILE, "r") as f:
                return f.read()
        return "Write with authority and no fluff."

    def write_draft(self, brief):
        """
        The 3-Pass Drafting Process:
        Pass 1: Skeleton (already mostly provided by strategist, but Orion refines)
        Pass 2: 'No Fluff' Content 
        Pass 3: 'Open Loop' Injection
        """
        keyword = brief['keyword']
        title = brief['title']
        outline = brief['outline']
        lsi = ", ".join(brief['lsi_keywords'])
        
        logger.info(f"Orion is drafting: {title}")

        # Pass 1 & 2 combined: Content Generation
        prompt = f"""
        You are Orion, the Lead Writer for Mind Your Macro. 
        You are writing a 'High-Macro' pillar asset.
        
        ARTICLE SPECS:
        - Title: {title}
        - LSI Keywords to Involve: {lsi}
        - Data Placeholder: Use '{{{{INSERT_DATA_TABLE}}}}' where it makes the most sense.
        
        VOICE GUIDE (SOUL.md):
        {self.soul}
        
        STRUCTURE:
        {json.dumps(outline, indent=2)}
        
        INSTRUCTIONS:
        1. Write the full article in Markdown.
        2. Follow the SOUL.md constraints strictly (No 'In conclusion', no adverbs).
        3. Ensure every section provides deep value.
        4. In Pass 3 (internal logic): Inject 'Open Loops'—ask the reader questions or tease the next section to maintain momentum.
        
        Write the raw Markdown now:
        """

        try:
            content = self.agent.think(prompt, system_message="You are Orion. The No-Fluff Lead Writer.")
            return content
        except Exception as e:
            logger.error(f"Orion failed to write {title}: {e}")
            return None

    def run(self):
        if not os.path.exists(BRIEFS_DIR):
            logger.warning("No briefs found for Orion.")
            return

        brief_files = [f for f in os.listdir(BRIEFS_DIR) if f.endswith(".json")]
        
        if not brief_files:
            logger.warning("Brief directory empty.")
            return

        for brief_file in brief_files:
            with open(os.path.join(BRIEFS_DIR, brief_file), "r") as f:
                brief = json.load(f)
            
            # Use brief_id for filename if it exists
            brief_id = brief.get('brief_id', brief_file.replace('.json', ''))
            draft_path = os.path.join(DRAFTS_DIR, f"draft_{brief_id}.md")
            
            if os.path.exists(draft_path):
                logger.info(f"Draft already exists for {brief_id}. Skipping.")
                continue

            draft_content = self.write_draft(brief)
            
            if draft_content:
                # Add Front Matter for Jekyll
                date_str = datetime.now().strftime("%Y-%m-%d")
                front_matter = f"---\nlayout: post\ntitle: \"{brief['title']}\"\ndate: {date_str}\ncategories: [Macro, Analysis]\n---\n\n"
                
                with open(draft_path, "w") as f:
                    f.write(front_matter + draft_content)
                logger.info(f"Draft saved to {draft_path}")

from datetime import datetime

if __name__ == "__main__":
    orion = OrionAgent()
    orion.run()
