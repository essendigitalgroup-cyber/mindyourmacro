import os
import json
import logging
import time
from dotenv import load_dotenv

import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from swarm.shared.swarm_sdk import SwarmAgent
from swarm.shared.constants import SHARED_DIR, DRAFTS_DIR, POSTS_DIR, BRIEFS_DIR, RESEARCH_DIR, SEED_TOPICS_FILE, SOUL_FILE, TAXONOMY_FILE
from swarm.shared.decision_logger import decision_logger

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - Strategist - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

INPUT_FILE = os.path.join(SHARED_DIR, "approved_topics.json")
OUTPUT_DIR = os.path.join(SHARED_DIR, "briefs")

if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

class StrategistAgent:
    def __init__(self):
        self.agent = SwarmAgent("Strategist")
        self.taxonomy_content = ""
        try:
            if os.path.exists(TAXONOMY_FILE):
                with open(TAXONOMY_FILE, "r") as f:
                    self.taxonomy_content = f.read()
        except Exception as e:
            logger.warning(f"Failed to load taxonomy: {e}")

    def get_pillar_content(self, slug):
        """Finds and reads the pillar article content by slug."""
        if not os.path.exists(POSTS_DIR): return None
        for filename in os.listdir(POSTS_DIR):
            if slug in filename:
                path = os.path.join(POSTS_DIR, filename)
                with open(path, "r") as f:
                    return f.read()
        return None

    def generate_brief(self, topic_data):
        """
        Generates a standalone or pillar brief using the FULL taxonomy document.
        """
        keyword = topic_data.get('keyword', 'Unknown')
        
        prompt = f"""
        You are The Strategist (Content Architect).
        Your Job: Generate a surgical content brief for the topic: "{keyword}".
        
        Using the full 47-format taxonomy document provided below, select the most appropriate FORMAT out of all 47 for this keyword.
        Do NOT default to "Definition" or "How-To". Use complex formats (e.g., #33 Dealer Database, #23 Data Report, #6 Fee Audit) if it maps better to the search query intent.
        
        FULL STRATEGIC TAXONOMY:
        ---
        {self.taxonomy_content} 
        ---
        
        Review the taxonomy rules for the chosen format to structure the outline correctly.
        
        Return ONLY a JSON object:
        {{
            "keyword": "{keyword}",
            "title": "SEO Optimized High-CTR Title",
            "content_type": "The specific format ID e.g., #6 or #33",
            "intent": "Informational or Commercial",
            "tldr_summary": "1 sentence executive summary",
            "internal_links": [],
            "lsi_keywords": ["keyword1", "keyword2"],
            "outline": [
                {{ "tag": "h2", "text": "Main Section", "notes": "Specific notes on what this section must cover" }},
                {{ "tag": "h3", "text": "Sub-section", "notes": "..." }}
            ],
            "data_requirement": "Any specific data tables/schemas needed based on the taxonomy format rules?",
            "voice_notes": "Authoritative"
        }}
        """
        
        try:
            # Low temperature since we want strict JSON and taxonomy alignment
            response = self.agent.think(prompt, system_message="SEO Architect. Output ONLY valid JSON.", temperature=0.3)
            cleaned = response.replace("```json", "").replace("```", "").strip()
            start = cleaned.find("{")
            end = cleaned.rfind("}")
            if start != -1 and end != -1:
                cleaned = cleaned[start:end+1]
            return json.loads(cleaned)
        except Exception as e:
            logger.error(f"Brief generation failed for {keyword}: {e}")
            return None

    def generate_derivative_brief(self, deriv_data):
        """
        Generates a brief for a derivative (spoke) article using a pillar as the Source of Truth.
        """
        keyword = deriv_data['keyword']
        tax_id = deriv_data.get('taxonomy_id', 'Unknown')
        pillar_slug = deriv_data['pillar_slug']
        
        pillar_content = self.get_pillar_content(pillar_slug)
        if not pillar_content:
            logger.error(f"Pillar not found for slug: {pillar_slug}")
            return None

        prompt = f"""
        You are The Strategist. You are splintering a Pillar Article into a high-impact "Spoke" article.
        
        Target Keyword: "{keyword}"
        Taxonomy Type: {tax_id} (Refer to FULL TAXONOMY below)
        
        Source of Truth (Pillar Snippet):
        ---
        {pillar_content[:15000]}
        ---
        
        FULL TAXONOMY FORMATS:
        ---
        {self.taxonomy_content}
        ---
        
        Requirements:
        1. **Factual Alignment**: You MUST NOT contradict any data in the Pillar content.
        2. **Surgical Focus**: Focus ONLY on the specific sub-niche of "{keyword}". 
        3. **Negative Constraint**: Do NOT include generic background if it was already in the pillar.
        4. **Link-Back**: MUST include a link back to the Pillar slug: {pillar_slug}.
        
        Return ONLY a JSON object formatted identically to standard brief structures (title, outline, etc).
        """
        
        try:
            response = self.agent.think(prompt, system_message="SEO Architect. JSON Only.")
            cleaned = response.replace("```json", "").replace("```", "").strip()
            start = cleaned.find("{")
            end = cleaned.rfind("}")
            if start != -1 and end != -1:
                cleaned = cleaned[start:end+1]
            brief = json.loads(cleaned)
            brief['source_pillar_content'] = pillar_content
            brief['brief_id'] = f"brief_{tax_id.replace('#', '')}_{int(time.time())}"
            return brief
        except Exception as e:
            logger.error(f"Derivative brief generation failed for {keyword}: {e}")
            return None

    def plan_derivatives(self, pillar_content, pillar_slug):
        """
        Analyzes the Pillar Article and identifies 4 high-impact 'Spoke' topics from the FULL taxonomy.
        """
        prompt = f"""
        You are The Strategist. You have just published a massive 'Pillar Article'.
        Now you need to plan 4 surgical 'Spoke Articles' to support it.

        FULL TAXONOMY (47 Formats):
        ---
        {self.taxonomy_content}
        ---

        Your Goal: Identify exactly 4 derivative topics that drill deeper into specific sections of the pillar.
        
        Rules:
        1. **Taxonomy Alignment**: Use the FULL TAXONOMY provided to select diverse, appropriate formats. Do NOT just stick to What-Is or How-To. Pick advanced types (Data roundups, FAQ Hubs, Tax Explainer, etc.).
        2. **No Cannibalization**: Do NOT suggest a topic that is just a synonym for the Pillar Title.
        
        Return JSON List:
        [
            {{ "keyword": "...", "taxonomy_id": "#12", "pillar_slug": "{pillar_slug}" }},
            ...
        ]
        """
        try:
            response = self.agent.think(prompt, system_message="Strategist. JSON Only.")
            cleaned = response.replace("```json", "").replace("```", "").strip()
            start = cleaned.find("[")
            end = cleaned.rfind("]")
            if start != -1 and end != -1:
                cleaned = cleaned[start:end+1]
            return json.loads(cleaned)
        except Exception as e:
            logger.error(f"Derivative planning failed: {e}")
            return []

    def run(self):
        if not os.path.exists(INPUT_FILE):
            logger.warning(f"No approved topics found at {INPUT_FILE}.")
            return

        try:
            with open(INPUT_FILE, "r") as f:
                topics = json.load(f)
        except Exception as e:
            logger.error(f"Could not read approved topics: {e}")
            return
            
        generated_count = 0
        
        for topic in topics:
            gap_id = topic.get('gap_id', f"topic_{int(time.time())}")
            brief_path = os.path.join(OUTPUT_DIR, f"brief_{gap_id}.json")
            
            if os.path.exists(brief_path):
                logger.info(f"Brief already exists for {topic.get('keyword', gap_id)}. Skipping.")
                continue
                
            logger.info(f"Designing brief for keyword: {topic.get('keyword', 'Unknown')} using full taxonomy...")
            brief = self.generate_brief(topic)
            
            if brief:
                brief['brief_id'] = gap_id
                with open(brief_path, "w") as f:
                    json.dump(brief, f, indent=2)
                generated_count += 1
                logger.info(f"✅ Brief saved successfully to {brief_path}")
                decision_logger.log(
                    "Strategist", 
                    f"Brief Architecture: {topic.get('keyword', 'Unknown')}", 
                    f"Selected taxonomy type: {brief.get('content_type', 'Unknown')}",
                    f"Outline nodes: {len(brief.get('outline', []))}. Intent: {brief.get('intent', '')}"
                )
                
        logger.info(f"Strategist run complete. Created {generated_count} new briefs.")

if __name__ == "__main__":
    strategist = StrategistAgent()
    strategist.run()
