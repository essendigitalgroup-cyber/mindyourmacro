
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

SHARED_DIR = os.path.join(os.path.dirname(__file__), "../../data/shared")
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

    def research_product_category(self, keyword):
        """
        Deep dives into a category (e.g., 'Best Gold Apps') to find specific products.
        Returns a structured list of top products with pros/cons/fees.
        """
        if not self.tavily:
            return None

        query = f"top rated {keyword} reviews comparison 2024 2025"
        logger.info(f"Searching for products: {query}")
        
        try:
            # 1. Broad Search
            results = self.tavily.search(query=query, search_depth="advanced", max_results=7)
            context = "\n".join([f"Source: {r['url']}\nContent: {r['content']}" for r in results.get('results', [])])
            
            # 2. Extract Structured Data using LLM
            prompt = f"""
            You are an expert Product Researcher for an affiliate site.
            
            TASK: Extract the Top 5-7 products mentioned in the search results below.
            For each product, identify:
            - Name
            - Key Feature (The "Best For")
            - Pros (2-3 bullet points)
            - Cons (1-2 bullet points)
            - Pricing/Fees (if available)
            
            SEARCH CONTEXT:
            {context}
            
            RETURN JSON ONLY:
            {{
                "category": "{keyword}",
                "products": [
                    {{
                        "name": "Product Name",
                        "best_for": "Beginners/Experts/Low Fees",
                        "pros": ["Pro 1", "Pro 2"],
                        "cons": ["Con 1"],
                        "fees": "0.5% per trade..."
                    }}
                ]
            }}
            """
            
            response = self.agent.think(prompt, system_message="You are a Data Extractor. Output valid JSON only.")
            cleaned = response.replace("```json", "").replace("```", "").strip()
            return json.loads(cleaned)
            
        except Exception as e:
            logger.error(f"Research failed for {keyword}: {e}")
            return None

    def run(self):
        # Scan briefs for PILLAR/GUIDE types that need research
        if not os.path.exists(BRIEFS_DIR):
            return

        brief_files = [f for f in os.listdir(BRIEFS_DIR) if f.endswith(".json")]
        
        for brief_file in brief_files:
            with open(os.path.join(BRIEFS_DIR, brief_file), "r") as f:
                brief = json.load(f)
            
            # Only research PILLAR content regarding "Best" or "Review"
            if brief.get('content_type') == 'PILLAR' and ('best' in brief['title'].lower() or 'review' in brief['title'].lower()):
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
