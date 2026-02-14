import os
import json
import logging
from dotenv import load_dotenv

# Ensure swarm package is accessible
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from swarm.shared.swarm_sdk import SwarmAgent
from swarm.shared.constants import CONTENT_TYPES, BRIEFS_DIR

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - Strategist - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

from swarm.shared.constants import SHARED_DIR, POSTS_DIR, DRAFTS_DIR, BRIEFS_DIR, RESEARCH_DIR, SEED_TOPICS_FILE, SOUL_FILE
INPUT_FILE = os.path.join(SHARED_DIR, "approved_topics.json")
OUTPUT_DIR = os.path.join(SHARED_DIR, "briefs")

if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

class StrategistAgent:
    def __init__(self):
        self.agent = SwarmAgent("Strategist")
        
    def generate_brief(self, topic_data):
        """
        Generates a High-Macro Content Brief.
        Scope:
        1. Semantic Clustering (LSI keywords)
        2. Header Structure (H1, H2, H3)
        3. User Intent Profile
        4. Internal Linking Targets
        """
        keyword = topic_data['keyword']
        gap_data = topic_data.get('competitor_ranking', 'No specific competitor data')
        
        prompt = f"""
        You are The Strategist. You are an elite SEO architect building the blueprint for a "High-Macro" article.
        
        Target Keyword: "{keyword}"
        Market Context: {gap_data}
        
        Your Goal: Create a content brief that will crush the competition by covering the topic with AUTHORITY and DEPTH.
        
        Requirements:
        1. **Title**: Click-worthy, authoritative, non-clickbait (e.g. "The Definitive Guide to...").
        2. **User Intent**: define if it's Informational, Transactional, or Commercial.
        3. **Semantic Clusters**: List 5-7 LSI keywords that MUST be included (e.g. "spot price", "spread", "liquidity").
        4. **Structure**:
           - H1
           - Introduction (The Hook)
           - H2 (The Core "What")
           - H2 (The "Why" - Macro Context)
           - H2 (The "How" - Actionable Steps)
           - H3s (Specific details)
           - FAQ Section (To capture "People Also Ask")
           
        5. **Data Requirement**: Identify ONE data table/chart concept (e.g. "Table comparison of fees vs premiums").
        6. **Content Type**: Classify as exactly ONE of: {', '.join(CONTENT_TYPES)}.
           - NEWS: Breaking events, rate changes, price drops.
           - PILLAR: Evergreen guides, "how to", "best of" content.
           - EDITORIAL: Opinion, contrarian takes, market commentary.
           - DATA: Statistics, charts, analytical reports.
        
        Return ONLY a JSON object:
        {{
            "keyword": "{keyword}",
            "brief_id": "brief_{{timestamp}}",
            "title": "...",
            "content_type": "PILLAR|EDITORIAL|DATA|NEWS",
            "intent": "...",
            "lsi_keywords": ["...", "..."],
            "outline": [
                {{ "tag": "h2", "text": "...", "notes": "..." }},
                {{ "tag": "h3", "text": "...", "notes": "..." }}
            ],
            "data_requirement": "Description of data table needed",
            "voice_notes": "Use authoritative, no-nonsense tone. No fluff."
        }}
        """
        
        try:
            response = self.agent.think(prompt, system_message="You are the SEO Architect.")
            cleaned = response.replace("```json", "").replace("```", "").strip()
            return json.loads(cleaned)
        except Exception as e:
            logger.error(f"Brief generation failed for {keyword}: {e}")
            return None

    def run(self):
        if not os.path.exists(INPUT_FILE):
            logger.warning("No approved topics found.")
            return

        with open(INPUT_FILE, "r") as f:
            topics = json.load(f)
            
        generated_count = 0
        
        for topic in topics:
            # Check if brief already exists (simple check)
            brief_path = os.path.join(OUTPUT_DIR, f"brief_{topic['gap_id']}.json")
            if os.path.exists(brief_path):
                logger.info(f"Brief already exists for {topic['keyword']}. Skipping.")
                continue
                
            logger.info(f"Designing brief for: {topic['keyword']}...")
            brief = self.generate_brief(topic)
            
            if brief:
                with open(brief_path, "w") as f:
                    json.dump(brief, f, indent=2)
                generated_count += 1
                logger.info(f"Brief saved to {brief_path}")
                
        logger.info(f"Strategist finished. Generated {generated_count} new briefs.")

if __name__ == "__main__":
    strategist = StrategistAgent()
    strategist.run()
