
import os
import json
import logging
import re
from datetime import datetime
from dotenv import load_dotenv

# Ensure swarm package is accessible
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from swarm.shared.swarm_sdk import SwarmAgent
from swarm.shared.constants import (
    BRIEFS_DIR, RESEARCH_DIR, DRAFTS_DIR, SOUL_FILE,
    get_categories, FORBIDDEN_PHRASES,
)

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - Orion - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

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

    def _load_research(self, brief_id):
        """Loads research data if available."""
        research_file = os.path.join(RESEARCH_DIR, f"research_{brief_id}.json")
        logger.info(f"Checking for research file at: {research_file}")
        if os.path.exists(research_file):
            logger.info("Research file found!")
            with open(research_file, "r") as f:
                return json.load(f)
        logger.warning("Research file NOT found.")
        return None

    def get_template(self, content_type, brief, research_data=None):
        """Selects the correct prompt template based on content_type."""
        
        # SPECIAL CASE: AFFILIATE PRODUCT GUIDE
        if research_data and content_type == "PILLAR":
             products_str = json.dumps(research_data.get("products", []), indent=2)
             return f"""
TITLE: {brief['title']}
TYPE: ULTIMATE REVIEW GUIDE (AFFILIATE OPTIMIZED)

VOICE GUIDE:
{self.soul}

KEYWORDS: {', '.join(brief.get('lsi_keywords', []))}

RESEARCHED PRODUCTS:
{products_str}

INSTRUCTIONS:
1. Write a comprehensive "Best X" guide.
2. **Readability**: Use simple, clear English (Flesch-Kincaid Grade 8). Avoid complex jargon.
3. **Structure**: 
   - Introduction (Hook + Problem).
   - "Deep Dive" Reviews for EACH product listed in the RESEARCHED PRODUCTS section.
   - For each product, include specific PROS, CONS, and BEST FOR use cases.
   - Use H3 headers for each product name.
   - Buying Guide (How we chose).
   - FAQ.
4. **Opinionated**: Be decisive. Tell the reader exactly who should use which app.
5. **Affiliate Ready**: Mention "Check current price" or "Visit site" call-to-actions naturally.
6. **Length**: 2,000+ words (Deep reviews are required).
7. STRICTLY NO meta-commentary.
8. Output CLEAN TEXT only.
"""

        # STANDARD TYPES (as before)
        elif content_type == "NEWS":
            return f"""
TITLE: {brief['title']}
TYPE: FLASH UPDATE (NEWS)

VOICE GUIDE:
{self.soul}

KEYWORDS: {', '.join(brief.get('lsi_keywords', []))}

STRUCTURE:
{json.dumps(brief.get('outline', []), indent=2)}

INSTRUCTIONS:
1. Write a breaking news report.
2. **## Key Takeaways**: Start with 3 bullet points summarizing the event.
3. Use the "Inverted Pyramid" structure.
4. Paragraphs must be concise (2-4 sentences).
5. Tone: Urgent, objective, factual.
6. Max Length: 500 words.
7. STRICTLY NO meta-commentary.
8. Output CLEAN TEXT only.
"""
            
        elif content_type == "EDITORIAL":
            return f"""
TITLE: {brief['title']}
TYPE: MARKET EDITORIAL (OPINION)

VOICE GUIDE:
{self.soul}

KEYWORDS: {', '.join(brief.get('lsi_keywords', []))}

STRUCTURE:
{json.dumps(brief.get('outline', []), indent=2)}

INSTRUCTIONS:
1. Write a contrarian editorial grounded in Austrian Economics.
2. **## Key Takeaways**: Start with 3 bullet points summarizing the argument.
3. Argument: Be skeptical of central banks.
4. Tone: Serious, analytical, persuasive.
5. REQUIRED: Each main section must have at least 3 full paragraphs.
6. **## Frequently Asked Questions**: End with 3 Q&As addressing counter-arguments.
7. Length: ~1,000 words.
8. STRICTLY NO meta-commentary.
9. Output CLEAN TEXT only.
"""
            
        elif content_type == "DATA":
            return f"""
TITLE: {brief['title']}
TYPE: DATA REPORT (ANALYTICAL)

VOICE GUIDE:
{self.soul}

KEYWORDS: {', '.join(brief.get('lsi_keywords', []))}

STRUCTURE:
{json.dumps(brief.get('outline', []), indent=2)}

DATA PLACEHOLDER: Use '{{{{INSERT_DATA_TABLE}}}}' where appropriate.

INSTRUCTIONS:
1. Write a data-driven analysis.
2. **## Key Findings**: Start with 3-5 bullet points summarizing the data.
3. Focus on metrics, costs, and comparisons.
4. REQUIRED: Each section must start with 3-4 full sentences of analysis BEFORE bullet points.
5. Tone: Clinical, precise, neutral.
6. Length: ~800 words.
7. STRICTLY NO meta-commentary.
8. Output CLEAN TEXT only.
"""
            
        else: # Default to PILLAR (Guide) - Fallback if no research found
            return f"""
TITLE: {brief['title']}
TYPE: PILLAR GUIDE (EDUCATIONAL/NARRATIVE)

VOICE GUIDE:
{self.soul}

KEYWORDS: {', '.join(brief.get('lsi_keywords', []))}

STRUCTURE:
{json.dumps(brief.get('outline', []), indent=2)}

INSTRUCTIONS:
1. Write a comprehensive, deep-dive guide.
2. **## Key Takeaways**: Start with 3-5 bullet points summarizing the guide.
3. STYLE: Narrative Essay (The Atlantic / New Yorker style). Flowing prose.
4. STRICT PROHIBITION: Do NOT use bullet points, numbered lists, or listicles in the body (except for Key Takeaways/FAQ).
5. REQUIRED: Each section MUST contain at least 4-6 full paragraphs. Dig deep.
6. **## Frequently Asked Questions**: End with 3-5 Q&As relevant to the topic.
7. Connect ideas with smooth transitions.
8. Tone: Authoritative, "High-Macro" analysis.
9. Length: 1,500+ words.
10. STRICTLY NO meta-commentary.
11. Output CLEAN TEXT only.
"""

    def write_draft(self, brief):
        content_type = brief.get('content_type', 'PILLAR') # Default to Pillar
        brief_id = brief.get('brief_id', '')
        
        # Load Research if available
        research_data = self._load_research(brief_id)
        
        logger.info(f"Orion is drafting: {brief['title']} (Type: {content_type}, Research: {'YES' if research_data else 'NO'})")
        
        prompt = self.get_template(content_type, brief, research_data)

        try:
            # CRITICAL FIX: System message enforces "clean output" behavior
            content = self.agent.think(prompt, system_message="You are a professional financial writer. Output only the final article content. Do not include any conversational text.")
            
            # POST-PROCESSING: Strip common AI slop patterns
            content = self._clean_output(content)
            
            return content
        except Exception as e:
            logger.error(f"Orion failed to write {brief['title']}: {e}")
            return None
    
    def _clean_output(self, content):
        """Remove AI slop patterns from generated content."""
        
        # Remove meta-commentary at the start
        slop_patterns = [
            r"^Okay,?\s*(here\s*(we\s*go|'s|is|are)|let's\s*go|here\s*goes).*?\n+",
            r"^(Alright|Sure|Right),?\s*.*?\n+",
            r"^This is Orion.*?\n+",
            r"^Here is the article.*?\n+",
        ]
        
        for pattern in slop_patterns:
            content = re.sub(pattern, '', content, flags=re.IGNORECASE | re.MULTILINE)
        
        # Remove forbidden phrases from constants
        for phrase in FORBIDDEN_PHRASES:
            content = re.sub(re.escape(phrase), '', content, flags=re.IGNORECASE)
        
        # Remove markdown code fences wrapping the entire output
        content = re.sub(r'^```markdown\s*\n?', '', content, flags=re.MULTILINE)
        content = re.sub(r'^```\s*\n?', '', content, flags=re.MULTILINE)
        content = re.sub(r'\n?```\s*$', '', content, flags=re.MULTILINE)
        
        # Clean up excessive newlines
        content = re.sub(r'\n{3,}', '\n\n', content)
        
        return content.strip()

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
            
            brief_id = brief.get('brief_id', brief_file.replace('.json', ''))
            draft_path = os.path.join(DRAFTS_DIR, f"draft_{brief_id}.md")
            
            # Remove existing draft to force regeneration with new model/style
            if os.path.exists(draft_path):
                os.remove(draft_path)
                logger.info(f"Removed old draft {brief_id} for regeneration.")

            draft_content = self.write_draft(brief)
            
            if draft_content:
                date_str = datetime.now().strftime("%Y-%m-%d")
                # Get canonical categories from constants
                content_type = brief.get('content_type', 'PILLAR')
                cats = get_categories(content_type)
                cats_str = ", ".join(cats)
                
                # Generate description from first 2 sentences of content
                desc = draft_content.split('.')[0:2]
                description = '. '.join(desc).strip()
                if description and not description.endswith('.'):
                    description += '.'
                description = description[:200]
                
                # Add affiliate disclosure for PILLAR content (which includes product reviews)
                affiliate_tag = "\naffiliate_disclosure: true" if content_type == 'PILLAR' else ""
                
                front_matter = f"---\nlayout: post\ntitle: \"{brief['title']}\"\ndescription: \"{description}\"\ndate: {date_str}\ncategories: [{cats_str}]{affiliate_tag}\n---\n\n"
                
                with open(draft_path, "w") as f:
                    f.write(front_matter + draft_content)
                logger.info(f"Draft saved to {draft_path}")

if __name__ == "__main__":
    orion = OrionAgent()
    orion.run()
