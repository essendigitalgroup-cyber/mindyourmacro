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
        1. **Title**: Click-worthy, authoritative, non-clickbait.
        2. **User Intent**: Informational, Transactional, or Commercial.
        3. **Semantic Clusters**: List 5-7 LSI keywords.
        4. **Structure (Query-Driven)**:
           - **H1**: Main Target Keyword
           - **Introduction**: The Hook + TL;DR Summary (Must include 2 specific data points, e.g. limits/dates).
           - **H2s**: MUST match "People Also Ask" (PAA) queries.
           - **CRITICAL ANTI-REDUNDANCY**: 
             - **MERGE** "Tax Rules", "IRS Regulations", "Penalties", and "Rollover Rules" into a SINGLE comprehensive section titled **"Regulatory Framework & Tax Rules"**.
             - **NEGATIVE CONSTRAINT**: You are FORBIDDEN from creating separate sections for "Tax Rules" and "IRS Regulations". If you do, you fail.
           - **MANDATORY SECTION**:
             - Create a dedicated H2 section titled **"Fee Comparison & Costs"** (approx Section 3).
             - Inside this section, include the `comparison_table` component.
           - **H3s**: Specific sub-questions.
           - **Components**: 
             - `comparison_table`: Must be inside the Fee Section. NOTES MUST LIST 5 SPECIFIC COMPETITORS.
             - `cta_box`: Place near the conclusion.
           
        5. **Conversion Architecture**:
           - Identify a primary affiliate partner (e.g. Augusta Precious Metals) if relevant.
           - Identify 2-3 internal link topics (e.g. "Gold IRA Guide", "Inflation Hedging").
        
        6. **Content Type**: Classify as one of: {', '.join(CONTENT_TYPES)}.
        
        Return ONLY a JSON object:
        {{
            "keyword": "{keyword}",
            "brief_id": "brief_{{timestamp}}",
            "title": "...",
            "content_type": "PILLAR",
            "intent": "...",
            "tldr_summary": "High-level summary of the investment thesis...",
            "primary_affiliate": "Augusta Precious Metals",
            "internal_links": ["Gold IRA Guide", "Inflation Hedge"],
            "lsi_keywords": ["...", "..."],
            "outline": [
                {{ "tag": "h2", "text": "Is Silver Good for 2026?", "notes": "Focus on PAA query" }},
                {{ "tag": "component", "type": "cta_box", "text": "Download Free Gold IRA Guide", "notes": "Place after section 2" }},
                {{ "tag": "component", "type": "comparison_table", "text": "Compare Silver Dealers", "notes": "Comparison need" }}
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
