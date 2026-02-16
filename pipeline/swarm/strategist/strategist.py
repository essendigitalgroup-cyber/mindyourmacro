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
        
    def get_pillar_content(self, slug):
        """Finds and reads the pillar article content by slug."""
        for filename in os.listdir(POSTS_DIR):
            if slug in filename:
                path = os.path.join(POSTS_DIR, filename)
                with open(path, "r") as f:
                    return f.read()
        return None

    def generate_derivative_brief(self, deriv_data):
        """
        Generates a brief for a derivative (spoke) article using a pillar as the Source of Truth.
        """
        keyword = deriv_data['keyword']
        tax_id = deriv_data['taxonomy_id']
        pillar_slug = deriv_data['pillar_slug']
        
        pillar_content = self.get_pillar_content(pillar_slug)
        if not pillar_content:
            logger.error(f"Pillar not found for slug: {pillar_slug}")
            return None

        prompt = f"""
        You are The Strategist. You are splintering a Pillar Article into a high-impact "Spoke" article.
        
        Target Keyword: "{keyword}"
        Taxonomy Type: {tax_id} (Refer to CONTENT_TAXONOMY.md format)
        Source of Truth (Pillar):
        ---
        {pillar_content[:10000]}
        ---
        
        Your Goal: Create a surgical content brief for this specific derivative piece.
        
        Requirements:
        1. **Factual Alignment**: You MUST NOT contradict any data in the Pillar content.
        2. **Surgical Focus**: Focus ONLY on the specific sub-niche of "{keyword}". 
        3. **Section Limit**: Use exactly 4-5 total sections (H2/H3).
        4. **Negative Constraint**: Do NOT include generic background (e.g., "What is a Gold IRA?", "Eligible Accounts", "How to open an account") if it was already in the pillar. Assume the reader has already read the pillar.
        5. **Link-Back**: MUST include a link back to the Pillar slug: {pillar_slug}.
        
        Structure Guidelines: 
           - Type #12 (What-Is): Definition-first, snippet-optimized, deep comparisons.
           - Type #8 (How-To): Numbered steps, tactical, nuanced tips.
           - Type #31 (FAQ): Q&A format, tackling obscure edge cases.
           - Type #17 (Myth): Conflict/Resolution, high authority.
        
        Return ONLY a JSON object:
        {{
            "keyword": "{keyword}",
            "brief_id": "brief_{tax_id.replace('#', '')}_{{timestamp}}",
            "title": "...",
            "content_type": "EDITORIAL",
            "intent": "Informational",
            "tldr_summary": "...",
            "internal_links": ["{pillar_slug}"],
            "source_pillar_content": "The full text of the pillar article for writing context...",
            "lsi_keywords": ["...", "..."],
            "outline": [
                {{ "tag": "h2", "text": "...", "notes": "..." }},
                ...
            ],
            "data_requirement": "...",
            "voice_notes": "..."
        }}
        """
        
        try:
            response = self.agent.think(prompt, system_message="You are the SEO Architect Splintering Pillars.")
            cleaned = response.replace("```json", "").replace("```", "").strip()
            brief = json.loads(cleaned)
            # Inject full content into the brief object for the writer
            brief['source_pillar_content'] = pillar_content
            return brief
        except Exception as e:
            logger.error(f"Derivative brief generation failed for {keyword}: {e}")
            return None


    def plan_derivatives(self, pillar_content, pillar_slug):
        """
        Analyzes the Pillar Article and identifies 4 high-impact 'Spoke' topics.
        """
        prompt = f"""
        You are The Strategist. You have just published a massive 'Pillar Article'.
        Now you need to plan 4 surgical 'Spoke Articles' to support it.

        Pillar Content Snippet:
        ---
        {pillar_content[:15000]}
        ---

        Your Goal: Identify exactly 4 derivative topics that drill deeper into specific sections of this pillar.
        
        Rules:
        1. **Gap Filling**: Pick topics that were mentioned but not fully explored in the Pilllar.
        2. **Taxonomy Alignment**: Use the following types:
           - #12 (Definition/What-Is)
           - #8 (How-To/Tutorial)
           - #19 (Compliance/Rules)
           - #17 (Myth-Busting)
        3. **No Cannibalization**: Do NOT suggest a topic that is just a synonym for the Pillar Title.
        
        Return JSON List:
        [
            {{ "keyword": "...", "taxonomy_id": "#12", "pillar_slug": "{pillar_slug}" }},
            ...
        ]
        """
        try:
            response = self.agent.think(prompt, system_message="Strategist. JSON Only.")
            cleaned = response.replace("```json", "").replace("```", "").strip()
            return json.loads(cleaned)
        except Exception as e:
            logger.error(f"Derivative planning failed: {e}")
            return []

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
