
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
from swarm.researcher.research_vault import ResearchVault
from swarm.researcher.vault_parser import VaultParser

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - Researcher - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

from swarm.shared.constants import SHARED_DIR, POSTS_DIR, DRAFTS_DIR, BRIEFS_DIR, RESEARCH_DIR, SEED_TOPICS_FILE, SOUL_FILE
# ... (rest of imports are fine) ...

class ResearcherAgent:
    def __init__(self):
        self.agent = SwarmAgent("Researcher")
        self.tavily_key = os.getenv("TAVILY_API_KEY")
        if self.tavily_key:
            self.tavily = TavilyClient(api_key=self.tavily_key)
        else:
            self.tavily = None
            logger.warning("No TAVILY_API_KEY found. Researcher will be limited.")
        self.vault = ResearchVault()
        self.parser = VaultParser() # Parse today's vault by default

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
                # Unlimited context for deep research
                context += f"\nSOURCE: {item['url']}\nRAW DATA: {item['raw_content']}\n" 
            return context
        except Exception as e:
            logger.error(f"Deep extract failed: {e}")
            return ""

    def synthesize_facts(self, topic, context):
        """Extracts structured facts for citation verification (E-E-A-T)."""
        prompt = f"""
        You are a Fact Extraction Engine.
        
        TASK: Extract the top 10 most important statistical facts, dates, or claims from the text below.
        TARGET TOPIC: {topic}
        
        CRITERIA:
        - Focus on HARD DATA (numbers, dates, % changes).
        - Identify the SOURCE URL if available in the text context.
        - Identify the DATE of the data point (e.g. "Report from Oct 2025").
        
        RETURN JSON LIST ONLY:
        [
            {{ 
                "fact": "Global silver deficit reached 194 Moz in 2024", 
                "value": "194 Moz", 
                "source_date": "2024-05-12", 
                "source_url": "https://silverinstitute.org/..." 
            }},
            ...
        ]
        
        CONTEXT:
        {context[:15000]}
        """
        try:
            response = self.agent.think(prompt, system_message="Fact Extractor. Output VALID JSON ONLY.")
            cleaned = response.replace("```json", "").replace("```", "").strip()
            return json.loads(cleaned)
        except Exception as e:
            logger.error(f"Fact synthesis failed: {e}")
            return []

    def research_section(self, topic, section_title):
        """Targeted research for a specific report section."""
        
        # 0. Check Vault First (Re-use existing research)
        query_key = f"{topic} — {section_title}"
        vault_hit = self.parser.find_session(query_key)
        
        if vault_hit:
            logger.info(f"♻️ Vault Hit! Reusing research for: {section_title}")
            return json.dumps({
                "scraped_context": vault_hit['raw_context'],
                "verified_facts": [{"fact": s, "value": "Refer to context", "source": "Vault Cache"} for s in vault_hit['stats']],
                "sources": vault_hit['sources']
            }, indent=2)

        if not self.tavily:
            return ""
        
        # Specific query for the section
        current_year = time.strftime("%Y")
        query = f"{topic} {section_title} detailed analysis data statistics {current_year}"
        logger.info(f"Researching Section: {section_title}...")
        
        try:
            results = self.tavily.search(query=query, search_depth="advanced", max_results=4)
            urls = [r['url'] for r in results.get('results', [])]
            context = self.deep_extract_verification(urls)
            
            # Synthesize structured facts for E-E-A-T
            facts = self.synthesize_facts(f"{topic} {section_title}", context)
            
            combined_data = {
                "scraped_context": context,
                "verified_facts": facts,
                "sources": urls
            }
            
            # Save to vault (Now with structured facts)
            self.vault.save_session(
                topic=f"{topic} — {section_title}",
                search_results=results.get('results', []),
                raw_context=context,
                sources=urls,
                structured_facts=facts
            )
            return json.dumps(combined_data, indent=2)
        except Exception as e:
            logger.error(f"Section research failed: {e}")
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

    def conduct_market_research(self, topic):
        """Phase 1: Broad Market Research for Consultant."""
        if not self.tavily:
            return None
        
        excl = "-site:pinterest.com -site:instagram.com"
        current_year = time.strftime("%Y")
        # Broad query for landscape, trends, and competitors
        query = f"market analysis {topic} trends size major competitors regulatory landscape {current_year} {excl}"
        logger.info(f"Market Research phase for: {query}")
        
        try:
            # Broader search, maybe more results
            results = self.tavily.search(query=query, search_depth="advanced", max_results=7)
            urls = [r['url'] for r in results.get('results', [])]
            
            # Use existing extraction logic
            context = self.deep_extract_verification(urls[:5]) # Extract top 5 for depth
            
            # Save to vault
            self.vault.save_session(
                topic=topic,
                search_results=results.get('results', []),
                raw_context=context,
                sources=urls
            )
            
            # Return a dictionary with metadata
            return {
                "topic": topic,
                "sources": urls,
                "raw_context": context,
                "search_results": results.get('results', [])
            }
        except Exception as e:
            logger.error(f"Market research failed: {e}")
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
