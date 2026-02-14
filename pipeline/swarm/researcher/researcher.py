
import os
import json
import logging
import time
from dotenv import load_dotenv

# Ensure swarm package is accessible
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from swarm.shared.swarm_sdk import SwarmAgent
from tavily import TavilyClient

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - Researcher - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

from swarm.shared.constants import SHARED_DIR, POSTS_DIR, DRAFTS_DIR, BRIEFS_DIR, RESEARCH_DIR, SEED_TOPICS_FILE, SOUL_FILE
BRIEFS_DIR = os.path.join(SHARED_DIR, "briefs")
RESEARCH_DIR = os.path.join(SHARED_DIR, "research")

if not os.path.exists(RESEARCH_DIR):
    os.makedirs(RESEARCH_DIR)

class ResearcherAgent:
    def __init__(self):
        self.agent = SwarmAgent("Researcher")
        self.tavily_key = os.getenv("TAVILY_API_KEY")
        if self.tavily_key:
            self.tavily = TavilyClient(api_key=self.tavily_key)
        else:
            self.tavily = None
            logger.warning("No TAVILY_API_KEY found. Researcher will be limited.")

    def discovery_search(self, keyword):
        """Phase 1: Discovery. Finds Top Products and their URLs."""
        if not self.tavily:
            return None

        current_year = time.strftime("%Y")
        query = f"best {keyword} reviews and comparisons {current_year}"
        logger.info(f"Discovery phase for: {query}")
        
        try:
            results = self.tavily.search(query=query, search_depth="basic", max_results=5)
            # Find URLs for extraction
            urls = [r['url'] for r in results.get('results', [])]
            return results.get('results', [])
        except Exception as e:
            logger.error(f"Discovery search failed: {e}")
            return None

    def deep_extract_verification(self, urls):
        """Phase 2: Verification. Uses Tavily Extract to get clean data from sources."""
        if not self.tavily or not urls:
            return ""
        
        try:
            logger.info(f"Deep Extract phase for {len(urls)} sources...")
            # We sample the top 2-3 URLs to avoid massive token bloat
            extract_data = self.tavily.extract(urls=urls[:3])
            
            context = ""
            for item in extract_data.get('results', []):
                context += f"\nSOURCE: {item['url']}\nRAW DATA: {item['raw_content'][:3000]}\n" # Cap to avoid context window hit
            return context
        except Exception as e:
            logger.error(f"Deep extract failed: {e}")
            return ""

    def research_product_category(self, keyword):
        """Combines Discovery + Extraction for institutional precision."""
        # 1. Discovery
        search_results = self.discovery_search(keyword)
        if not search_results:
            return None
        
        # 2. Extract
        urls = [r['url'] for r in search_results]
        deep_context = self.deep_extract_verification(urls)
        
        # 3. Synthesize
        logger.info(f"Synthesizing high-fidelity data for {keyword}...")
        
        prompt = f"""
        You are an expert Product Researcher for an institutional-grade affiliate site.
        
        TASK: Extract the Top 5-7 products from the discovery context, and VERIFY their fees/data using the deep extraction context.
        
        DISCOVERY SEARCH CONTEXT:
        {str(search_results)}
        
        DEEP EXTRACTION CONTEXT (High Fidelity):
        {deep_context}
        
        RETURN JSON ONLY:
        {{
            "category": "{keyword}",
            "products": [
                {{
                    "name": "Product Name",
                    "url": "Product URL",
                    "best_for": "Reason",
                    "pros": ["Pro 1"],
                    "cons": ["Con 1"],
                    "pricing_data": {{
                        "fees": "Clean, verified data",
                        "spreads": "Clean data",
                        "minimums": "Clean data",
                        "storage": "Verified storage type"
                    }}
                }}
            ]
        }}
        """
        
        try:
            response = self.agent.think(prompt, system_message="Data Extractor. Output VALID JSON ONLY.")
            cleaned = response.replace("```json", "").replace("```", "").strip()
            return json.loads(cleaned)
        except Exception as e:
            logger.error(f"Synthesis failed: {e}")
            return None

    def run(self):
        # Scan briefs for PILLAR/GUIDE types that need research
        if not os.path.exists(BRIEFS_DIR):
            return

        brief_files = [f for f in os.listdir(BRIEFS_DIR) if f.endswith(".json")]
        
        for brief_file in brief_files:
            with open(os.path.join(BRIEFS_DIR, brief_file), "r") as f:
                brief = json.load(f)
            
            # WIDENED TRIGGER: Research ALL PILLAR content types
            if brief.get('content_type') == 'PILLAR':
                # Use the internal brief_id for consistent naming
                brief_id = brief.get('brief_id', brief_file.replace('.json', ''))
                research_path = os.path.join(RESEARCH_DIR, f"research_{brief_id}.json")
                
                if os.path.exists(research_path):
                    logger.info(f"Research already exists for {brief['title']}. Skipping.")
                    continue
                
                logger.info(f"Conducting deep research for: {brief['title']}")
                research_data = self.research_product_category(brief['keyword'])
                
                if research_data:
                    with open(research_path, "w") as f:
                        json.dump(research_data, f, indent=2)
                    logger.info(f"Saved research to {research_path}")

if __name__ == "__main__":
    researcher = ResearcherAgent()
    researcher.run()
