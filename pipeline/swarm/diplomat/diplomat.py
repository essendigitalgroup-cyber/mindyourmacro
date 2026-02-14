import os
import json
import logging
from dotenv import load_dotenv

# Ensure swarm package is accessible
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from swarm.shared.swarm_sdk import SwarmAgent
from tavily import TavilyClient

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - Diplomat - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DiplomatAgent:
    def __init__(self):
        self.agent = SwarmAgent("Diplomat")
        self.tavily_key = os.getenv("TAVILY_API_KEY")
        if self.tavily_key:
            self.tavily = TavilyClient(api_key=self.tavily_key)
        else:
            self.tavily = None

    def find_prospects(self, niche):
        """Finds blogs with 'write for us' or guest post options."""
        if not self.tavily:
            return []
            
        try:
            query = f"{niche} 'write for us' or 'guest post' or 'contribute'"
            response = self.tavily.search(query=query, search_depth="advanced", max_results=5) # Advanced for better relevance
            return response.get("results", [])
        except Exception as e:
            logger.error(f"Diplomat prospect search failed: {e}")
            return []

    def find_contact_email(self, site_url):
        """Uses Tavily QnA to find a direct contact email for a site."""
        if not self.tavily:
            return "N/A"
        
        try:
            query = f"What is the editorial contact email for {site_url}?"
            logger.info(f"Targeted QnA for contact: {query}")
            # qna_search returns a direct answer string
            answer = self.tavily.qna_search(query=query)
            return answer
        except Exception as e:
            logger.error(f"QnA contact search failed for {site_url}: {e}")
            return "N/A"

    def draft_pitch(self, site_title, snippet, article_summary, contact="N/A"):
        """Drafts a personalized outreach email."""
        contact_line = f"Contact Info Found: {contact}" if contact != "N/A" else ""
        
        prompt = f"""
        You are The Diplomat. Your goal is to secure a backlink or guest post.
        
        Prospect Site: {site_title}
        Prospect Content Context: {snippet}
        {contact_line}
        Our New Asset: {article_summary}
        
        Instruction:
        Draft a cold email that doesn't feel cold.
        - Mention a specific point from their site (context).
        - Offer our new dataset/data table as a value-add.
        - Ask: "Want to see the dataset I built that contradicts [Point X]?"
        - NO adverbs, NO fluff.
        """
        
        try:
            pitch = self.agent.think(prompt, system_message="You are a smooth, high-level diplomat.")
            return pitch
        except Exception as e:
            logger.error(f"Pitch generation failed: {e}")
            return None

    def run(self):
        niche = "macroeconomics gold investing"
        prospects = self.find_prospects(niche)
        
        for prospect in prospects:
            logger.info(f"Drafting pitch for {prospect['url']}")
            
            # Find direct contact if possible
            contact = self.find_contact_email(prospect['url'])
            
            # Example summary
            summary = "A data table comparison of gold IRA fees across 10 major providers in 2026."
            pitch = self.draft_pitch(prospect['title'], prospect['content'], summary, contact)
            
            if pitch:
                logger.info(f"PITCH for {prospect['url']} (Contact: {contact}):\n---")
                logger.info(pitch)
                logger.info("---\n")

if __name__ == "__main__":
    diplomat = DiplomatAgent()
    diplomat.run()
